"""Coordinate discovery and on-demand startup across CLI processes."""
import http.client
import json
import os
import secrets
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from . import API_VERSION


HOME = Path(os.environ.get("AO_LITE_HOME", Path.home() / ".ao-lite")).resolve()
# Keep the original per-project API service available to older installations.
STATE = HOME / "service-v2.json"


@contextmanager
def startup_lock():
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (HOME / "service.lock").open("a+b") as file:
        if os.name == "nt":
            import msvcrt

            file.seek(0)
            msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(file.fileno(), fcntl.LOCK_EX)
        yield


def request(state, command, payload=None):
    headers = {"Authorization": f"Bearer {state['token']}"}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    connection = http.client.HTTPConnection("127.0.0.1", state["port"],
                                            timeout=5 if payload is None else 120)
    try:
        connection.request("GET" if payload is None else "POST",
                           f"/api/{command}", body, headers)
        response = connection.getresponse()
        data = json.loads(response.read())
        if response.status != 200:
            raise ValueError(data.get("detail", data))
        return data
    finally:
        connection.close()


def discover():
    if not STATE.exists():
        return None
    state = json.loads(STATE.read_text(encoding="utf-8"))
    try:
        health = request(state, "health")
    except ConnectionRefusedError:
        return None
    if health["pid"] != state["pid"]:
        raise ValueError("AO Lite 服务身份不匹配，请检查服务状态")
    return {**state, **health}


def launch():
    token = secrets.token_hex(32)
    script = Path(__file__).resolve().parents[1] / "ao.py"
    options = {"start_new_session": True}
    if os.name == "nt":
        options = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    log = HOME / "service.log"
    with log.open("ab") as output:
        child = subprocess.Popen([sys.executable, "-E", "-s", "-X", "utf8", str(script), "--serve"],
                                 cwd=HOME, stdin=subprocess.PIPE,
                                 stdout=output, stderr=output, **options)
    try:
        with child.stdin:
            child.stdin.write(token.encode())
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and child.poll() is None:
            state = discover()
            if state and state["token"] == token:
                return state
            time.sleep(0.05)
        raise ValueError(f"AO Lite 启动失败，请检查 {log}")
    except BaseException:
        child.terminate()
        child.wait()
        raise


def connect(command):
    with startup_lock():
        state = discover()
        if command == "stop":
            if state:
                request(state, "stop", {})
                deadline = time.monotonic() + 15
                while STATE.exists():
                    if time.monotonic() > deadline:
                        raise ValueError("AO Lite 服务仍在处理请求，请稍后检查状态")
                    time.sleep(0.05)
            STATE.unlink(missing_ok=True)
            return None
        if not state and command != "status":
            state = launch()
        if state and state["api_version"] != API_VERSION:
            raise ValueError(f"AO Lite API 不兼容，服务为 {state['api_version']}，"
                             f"当前技能要求 {API_VERSION}。请升级或重启服务")
        return state
