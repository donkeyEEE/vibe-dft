"""Install pytest and skills/calc-ao/requirements.txt to exercise the live service.

Tests only use isolated service state, installed skill copies and synthetic documents.
"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

import pytest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "calc-ao"


@pytest.fixture
def service(tmp_path):
    pytest.importorskip("fastapi")
    pytest.importorskip("uvicorn")
    pytest.importorskip("yaml")
    env = {**os.environ, "AO_LITE_HOME": str(tmp_path / "state"), "PYTHONUTF8": "1"}

    def call(root, *args, fail=False):
        script = root / "calc-ao/scripts/ao.py"
        result = subprocess.run([sys.executable, script, "--project", root, *args],
                                env=env, capture_output=True, text=True, encoding="utf-8",
                                timeout=30)
        if fail:
            assert result.returncode == 1
            return result.stderr
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)

    roots = [tmp_path / "甲 1", tmp_path / "乙 2"]
    for root in roots:
        shutil.copytree(SKILL, root / "calc-ao", ignore=shutil.ignore_patterns("__pycache__"))
        (root / ".research").mkdir()
        (root / "AGENTS.md").write_bytes(b"# Rules\r\n\r\n## Existing\r\nKeep this.\r\n")
    try:
        yield call, *roots
    finally:
        call(roots[0], "stop")


def browser(info, path, **headers):
    base, context = info["url"].split("#")
    request = Request(base + path, headers={"X-AO-Context": context, **headers})
    with build_opener(ProxyHandler({})).open(request, timeout=5) as response:
        return json.loads(response.read())


def test_service_contexts_and_restart(service):
    call, first, second = service
    assert not call(first, "status")["running"]
    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(lambda root: call(root, "start"), [first, second])
    assert a["pid"] == b["pid"]
    assert a["url"] != b["url"]
    assert call(first, "open") == a
    assert a["projects"] == b["projects"] == []
    original = (first / "AGENTS.md").read_bytes()
    one = call(first, "add", first, "--name", "项目甲")
    two = call(second, "add", second)
    assert (first / "AGENTS.md").read_bytes().startswith(original)
    assert call(first, "add", first, "--name", "项目甲") == one
    assert browser(a, "api/projects") == {"projects": [one]}
    assert browser(b, "api/projects") == {"projects": [two]}
    assert call(first, "status")["projects"] == [one]
    assert browser(a, "api/snapshot?project=" + one["id"]) == call(first, "snapshot")
    assert call(first, "snapshot")["nodes"] == []
    with pytest.raises(HTTPError, match="404"):
        browser(a, "api/snapshot?project=" + two["id"])
    for headers in ({"X-AO-Context": ""}, {"Host": "other.local"}, {"Origin": "https://other.local"}):
        with pytest.raises(HTTPError, match="403"):
            browser(a, "api/projects", **headers)
    with pytest.raises(HTTPError, match="403"):
        browser(a, "api/health")
    assert not call(second, "stop")["running"]
    restarted = call(second, "start")
    assert restarted["url"] != b["url"]
    assert restarted["projects"] == [two]
    assert call(first, "status")["projects"] == [one]


def test_api_mismatch_preserves_service(service):
    call, first, second = service
    original = call(first, "start")
    version = second / "calc-ao/scripts/ao_lite/__init__.py"
    version.write_text("API_VERSION = 999\n", encoding="utf-8")
    assert "API 不兼容" in call(second, "start", fail=True)
    assert call(first, "status") == original


def test_explicit_sync_and_browser_snapshot(service):
    call, first, second = service
    path = ".research/RQS/RQ-001-test/RQ.md"
    source = first / path
    source.parent.mkdir(parents=True)
    source.write_text("# 示例\nID: RQ-001\nStatus: active\n## 问题\n原始问题\n", encoding="utf-8")
    info = call(second, "start")
    project = call(second, "add", first, "--name", "甲")
    def target(action, *args, **kwargs):
        return call(second, action, "--target", "甲", *args, **kwargs)

    assert target("sync")["counts"] == {}
    assert target("snapshot")["nodes"] == []
    assert "未列入" in call(second, "rebuild", "--target", "乙", fail=True)
    assert target("rebuild")["counts"] == {"rq": 1}
    original = target("snapshot")
    assert original["nodes"][0]["summary"] == "原始问题"
    url = "api/document?project=" + project["id"] + "&key=" + original["nodes"][0]["key"]
    assert browser(info, url)["text"] == source.read_text(encoding="utf-8")
    with pytest.raises(HTTPError, match="403"):
        browser(info, url, **{"X-AO-Context": ""})
    with pytest.raises(HTTPError, match="404"):
        browser(info, url + "&figure=../AGENTS.md")
    assert browser(info, "api/snapshot?project=" + project["id"]) == original
    assert call(second, "snapshot")["nodes"] == []
    assert not (first / ".research/ao").exists()
    first.rename(first.with_name("offline"))
    try:
        assert target("snapshot") == original
        assert "失败" in target("rebuild", fail=True)
    finally:
        first.with_name("offline").rename(first)
    source.write_text("invalid", encoding="utf-8")
    assert path in target("sync", "--update", path)["warnings"][0]
    assert target("snapshot") == original
    assert path in target("rebuild")["warnings"][0]
    source.unlink()
    source.parent.rmdir()
    assert target("sync", "--delete", path)["counts"] == {}
    assert target("rebuild")["counts"] == {}
    assert not (first / ".research/ao").exists()


def test_status_is_read_only_when_project_list_is_malformed(service):
    call, first, second = service
    active = call(first, "start")
    (second / "AGENTS.md").write_text("## AO Projects\nWrong table", encoding="utf-8")
    status = call(second, "status")
    assert status["pid"] == active["pid"]
    assert "AO Projects" in status["project_error"]
    assert not (second / ".research/ao").exists()


def test_report_source_is_scoped_to_registered_project(service):
    call, source, root = service
    folder = source / ".research/outputs/results-demo"
    folder.mkdir(parents=True)
    report = folder / "report.html"
    report.write_text("<title>报告</title>", encoding="utf-8")
    info = call(root, "start")
    project = call(root, "add", source, "--name", "研究")
    call(root, "rebuild", "--target", "研究")
    url = "api/document?project=" + project["id"] + "&key=results-demo"
    assert browser(info, url)["text"] == "<title>报告</title>"
    for suffix in ("&figure=figures/../report.html", "&figure=provenance.json"):
        with pytest.raises(HTTPError, match="404"):
            browser(info, url + suffix)
    report.unlink()
    with pytest.raises(HTTPError, match="404"):
        browser(info, url)
