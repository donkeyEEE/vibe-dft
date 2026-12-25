"""Preview or apply a complete research project initialization from one release."""

import argparse
import contextlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from urllib.request import urlopen

from install_skills import deploy_anderson, install, register_bundle

SETUP = Path("calc-project/skills/calc-setup")
BUNDLE = Path("skills/vibe-dft")
USER = Path("skills/vibe-dft-setup")


def version_at(bundle):
    if not bundle.exists():
        return None
    version = json.loads((bundle / "versions.json").read_text())["release"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise ValueError(f"Invalid release in {bundle}")
    return version


def global_plugin_conflicts(config, plugins):
    """Report enabled user-level copies of the selected plugins, without modifying them."""
    names = {path.parent.parent.name for path in plugins.glob("*/.codex-plugin/plugin.json")}
    if "dev-engineering" in names:
        names.add("dev-productivity")  # Its skills are now part of dev-engineering.
    result = {"config": str(config), "status": "checked", "enabled": []}
    try:
        with config.open("rb") as stream:
            entries = tomllib.load(stream).get("plugins", {})
        result["enabled"] = sorted(
            identifier for identifier, entry in entries.items()
            if identifier.partition("@")[0] in names and entry.get("enabled", True) is True
        )
    except FileNotFoundError:
        result["status"] = "no_config"
    except (OSError, ValueError, AttributeError):
        result["status"] = "unavailable"
    return result


def library(skill, project, options, apply):
    args = [sys.executable, "-X", "utf8", str(skill / "scripts/research_library.py"), "init",
            "--project-root", str(project), *options]
    if apply:
        args.append("--apply")
    result = subprocess.run(args, capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(result.stdout or result.stderr)
    return json.loads(result.stdout)


def align_setup(source, agents):
    destination = agents / USER
    if not destination.exists():
        install(source, agents, True)
        return
    with tempfile.TemporaryDirectory(dir=agents) as tmp:
        staging = Path(tmp)
        install(source, staging, True, register=False)
        previous = staging / "previous"
        destination.rename(previous)
        try:
            (staging / USER).rename(destination)
        except BaseException:
            previous.rename(destination)
            raise


def initialize(args, agents):
    project = args.project.resolve()
    local = project / ".agents"
    pinned = version_at(local / BUNDLE)
    current = version_at(agents / USER)
    version = args.version or pinned or current
    if not version or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise ValueError("Select a numeric release with --version")
    if pinned and pinned != version:
        raise ValueError(f"Project has {pinned}. Back up its skill bundle before upgrading to {version}.")
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "release"
        if args.source or not pinned or current != version:
            archive = args.source
            if archive is None:
                archive = Path(tmp) / "release.tar.gz"
                url = f"https://raw.githubusercontent.com/donkeyEEE/vibe-dft/refs/tags/v{version}/releases/vibe-dft-{version}.tar.gz"
                with urlopen(url, timeout=60) as response, archive.open("wb") as output:
                    shutil.copyfileobj(response, output)
            with tarfile.open(archive, "r:gz") as bundle:
                for item in bundle:
                    if not (item.isfile() or item.isdir()):
                        raise ValueError(f"Unsupported archive member: {item.name}")
                    bundle.extract(item, source, filter="data")
            if json.loads((source / "release.json").read_text())["version"] != version:
                raise ValueError(f"Archive does not match selected version {version}")
        selected = source / "plugins" / SETUP if source.exists() else agents / USER / SETUP
        plugins = local / BUNDLE if pinned else source / "plugins"
        config = Path(os.environ.get("CODEX_HOME", agents.parent / ".codex")) / "config.toml"
        conflicts = global_plugin_conflicts(config, plugins)
        options = ["--profile", args.profile]
        for key in ("tag", "file"):
            for value in getattr(args, key):
                options.extend(["--" + key, value])
        for key in ("all", "cluster"):
            if getattr(args, key):
                options.append("--" + key)
        seed_owner = local / BUNDLE / SETUP if pinned else selected
        options.extend(["--seed", str(seed_owner / "assets/initial-library")])
        plan = library(selected, project, options, False)
        ao = Path("calc-project/skills/calc-ao/scripts/launch.py")
        enable_ao = args.profile == "compute" and (plugins / ao).is_file()
        if args.apply:
            if current != version:
                align_setup(source, agents)
            register_bundle(agents, True)
            anderson = install(source, local, False)
            plan = library(local / BUNDLE / SETUP, project, options, True)
        else:
            anderson = deploy_anderson(plugins, project)
            plan["setup_instructions"] = (selected / "SKILL.md").read_text()
        if anderson:
            plan["anderson"] = anderson
        if enable_ao:
            plan["ao_lite"] = {"action": "start or reuse", "python": str(args.ao_python or "managed")}
            if args.apply and plan["ok"]:
                cmd = [sys.executable, "-X", "utf8", str(local / BUNDLE / ao)]
                if args.ao_python:
                    cmd.extend(["--python", str(args.ao_python)])
                result = subprocess.run([*cmd, "--project", str(project), "start"],
                                        stdout=subprocess.PIPE, encoding="utf-8")
                if result.returncode:
                    raise ValueError("AO Lite startup failed. Check dependencies and retry setup.")
                info = json.loads(result.stdout)
                plan["ao_lite"] = {k: info[k] for k in ("running", "pid", "api_version", "url")}
        return dict(plan, release=version, user_setup=str(agents / USER),
                    project_skills=str(local / BUNDLE), global_plugin_conflicts=conflicts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--version")
    parser.add_argument("--ao-python", type=Path, help="Existing compatible AO Lite interpreter")
    parser.add_argument("--source", type=Path, help="local release archive")
    parser.add_argument("--profile", choices=["compute", "writing"], default="compute")
    parser.add_argument("--tag", action="append", default=[])
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--cluster", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    agents = Path.home() / ".agents"
    try:
        with contextlib.ExitStack() as stack:
            if args.apply:
                agents.mkdir(parents=True, exist_ok=True)
                lock = stack.enter_context((agents / ".vibe-dft-setup.lock").open("a"))
                if os.name == "nt":
                    import msvcrt
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock, fcntl.LOCK_EX)
            result = initialize(args, agents)
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, KeyError, tarfile.TarError) as exc:
        parser.exit(2, f"{exc}\n")
