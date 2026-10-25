import argparse
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = "skills/calc-ssh/scripts/sync/sync_calc_data.py"


def _config(local="data/TASK-001", server="fake:/calc/TASK-001", exclude=None):
    return {"local": local, "server": server, "exclude": [] if exclude is None else exclude}


def _write_config(project_root: Path, config: dict) -> Path:
    task_root = project_root / config["local"]
    task_root.mkdir(parents=True, exist_ok=True)
    path = task_root / "calc-sync.yaml"
    path.write_text(
        f"local: {config['local']}\nserver: {config['server']}\nexclude: {json.dumps(config['exclude'])}\n",
        encoding="utf-8",
    )
    return path


def test_sync_validates_paths_and_rejects_invalid_requests_before_remote_calls(
    load_script, tmp_path, monkeypatch, capsys
):
    module = load_script(SCRIPT)
    config = _config()
    assert module.validate_config(config, tmp_path) == []
    for change in (
        {"status": "active"}, {"local": "../escape"}, {"local": 7},
        {"local": ""}, {"local": "."}, {"local": "data/./TASK-001"},
        {"server": "-oProxyCommand=x:/calc/task"}, {"server": "fake:/"},
        {"server": "fake:relative"}, {"server": "fake:/calc/./TASK-001"},
        {"exclude": "*.tmp"}, {"exclude": [""]}, {"exclude": ["../escape"]},
        {"exclude": ["cache/./*"]}, {"exclude": ["bad\npattern"]},
    ):
        assert module.validate_config({**config, **change}, tmp_path), change
    server = "user-1@cluster.example:/calc_1/project-2/TASK-001.run"
    assert module.parse_server_path(server) == (
        "user-1@cluster.example", "/calc_1/project-2/TASK-001.run",
    )
    assert module.validate_config(_config(server=server), tmp_path) == []

    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    outside.mkdir()
    (tmp_path / "data").symlink_to(outside, target_is_directory=True)
    assert module.validate_config(config, tmp_path)
    (tmp_path / "data").unlink()

    monkeypatch.chdir(tmp_path)
    calls = []
    monkeypatch.setattr(module.subprocess, "run", lambda *a, **kw: calls.append((a, kw)))
    for server in (
        "fake:/calc/*/TASK-001", "fake:/calc/$(touch-pwned)/TASK-001",
        "fake:/calc/TASK-001;echo-pwned",
    ):
        invalid = _config(server=server)
        path = _write_config(tmp_path, invalid)
        assert module.validate_config(invalid, tmp_path)
        with pytest.raises(SystemExit):
            module.cmd_plan(argparse.Namespace(config=str(path), direction="pull"))
        assert calls == []

    path.write_text("local: [unterminated\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid calc-sync.yaml"):
        module.load_config(path)
    assert module.cmd_validate(argparse.Namespace(config=str(path))) == 1
    for function, arguments in (
        (module.cmd_inspect, argparse.Namespace(config=str(path))),
        (module.cmd_plan, argparse.Namespace(config=str(path), direction="pull")),
        (module.cmd_push, argparse.Namespace(config=str(path), yes=True)),
        (module.cmd_pull, argparse.Namespace(config=str(path), yes=True)),
    ):
        with pytest.raises(SystemExit, match="invalid calc-sync.yaml"):
            function(arguments)
    captured = capsys.readouterr()
    assert "invalid calc-sync.yaml" in captured.err
    assert "Traceback" not in captured.err
    assert calls == []

    path = _write_config(tmp_path, config)
    alias = tmp_path / "other.yaml"
    alias.write_bytes(path.read_bytes())
    assert module.cmd_validate(argparse.Namespace(config=str(alias))) == 1
    assert "init" not in module.build_parser()._subparsers._group_actions[0].choices
    assert module.cmd_pull(argparse.Namespace(config=str(path), yes=False)) == 2
    assert "--yes" in capsys.readouterr().err
    assert calls == []


def test_sync_previews_files_in_both_directions_with_a_per_call_timeout(
    load_script, tmp_path, monkeypatch
):
    module = load_script(SCRIPT)
    config = _config(exclude=["*.tmp", "scratch/*"])
    path = _write_config(tmp_path, config)
    task = tmp_path / config["local"]
    (task / "input.json").write_text("{}\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    calls = []
    def run(command, **kw):
        calls.append((command, kw))
        if command[0] == "ssh" and command[-1].startswith("find --"):
            return SimpleNamespace(returncode=0, stdout="remote.json\t3\t2026-01-01\n", stderr="")
        if command[0] == "ssh" and command[-1].startswith("sha256sum"):
            return SimpleNamespace(returncode=0, stdout="0" * 64 + "  remote.json\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="", stderr="")
    monkeypatch.setattr(module.subprocess, "run", run)
    for direction in ("push", "pull"):
        calls.clear()
        assert module.cmd_plan(argparse.Namespace(config=str(path), direction=direction)) == 0
        transfers = [(command, kwargs) for command, kwargs in calls if command[0] == "rsync"]
        assert len(transfers) == 1
        command, kwargs = transfers[0]
        assert "--dry-run" in command
        assert "--protect-args" in command
        assert "--no-links" in command
        assert "--delete" not in command
        assert kwargs.get("check") is True
        assert 0 < kwargs.get("timeout") <= 40
        assert not (task / ".calc-sync").exists()


def test_push_writes_failed_file_manifest_and_retry_only_retries_failed_file(
    load_script, tmp_path, monkeypatch
):
    module = load_script(SCRIPT)
    config = _config()
    task = tmp_path / config["local"]
    task.mkdir(parents=True)
    (task / "a.json").write_text('{"a": 1}\n', encoding="utf-8")
    (task / "b.json").write_text('{"b": 2}\n', encoding="utf-8")
    path = _write_config(tmp_path, config)
    monkeypatch.chdir(tmp_path)

    failed_once = {"b.json"}
    uploaded = []

    def run(command, **kwargs):
        if command[0] == "rsync":
            source = Path(command[-2])
            uploaded.append(source.name)
            if source.name in failed_once:
                failed_once.remove(source.name)
                raise module.subprocess.TimeoutExpired(command, timeout=40)
        elif command[0] == "ssh" and command[-1].startswith("sha256sum"):
            if ".partial" not in command[-1]:
                raise module.subprocess.CalledProcessError(1, command, stderr="missing")
            source = task / uploaded[-1]
            return SimpleNamespace(returncode=0, stdout=module.hashlib.sha256(source.read_bytes()).hexdigest() + "  file\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(module.subprocess, "run", run)
    assert module.main(["push", str(path), "--yes"]) == 1
    manifest = task / ".calc-sync" / "failed-push.json"
    record = json.loads(manifest.read_text(encoding="utf-8"))
    assert [item["path"] for item in record["files"]] == ["b.json"]
    assert record["files"][0]["error"].startswith("TimeoutExpired:")
    assert uploaded == ["a.json", "b.json"]

    uploaded.clear()
    assert module.main(["push", str(path), "--yes", "--retry-failed", str(manifest)]) == 0
    assert uploaded == ["b.json"]
    assert not manifest.exists()
