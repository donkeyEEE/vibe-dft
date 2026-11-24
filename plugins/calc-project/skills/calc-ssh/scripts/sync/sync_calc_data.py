#!/usr/bin/env python3
"""Preview or synchronize one calculation task with rsync."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import fnmatch
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys
import time
import uuid
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None

CONFIG_FILENAME = "calc-sync.yaml"
CONFIG_KEYS = {"local", "server", "exclude"}
YAML_REQUIRED_ERROR = "PyYAML is required to read calc-sync.yaml"
CALL_TIMEOUT = 40
DEFAULT_JOBS = 4
MANIFEST_VERSION = 1
BUILTIN_EXCLUDES = (
    CONFIG_FILENAME, ".calc-sync/", "__pycache__/", ".pytest_cache/", "*.pyc", "*.pyo", ".DS_Store",
    "*.calc-sync-*.partial", ".*.partial",
    "[Cc][Hh][Gg][Cc][Aa][Rr]", "[Ww][Aa][Vv][Ee][Cc][Aa][Rr]",
    "*.[Hh]5", "*.[Hh][Dd][Ff]5", "*.[Hh][Dd][Ff]",
)


def _has_control(value: str) -> bool:
    return any(ord(character) < 32 or ord(character) == 127 for character in value)


def _is_relative_safe(value: str) -> bool:
    if not value or value == "." or "\\" in value or _has_control(value):
        return False
    parts = value.split("/")
    return not any(part in ("", ".", "..") for part in parts) and not PurePosixPath(value).is_absolute()


def _symlink_component(path: Path, boundary: Path) -> bool:
    try:
        relative = path.absolute().relative_to(boundary.absolute())
    except ValueError:
        return True
    current = boundary.absolute()
    if current.is_symlink():
        return True
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            return True
    return False


def parse_server_path(value: str) -> tuple[str, str]:
    if not isinstance(value, str) or ":" not in value:
        raise ValueError("server must use host:/absolute/task/path")
    host, root = value.split(":", 1)
    host_pattern = r"(?:[A-Za-z0-9][A-Za-z0-9._-]*@)?[A-Za-z0-9][A-Za-z0-9._-]*"
    root_pattern = r"/(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+"
    parts = root.split("/")[1:]
    if (not re.fullmatch(host_pattern, host) or host.startswith("-") or root == "/"
            or not re.fullmatch(root_pattern, root) or any(part in ("", ".", "..") for part in parts)
            or _has_control(root) or any(character.isspace() for character in root)):
        raise ValueError("server must use host:/absolute/task/path")
    return host, root.rstrip("/")


def _validate_exclude(exclude: Any) -> list[str]:
    if not isinstance(exclude, list):
        return ["exclude must be a list"]
    return [f"exclude[{index}] must be a safe non-empty relative pattern"
            for index, pattern in enumerate(exclude)
            if not isinstance(pattern, str) or not _is_relative_safe(pattern) or pattern.startswith("-")]


def validate_config(config: dict[str, Any], workspace: Path | None = None) -> list[str]:
    workspace = (workspace or Path.cwd()).resolve()
    if not isinstance(config, dict):
        return ["config root must be a mapping"]
    errors: list[str] = []
    unknown, missing = set(config) - CONFIG_KEYS, CONFIG_KEYS - set(config)
    if unknown:
        errors.append("unknown top-level keys: " + ", ".join(sorted(str(key) for key in unknown)))
    if missing:
        errors.append("missing top-level keys: " + ", ".join(sorted(missing)))
    local = config.get("local")
    if not isinstance(local, str) or not _is_relative_safe(local):
        errors.append("local must name a non-empty relative task root inside the project")
    else:
        try:
            (workspace / local).resolve().relative_to(workspace)
        except (OSError, ValueError):
            errors.append("local must stay inside the project root without a symlink escape")
    try:
        parse_server_path(config.get("server"))
    except ValueError as exc:
        errors.append(str(exc))
    errors.extend(_validate_exclude(config.get("exclude")))
    return errors


def load_config(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError(YAML_REQUIRED_ERROR)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError("invalid calc-sync.yaml syntax") from exc
    if not isinstance(data, dict):
        raise ValueError("config root must be a mapping")
    return data


def remote_identity(config: dict[str, Any]) -> str:
    return parse_server_path(config["server"])[0]


def remote_root(config: dict[str, Any]) -> str:
    return parse_server_path(config["server"])[1]


def list_remote_files(config: dict[str, Any]) -> list[dict[str, Any]]:
    command = "find -- " + shlex.quote(remote_root(config)) + " -type f -printf '%P\\t%s\\t%TY-%Tm-%TdT%TH:%TM:%TS\\n'"
    result = subprocess.run(
        ["ssh", "-T", "-o", "ConnectTimeout=40", "-o", "ServerAliveInterval=0", "--", remote_identity(config), command],
        check=True, text=True, capture_output=True, timeout=CALL_TIMEOUT,
    )
    files = []
    for line in result.stdout.splitlines():
        fields = line.split("\t", 2)
        if len(fields) != 3:
            raise ValueError("remote listing returned a malformed entry")
        path, size, mtime = fields
        try:
            size = int(size)
        except ValueError as exc:
            raise ValueError("remote listing returned a malformed size") from exc
        files.append({"path": path, "size": size, "mtime": mtime})
    return files


def _load_cli_config(path: Path) -> dict[str, Any]:
    config = load_config(path)
    errors = validate_config(config, Path.cwd())
    if not errors:
        expected = (Path.cwd() / config["local"] / CONFIG_FILENAME).absolute()
        supplied = (Path.cwd() / path).absolute() if not path.is_absolute() else path.absolute()
        if supplied != expected or supplied.is_symlink() or _symlink_component(supplied, Path.cwd()):
            errors.append(f"config must be exactly {config['local']}/{CONFIG_FILENAME} under the project root")
    if errors:
        raise ValueError("\n".join(errors))
    return config


def _validated_config(path: Path) -> dict[str, Any]:
    try:
        return _load_cli_config(path)
    except (OSError, RuntimeError, ValueError) as exc:
        raise SystemExit("\n".join(f"ERROR: {line}" for line in str(exc).splitlines())) from exc


def build_rsync_command(config: dict[str, Any], direction: str, dry_run: bool) -> list[str]:
    host, root = parse_server_path(config["server"])
    local, remote = str(Path.cwd() / config["local"]) + "/", f"{host}:{root}/"
    source, target = (local, remote) if direction == "push" else (remote, local)
    command = ["rsync", "-a", "--no-links", "--protect-args", "--itemize-changes", "--human-readable"]
    if dry_run:
        command.append("--dry-run")
    command.extend(f"--exclude={pattern}" for pattern in (*BUILTIN_EXCLUDES, *config["exclude"]))
    command.extend(["--", source, target])
    return command


def run_rsync(config: dict[str, Any], direction: str, dry_run: bool) -> None:
    subprocess.run(build_rsync_command(config, direction, dry_run), check=True, timeout=CALL_TIMEOUT)


def _excluded(relative: str, patterns: list[str]) -> bool:
    parts = relative.split("/")
    for pattern in (*BUILTIN_EXCLUDES, *patterns):
        normalized = pattern.rstrip("/")
        if fnmatch.fnmatchcase(relative, normalized) or any(fnmatch.fnmatchcase(part, normalized) for part in parts):
            return True
    return False


def _local_files(config: dict[str, Any]) -> list[str]:
    task_root = Path.cwd() / config["local"]
    result: list[str] = []
    for current, directories, filenames in os.walk(task_root, followlinks=False):
        current_path = Path(current)
        directories[:] = [name for name in directories if not (current_path / name).is_symlink()]
        for name in filenames:
            path = current_path / name
            relative = path.relative_to(task_root).as_posix()
            if path.is_symlink() or not _is_relative_safe(relative) or _excluded(relative, config["exclude"]):
                continue
            if path.is_file():
                result.append(relative)
    return sorted(result)


def _remote_files(config: dict[str, Any]) -> list[str]:
    result = []
    for item in list_remote_files(config):
        relative = item["path"]
        if not _is_relative_safe(relative):
            raise ValueError(f"remote listing contains an unsafe path: {relative!r}")
        if not _excluded(relative, config["exclude"]):
            result.append(relative)
    return sorted(result)


def _remote_path(config: dict[str, Any], relative: str) -> str:
    if not _is_relative_safe(relative):
        raise ValueError(f"unsafe relative file path: {relative!r}")
    return f"{remote_root(config)}/{relative}"


def _run_bounded(command: list[str], deadline: float | None = None) -> subprocess.CompletedProcess[str]:
    remaining = CALL_TIMEOUT if deadline is None else min(CALL_TIMEOUT, deadline - time.monotonic())
    if remaining <= 0:
        raise subprocess.TimeoutExpired(command, CALL_TIMEOUT)
    return subprocess.run(command, check=True, text=True, capture_output=True, timeout=remaining)


def _ssh(config: dict[str, Any], remote_command: str, deadline: float | None = None) -> subprocess.CompletedProcess[str]:
    return _run_bounded(
        ["ssh", "-T", "-o", "ConnectTimeout=40", "-o", "ServerAliveInterval=0", "--", remote_identity(config), remote_command],
        deadline,
    )


def _remote_sha256(config: dict[str, Any], path: str, deadline: float | None = None) -> str | None:
    try:
        output = subprocess.run(
            ["ssh", "-T", "-o", "ConnectTimeout=40", "-o", "ServerAliveInterval=0", "--", remote_identity(config), "sha256sum -- " + shlex.quote(path)],
            check=True, text=True, capture_output=True,
        ).stdout.strip()
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:
            return None
        raise
    digest = output.split(None, 1)[0] if output else ""
    if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
        raise ValueError(f"remote SHA-256 response is malformed for {path}")
    return digest.lower()


def _remote_metadata(config: dict[str, Any], path: str, deadline: float) -> tuple[int, int] | None:
    try:
        output = _ssh(config, "stat -c '%s %Y' -- " + shlex.quote(path), deadline).stdout.strip()
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:
            return None
        raise
    fields = output.split()
    if len(fields) != 2 or any(not field.lstrip("-").isdigit() for field in fields):
        raise ValueError(f"remote file metadata is malformed for {path}")
    return int(fields[0]), int(fields[1])


def _local_metadata(path: Path) -> tuple[int, int] | None:
    if not path.is_file():
        return None
    stat = path.stat()
    return stat.st_size, int(stat.st_mtime)


def _local_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _manifest_path(config: dict[str, Any], direction: str) -> Path:
    return Path.cwd() / config["local"] / ".calc-sync" / f"failed-{direction}.json"


def _write_failure_manifest(path: Path, config: dict[str, Any], direction: str, failures: list[dict[str, Any]]) -> None:
    task_root = Path.cwd() / config["local"]
    if _symlink_component(path, task_root):
        raise ValueError("failed-file manifest path cannot contain a symlink")
    if not failures:
        if path.exists():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": MANIFEST_VERSION,
        "direction": direction,
        "server": config["server"],
        "local": config["local"],
        "files": failures,
    }
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _retry_paths(path: Path, config: dict[str, Any], direction: str) -> list[str]:
    task_root = (Path.cwd() / config["local"]).resolve()
    candidate = path if path.is_absolute() else Path.cwd() / path
    expected = _manifest_path(config, direction).absolute()
    if candidate.absolute() != expected:
        raise ValueError(f"retry manifest must be {_manifest_path(config, direction).relative_to(Path.cwd())}")
    try:
        candidate.resolve(strict=True).relative_to(task_root)
    except (OSError, ValueError) as exc:
        raise ValueError("failed-file manifest must exist inside the configured Task root") from exc
    if _symlink_component(candidate, Path.cwd() / config["local"]):
        raise ValueError("failed-file manifest path cannot contain a symlink")
    try:
        payload = json.loads(candidate.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("failed-file manifest is unreadable or invalid JSON") from exc
    if (not isinstance(payload, dict) or payload.get("version") != MANIFEST_VERSION
            or payload.get("direction") != direction or payload.get("server") != config["server"]
            or payload.get("local") != config["local"] or not isinstance(payload.get("files"), list)):
        raise ValueError("failed-file manifest does not match this direction and sync target")
    paths = []
    for item in payload["files"]:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not _is_relative_safe(item["path"]):
            raise ValueError("failed-file manifest contains an unsafe entry")
        paths.append(item["path"])
    return sorted(set(paths))


def _run_transfer(command: list[str], relative: str) -> None:
    """Forward rsync's carriage-return progress as labelled, flushed lines."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert process.stdout is not None
    try:
        for line in process.stdout:
            line = line.strip()
            if line:
                print(f"progress\t{relative}\t{line}", flush=True)
        status = process.wait()
    except BaseException:
        process.terminate()
        process.wait()
        raise
    if status:
        raise subprocess.CalledProcessError(status, command)


