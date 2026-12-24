"""Run a command with mu01 routed over the Windows VPN from WSL."""
import argparse
from contextlib import ExitStack, contextmanager
import errno
import fcntl
import os
from pathlib import Path
import selectors
import shlex
import shutil
import socket
import stat
import subprocess
import sys
import tempfile


def endpoint():
    output = subprocess.check_output(["ssh", "-G", "-T", "mu01"], text=True, stdin=subprocess.DEVNULL)
    config = dict(line.split(None, 1) for line in output.splitlines()
                  if line.startswith(("hostname ", "port ")))
    expected = os.environ.get("CALC_MU01_ENDPOINT")
    if not expected or not config.get("hostname") or not config.get("port") or (
        expected != config["hostname"] + ":" + config["port"]
    ):
        raise ValueError("Check ssh -G mu01 and set CALC_MU01_ENDPOINT to the trusted host:port")
    return config["hostname"], config["port"]


def start(host, port):
    powershell = shutil.which("powershell.exe")
    if not powershell:
        raise FileNotFoundError("Windows PowerShell unavailable in WSL")
    script = Path(__file__).resolve().with_name("windows-relay.ps1")
    path = subprocess.check_output(["wslpath", "-w", str(script)], text=True).strip()
    cmd = [powershell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
           "-File", path, "-Target", host, "-Port", port]
    try:
        return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    except OSError as exc:
        if exc.errno != errno.ENOEXEC or not Path("/init").exists():
            raise
        return subprocess.Popen(["/init", *cmd], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


IDLE_SECONDS = 3 * 60 * 60
START_TIMEOUT = 25


def runtime_dir():
    root = Path(f"/tmp/calc-ssh-{os.getuid()}")
    root.mkdir(mode=0o700, exist_ok=True)
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise PermissionError(f"Expected private relay directory: {root}")
    return root


def serve(listener, host, port):
    """Own PowerShell independently of whichever launcher arrived first."""
    with listener, start(host, port) as proc, selectors.DefaultSelector() as events:
        try:
            events.register(proc.stdout, selectors.EVENT_READ)
            if not events.select(START_TIMEOUT):
                raise RuntimeError("Windows relay startup timed out")
            ready = proc.stdout.readline().split()
            if len(ready) != 2 or ready[0] != b"READY" or not 0 < int(ready[1]) <= 65535:
                raise RuntimeError("Windows relay failed to start. Check WSL interop and VPN.")
            reply = f"{host}:{port} {int(ready[1])}\n".encode()
            events.register(listener, selectors.EVENT_READ)
            clients = set()
            while True:
                pending = events.select(None if clients else IDLE_SECONDS)
                if not pending:
                    return
                for key, _ in pending:
                    conn = key.fileobj
                    if conn is proc.stdout:  # PowerShell exited
                        return
                    if conn is listener:
                        client, _ = listener.accept()
                        try:
                            client.sendall(reply)
                        except ConnectionError:
                            client.close()
                            continue
                        clients.add(client)
                        events.register(client, selectors.EVENT_READ)
                    else:  # launchers never send data, EOF releases their lease
                        events.unregister(conn)
                        clients.remove(conn)
                        conn.close()
        finally:
            listener.close()
            proc.stdin.close()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.terminate()


def launch(path, host, port):
    # Bind before spawning so simultaneous requests queue on a single listener.
    path.unlink(missing_ok=True)
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(path))
        listener.listen()
        fd = listener.fileno()
        with path.with_suffix(".log").open("w") as log:
            subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "--serve", str(fd), host, port],
                pass_fds=(fd,), start_new_session=True, cwd="/",
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=log,
            )


def handshake(client, path, host, port):
    client.settimeout(START_TIMEOUT + 5)
    client.connect(str(path))
    with client.makefile("rb") as stream:
        reply = stream.readline(128).split()
    if not reply:
        raise ConnectionResetError("Relay exited before handshake")
    if len(reply) != 2 or reply[0] != f"{host}:{port}".encode():
        raise RuntimeError("Unexpected relay target")
    local_port = int(reply[1])
    if not 0 < local_port <= 65535:
        raise RuntimeError("Invalid relay port")
    return local_port


@contextmanager
def lease(host, port):
    path = runtime_dir() / f"v1-{host}-{port}.sock"
    # Serialize discovery and startup only. Never hold the lock during SSH.
    with ExitStack() as stack:
        with path.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            client = stack.enter_context(socket.socket(socket.AF_UNIX))
            try:
                local_port = handshake(client, path, host, port)
            except (FileNotFoundError, ConnectionError):
                # Includes an idle service exiting between connect and handshake.
                client.close()
                launch(path, host, port)
                client = stack.enter_context(socket.socket(socket.AF_UNIX))
                try:
                    local_port = handshake(client, path, host, port)
                except (OSError, RuntimeError) as exc:
                    raise RuntimeError(f"Windows relay unavailable. See {path.with_suffix('.log')}") from exc
        yield local_port


@contextmanager
def relay():
    host, port = endpoint()
    with lease(host, port) as local_port:
        with tempfile.TemporaryDirectory(prefix="calc-ssh-") as temp:
            root = Path(temp)
            config = root / "config"
            config.write_text(
                f"Host mu01\n    HostName 127.0.0.1\n    Port {local_port}\n"
                f"    HostKeyAlias [{host}]:{port}\n    ProxyCommand none\n"
                "    StrictHostKeyChecking yes\nHost *\n"
                "    Include ~/.ssh/config\nHost *\n    Include /etc/ssh/ssh_config\n"
            )
            # rsync and the sync tool both launch ssh via PATH.
            for tool in ("ssh", "scp", "sftp"):
                binary = shutil.which(tool)
                if binary:
                    shim = root / tool
                    shim.write_text('#!/bin/sh\nexec ' + shlex.join([binary, "-F", str(config)]) + ' "$@"\n')
                    shim.chmod(0o700)
            yield dict(os.environ, PATH=temp + os.pathsep + os.environ["PATH"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs=argparse.REMAINDER, help="e.g. ssh mu01 hostname")
    args = parser.parse_args()
    if not args.command:
        parser.error("missing command")
    try:
        with relay() as env:
            return subprocess.run(args.command, env=env).returncode
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"calc-ssh: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--serve":
        serve(socket.socket(fileno=int(sys.argv[2])), *sys.argv[3:])
    else:
        sys.exit(main())
