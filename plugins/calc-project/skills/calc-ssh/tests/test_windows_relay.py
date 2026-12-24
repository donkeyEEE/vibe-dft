from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, nullcontext
from threading import Barrier, Thread
import errno
import socket
import time
import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.fixture
def relay(load_script):
    return load_script("skills/calc-ssh/scripts/windows_relay.py")


def test_target_mismatch_never_starts_windows(relay, monkeypatch):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "hostname other\nport 2022\n")
    with pytest.raises(ValueError, match="mu01"):
        relay.endpoint()


def test_exec_format_fallback_only(relay, monkeypatch):
    calls = []
    def launch(cmd, **kwargs):
        calls.append(cmd)
        if len(calls) == 1:
            raise OSError(errno.ENOEXEC, "exec format")
    monkeypatch.setattr(relay.shutil, "which", lambda name: name)
    monkeypatch.setattr(Path, "exists", lambda self: True)
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "C:/relay folder/test.ps1")
    monkeypatch.setattr(subprocess, "Popen", launch)
    relay.start("192.0.2.28", "2022")
    assert calls[1] == ["/init", *calls[0]]
    assert "C:/relay folder/test.ps1" in calls[0]


def test_scoped_ssh_and_cleanup(relay, monkeypatch):
    monkeypatch.setattr(relay, "endpoint", lambda: ("192.0.2.28", "2022"))
    monkeypatch.setattr(relay, "lease", lambda *args: nullcontext(49152))
    old_path = os.environ["PATH"]
    with relay.relay() as env:
        root = Path(env["PATH"].split(os.pathsep)[0])
        config = (root / "config").read_text()
        assert "Host mu01\n" in config
        assert "HostKeyAlias [192.0.2.28]:2022" in config
        assert "StrictHostKeyChecking yes" in config
        assert "ProxyCommand none" in config
        assert "Port 49152" in config
        assert os.environ["PATH"] == old_path
        for tool in ("ssh", "scp", "sftp"):
            if relay.shutil.which(tool):
                assert os.access(root / tool, os.X_OK)
    assert not root.exists()


@pytest.fixture
def fake_windows(relay, monkeypatch, tmp_path):
    # Exercise the real detached supervisor, replacing only Windows executables.
    monkeypatch.setattr(relay, "runtime_dir", lambda: tmp_path)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    for name, body in {
        "wslpath": "echo script.ps1",
        "powershell.exe": f"""echo start >> '{tmp_path}/events'
echo READY 49152
cat >/dev/null
echo stop >> '{tmp_path}/events'""",
    }.items():
        tool = tmp_path / name
        tool.write_text("#!/bin/sh\n" + body + "\n")
        tool.chmod(0o700)
    script = tmp_path / "relay.py"
    assert relay.IDLE_SECONDS == 10800
    script.write_text(Path(relay.__file__).read_text().replace("IDLE_SECONDS = 3 * 60 * 60", "IDLE_SECONDS = 0.3"))
    monkeypatch.setattr(relay, "__file__", str(script))
    return tmp_path / "events"


def test_concurrent_start(relay, fake_windows):
    barrier = Barrier(4)

    def run(_):
        barrier.wait(timeout=5)
        with relay.lease("192.0.2.28", "2022") as port:
            barrier.wait(timeout=5)
            return port

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(run, range(4))) == [49152] * 4
    assert fake_windows.read_text().splitlines() == ["start"]


def test_shared_lifetime_and_restart(relay, fake_windows):
    args = ("192.0.2.28", "2022")
    with ExitStack() as second:
        with relay.lease(*args) as a:
            assert second.enter_context(relay.lease(*args)) == a == 49152
        time.sleep(0.5)
        assert fake_windows.read_text().splitlines() == ["start"]
    with relay.lease(*args):
        assert fake_windows.read_text().splitlines() == ["start"]
    for _ in range(100):
        if "stop" in fake_windows.read_text():
            break
        time.sleep(0.02)
    assert fake_windows.read_text().splitlines() == ["start", "stop"]
    with relay.lease(*args):
        assert fake_windows.read_text().splitlines() == ["start", "stop", "start"]


def test_wrong_target_rejected(relay, tmp_path, monkeypatch):
    monkeypatch.setattr(relay, "runtime_dir", lambda: tmp_path)
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(tmp_path / "v1-192.0.2.28-2022.sock"))
        listener.listen()

        def respond():
            with listener.accept()[0] as client:
                client.sendall(b"other:2022 22022\n")
        thread = Thread(target=respond, daemon=True)
        thread.start()
        with pytest.raises(RuntimeError, match="Unexpected relay target"):
            with relay.lease("192.0.2.28", "2022"):
                pytest.fail("unexpected lease")
        thread.join(1)


def test_failed_start_does_not_run_command(relay, monkeypatch, tmp_path, fake_windows):
    monkeypatch.setattr(relay, "endpoint", lambda: ("192.0.2.28", "2022"))
    (tmp_path / "powershell.exe").write_text("#!/bin/sh\nexit 1\n")
    marker = tmp_path / "unexpected"
    monkeypatch.setattr(sys, "argv", ["relay", "touch", str(marker)])
    assert relay.main() == 1
    assert not marker.exists()


def test_endpoint_pin(relay, monkeypatch):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "hostname 192.0.2.28\nport 2022\n")
    monkeypatch.setenv("CALC_MU01_ENDPOINT", "192.0.2.29:2022")
    with pytest.raises(ValueError):
        relay.endpoint()
    monkeypatch.setenv("CALC_MU01_ENDPOINT", "192.0.2.28:2022")
    assert relay.endpoint() == ("192.0.2.28", "2022")