def _transfer_one(config: dict[str, Any], direction: str, relative: str, dry_run: bool = False) -> str:
    deadline = time.monotonic() + CALL_TIMEOUT if dry_run else None
    task_root = Path.cwd() / config["local"]
    remote_file = _remote_path(config, relative)
    host = remote_identity(config)
    local_file = task_root / relative
    options = ["rsync", "-a", "--no-links", "--protect-args", "--itemize-changes"]
    if dry_run:
        options.append("--dry-run")
    else:
        options.extend(["--append-verify", "--progress", "--outbuf=L", "--timeout=120"])
        print(f"starting\t{direction}\t{relative}", flush=True)
    if direction == "push":
        if not dry_run:
            local_metadata = _local_metadata(local_file)
            if local_metadata is None:
                raise FileNotFoundError(f"local file disappeared: {relative}")
            if _remote_metadata(config, remote_file, deadline) == local_metadata:
                return "unchanged"
            print(f"hashing source\t{relative}", flush=True)
            local_digest = _local_sha256(local_file)
            parent = str(PurePosixPath(remote_file).parent)
            _ssh(config, "mkdir -p -- " + shlex.quote(parent), deadline)
            identity = hashlib.sha256(str(task_root).encode()).hexdigest()[:16]
            remote_temp = remote_file + f".calc-sync-{identity}-{local_digest}.partial"
            command = options + ["--", str(local_file), f"{host}:{remote_temp}"]
            _run_transfer(command, relative)
            print(f"verifying\t{relative}", flush=True)
            if _remote_sha256(config, remote_temp, deadline) != local_digest:
                _ssh(config, "rm -f -- " + shlex.quote(remote_temp), deadline)
                raise ValueError(f"SHA-256 mismatch after upload: {relative}")
            _ssh(config, "mv -f -- " + shlex.quote(remote_temp) + " " + shlex.quote(remote_file), deadline)
            return "uploaded"
        command = options + ["--", str(local_file), f"{host}:{remote_file}"]
    else:
        if _symlink_component(local_file, task_root):
            raise ValueError(f"local destination contains a symlink component: {relative}")
        if dry_run:
            command = options + ["--", f"{host}:{remote_file}", str(local_file)]
        else:
            remote_metadata = _remote_metadata(config, remote_file, deadline)
            if remote_metadata is None:
                raise FileNotFoundError(f"remote file disappeared: {relative}")
            if remote_metadata == _local_metadata(local_file):
                return "unchanged"
            print(f"hashing source\t{relative}", flush=True)
            remote_digest = _remote_sha256(config, remote_file, deadline)
            if remote_digest is None:
                raise FileNotFoundError(f"remote file disappeared: {relative}")
            local_file.parent.mkdir(parents=True, exist_ok=True)
            temporary = local_file.with_name(f".{local_file.name}.{remote_digest}.partial")
            if temporary.is_symlink():
                raise ValueError(f"partial file is a symlink: {relative}")
            command = options + ["--", f"{host}:{remote_file}", str(temporary)]
            _run_transfer(command, relative)
            print(f"verifying\t{relative}", flush=True)
            if _local_sha256(temporary) != remote_digest:
                temporary.unlink(missing_ok=True)
                raise ValueError(f"SHA-256 mismatch after download: {relative}")
            os.replace(temporary, local_file)
            return "downloaded"
    _run_bounded(command, deadline)
    return "planned"


def sync_files(config: dict[str, Any], direction: str, dry_run: bool, retry_manifest: Path | None = None, jobs: int = DEFAULT_JOBS) -> int:
    files = _retry_paths(retry_manifest, config, direction) if retry_manifest else (
        _local_files(config) if direction == "push" else _remote_files(config)
    )
    if not files:
        print(f"No files to {direction}.")
        if retry_manifest:
            _write_failure_manifest(retry_manifest, config, direction, [])
        return 0
    def transfer(relative: str) -> tuple[str, str | None, dict[str, Any] | None, float]:
        started = time.monotonic()
        try:
            outcome = _transfer_one(config, direction, relative, dry_run=dry_run)
            return relative, outcome, None, time.monotonic() - started
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ValueError) as exc:
            detail = f"{type(exc).__name__}: {exc}"
            code = exc.returncode if isinstance(exc, subprocess.CalledProcessError) else None
            return relative, None, {"path": relative, "error": detail, "returncode": code}, time.monotonic() - started

    failures: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        for relative, outcome, failure, elapsed in executor.map(transfer, files):
            if failure:
                failures.append(failure)
                print(f"failed\t{relative}\t{failure['error']}", file=sys.stderr)
            else:
                print(f"{outcome}\t{relative}")
            print(f"elapsed\t{relative}\t{elapsed:.2f}s")
    if not dry_run:
        manifest = retry_manifest or _manifest_path(config, direction)
        _write_failure_manifest(manifest, config, direction, failures)
        if failures:
            print(f"Failed files: {manifest}", file=sys.stderr)
    return 1 if failures else 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        _load_cli_config(Path(args.config))
    except (OSError, RuntimeError, ValueError) as exc:
        for line in str(exc).splitlines():
            print(f"ERROR: {line}", file=sys.stderr)
        return 1
    print("valid")
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    config = _validated_config(Path(args.config))
    for item in list_remote_files(config):
        print(f"{item['path']}\t{item['size']}\t{item['mtime']}")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    try:
        return sync_files(_validated_config(Path(args.config)), args.direction, dry_run=True, jobs=getattr(args, "jobs", DEFAULT_JOBS))
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ValueError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


def _cmd_transfer(args: argparse.Namespace, direction: str) -> int:
    config = _validated_config(Path(args.config))
    if not args.yes:
        print(f"Refusing to {direction} without --yes; review a {direction} dry-run report first.", file=sys.stderr)
        return 2
    retry_manifest = Path(args.retry_failed) if args.retry_failed else None
    try:
        lock_dir = Path.cwd() / config["local"] / ".calc-sync"
        if _symlink_component(lock_dir, Path.cwd() / config["local"]):
            raise ValueError("sync state directory cannot contain a symlink")
        lock_dir.mkdir(parents=True, exist_ok=True)
        with (lock_dir / "transfer.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("another transfer is already running for this Task")
            return sync_files(config, direction, dry_run=False, retry_manifest=retry_manifest, jobs=getattr(args, "jobs", DEFAULT_JOBS))
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ValueError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


def cmd_push(args: argparse.Namespace) -> int:
    return _cmd_transfer(args, "push")


def cmd_pull(args: argparse.Namespace) -> int:
    return _cmd_transfer(args, "pull")


def positive_jobs(value: str) -> int:
    try:
        jobs = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("jobs must be an integer from 1 to 16") from exc
    if not 1 <= jobs <= 16:
        raise argparse.ArgumentTypeError("jobs must be an integer from 1 to 16")
    return jobs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Preview or synchronize calculation files using calc-sync.yaml.")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate"); validate.add_argument("config"); validate.set_defaults(func=cmd_validate)
    inspect = commands.add_parser("inspect"); inspect.add_argument("config"); inspect.set_defaults(func=cmd_inspect)
    plan = commands.add_parser("plan"); plan.add_argument("config"); plan.add_argument("--direction", choices=("pull", "push"), default="pull"); plan.add_argument("--jobs", type=positive_jobs, default=DEFAULT_JOBS); plan.set_defaults(func=cmd_plan)
    push = commands.add_parser("push"); push.add_argument("config"); push.add_argument("--yes", action="store_true"); push.add_argument("--retry-failed", metavar="MANIFEST"); push.add_argument("--jobs", type=positive_jobs, default=DEFAULT_JOBS); push.set_defaults(func=cmd_push)
    pull = commands.add_parser("pull"); pull.add_argument("config"); pull.add_argument("--yes", action="store_true"); pull.add_argument("--retry-failed", metavar="MANIFEST"); pull.add_argument("--jobs", type=positive_jobs, default=DEFAULT_JOBS); pull.set_defaults(func=cmd_pull)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
