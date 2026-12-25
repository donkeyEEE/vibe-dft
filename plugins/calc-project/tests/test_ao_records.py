"""Exercise AO Lite with synthetic project documents only."""
import json
import sqlite3
from pathlib import Path

import pytest


RQ = ".research/RQS/RQ-001-study/RQ.md"
SPEC = ".research/RQS/RQ-001-study/specs/SPEC-001-a.md"
OTHER = SPEC.replace("SPEC-001-a", "SPEC-002-b")
REPORT = ".research/outputs/results-demo/report.html"
PROVENANCE = REPORT.replace("report.html", "provenance.json")
RQ_TEXT = """# 问题标题
ID: RQ-001
Status: active

## 问题
第一行
第二行

Boundary: 排除部分
## 成功判据
不收录
"""
SPEC_TEXT = """# 规范标题
ID: SPEC-001
Status: active
RQ: ../RQ.md

## 判断
目标正文
## 任务
### TASK-001: 计算
Status: completed
Path: RQ-001/SPEC-001/TASK-001-a
Blocked by:
#### 运行（Run）
| Run | Status | Current | Path | Result |
|---|---|---|---|---|
| RUN-001 | finished | yes | RUN-001 | 结果 |
### TASK-002: 比较
Status: pending
Path: RQ-001/SPEC-001/TASK-002-b
Blocked by: TASK-001
#### 运行（Run）
| Run | Status | Current | Path | Result |
|---|---|---|---|---|
| RUN-001 | prepared | no | RUN-001 | — |
## 上下文
不收录
"""


@pytest.fixture
def records(monkeypatch, plugin_root):
    monkeypatch.syspath_prepend(str(plugin_root / "skills/calc-ao/scripts"))
    from ao_lite import records
    return records


def write(root, path, content):
    doc = root / path
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(content, encoding="utf-8")


@pytest.fixture
def project(tmp_path):
    write(tmp_path, RQ, RQ_TEXT)
    write(tmp_path, SPEC, SPEC_TEXT)
    write(tmp_path, REPORT, "<title>保留 &amp; 对比</title>")
    write(tmp_path, PROVENANCE, json.dumps({"rq": "RQ-001", "spec": SPEC,
          "runs": ["原始数据/RQ-001/SPEC-001/TASK-001-a/RUN-001"], "other": "RQ-002"}))
    write(tmp_path, REPORT.replace("report.html", "archive/report.html"), "old")
    write(tmp_path, ".research/RQS/RQ-001-study/tracker.json", "invalid")
    return tmp_path


def test_full_keys_fields_and_relationships(project, records):
    records.initialize(project)
    assert records.snapshot(project) == {"nodes": [], "edges": [], "warnings": []}
    initial = records.rebuild(project)
    assert records.rebuild(project) == records.sync(project, [SPEC, RQ, PROVENANCE, REPORT], []) == initial
    nodes = {node["key"]: node for node in initial["nodes"]}
    spec = "RQ-001/SPEC-001"
    first, second = spec + "/TASK-001", spec + "/TASK-002"
    run1, run2 = first + "/RUN-001", second + "/RUN-001"
    assert set(nodes) == {"RQ-001", spec, first, second, run1, run2, "results-demo"}
    assert nodes["RQ-001"]["summary"] == "第一行\n第二行"
    assert nodes[spec]["summary"] == "目标正文"
    assert nodes[first]["summary"] == ""
    assert nodes[run1]["summary"] == "结果"
    assert nodes[run2]["summary"] == ""
    assert nodes[run1]["current"] and not nodes[run2]["current"]
    assert nodes[run1]["source_line"] == 16
    assert nodes[run1]["doc_path"] == SPEC
    for name in ("inputs", "outputs", "logs"):
        assert nodes[run1][name] == f"原始数据/{first}-a/RUN-001/{name}"
    assert nodes["results-demo"]["title"] == "保留 & 对比"
    assert nodes["results-demo"]["unverified"] == ["RQ-002"]
    assert {(edge["source"], edge["relation"], edge["target"]) for edge in initial["edges"]} == {
        ("RQ-001", "has_spec", spec), (spec, "has_task", first), (spec, "has_task", second),
        (first, "has_run", run1), (second, "has_run", run2), (second, "depends_on", first),
        ("results-demo", "references", "RQ-001"), ("results-demo", "references", spec),
    }
    with sqlite3.connect(project / ".research/ao/research.db") as db:
        assert db.execute("SELECT count(*) FROM calculation_run").fetchone() == (2,)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_explicit_batch_only_reads_listed_documents(project, records, monkeypatch):
    write(project, OTHER, SPEC_TEXT.replace("SPEC-001", "SPEC-002"))
    initial = records.rebuild(project)
    write(project, OTHER, "invalid")
    write(project, SPEC, SPEC_TEXT.replace("结果", "新结果"))
    read = Path.read_text
    reads = []

    def track(path, *args, **kwargs):
        reads.append(path.relative_to(project).as_posix())
        return read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", track)
    assert records.snapshot(project) == records.sync(project, [], []) == initial
    assert reads == []
    updated = records.sync(project, [SPEC], [])
    assert reads == [SPEC]
    assert [n["summary"] for n in updated["nodes"] if n["kind"] == "run"] == ["新结果", "", "结果", ""]
    partial = records.sync(project, [RQ, OTHER], [])
    assert any("SPEC-002-b" in w for w in partial["warnings"])
    assert records.snapshot(project) == updated
    rebuilt = records.rebuild(project)
    assert any("SPEC-002-b" in w for w in rebuilt["warnings"])
    assert all(n["doc_path"] != OTHER for n in rebuilt["nodes"])


@pytest.mark.parametrize("old,new", [
    ("TASK-002: 比较", "TASK-002 比较"),
    ("TASK-002: 比较", "TASK-001: 比较"),
    ("prepared | no", "prepared | maybe"),
    ("| RUN-001 | finished", "| RUN-002 | finished | yes | RUN-002 | extra |\n| RUN-001 | finished"),
    ("Path: RQ-001/", "Path: ../"),
])
def test_unfinished_spec_does_not_block_rq(project, records, old, new):
    before = records.rebuild(project)
    write(project, SPEC, SPEC_TEXT.replace(old, new))
    write(project, RQ, RQ_TEXT.replace("active", "concluded"))
    result = records.sync(project, [RQ, SPEC], [])
    assert any("SPEC-001-a" in w for w in result["warnings"])
    after = records.snapshot(project)
    assert after["nodes"][0]["status"] == "concluded"
    assert after["nodes"][1:] == before["nodes"][1:]


def test_unfinished_documents_and_loose_links(project, records):
    (project / RQ).unlink()
    write(project, SPEC, "# 草稿\nID: SPEC-001\n")
    result = records.rebuild(project)
    spec = result["nodes"][0]
    assert spec["kind"] == "spec" and not spec["status"]
    assert not any(e["relation"] == "has_spec" for e in result["edges"])
    assert any("关联暂缺" in w for w in result["warnings"])
    write(project, SPEC, SPEC_TEXT.replace("prepared", "draft").replace("TASK-001\n", "TASK-999\n"))
    write(project, RQ, RQ_TEXT)
    updated = records.sync(project, [SPEC, RQ], [])
    assert any(e["relation"] == "has_spec" for e in updated["edges"])
    assert any(n["status"] == "draft" for n in updated["nodes"])
    assert any("TASK-999" in w for w in updated["warnings"])
    write(project, SPEC, SPEC_TEXT.replace("Blocked by:\n", "Blocked by: TASK-002\n"))
    assert any("成环" in w for w in records.sync(project, [SPEC], [])["warnings"])


def test_delete_and_move_require_explicit_paths(project, records):
    before = records.rebuild(project)
    with pytest.raises(ValueError, match="仍存在"):
        records.sync(project, [], [SPEC])
    moved = SPEC.replace("-a.md", "-moved.md")
    (project / SPEC).rename(project / moved)
    with pytest.raises(ValueError, match="来源不存在"):
        records.sync(project, [SPEC], [])
    assert records.snapshot(project) == before
    result = records.sync(project, [moved], [SPEC])
    assert result == records.rebuild(project)
    (project / moved).unlink()
    result = records.sync(project, [], [moved])
    assert [node["kind"] for node in result["nodes"]] == ["rq", "report"]
    assert result["nodes"][1]["unverified"] == ["RQ-001/SPEC-001", "RQ-002"]
    assert records.rebuild(project) == result


def test_report_sources_are_independently_updated(project, records):
    records.rebuild(project)
    write(project, PROVENANCE, "{}")
    write(project, REPORT, "<title>新标题</title>")
    result = records.sync(project, [PROVENANCE], [])
    assert result["nodes"][-1]["title"] == "保留 & 对比"
    assert result["nodes"][-1]["unverified"] == []
    assert not any(e["relation"] == "references" for e in result["edges"])
    (project / PROVENANCE).unlink()
    result = records.sync(project, [REPORT], [PROVENANCE])
    assert result["nodes"][-1]["title"] == "新标题"
    (project / REPORT).unlink()
    assert records.sync(project, [], [REPORT]) == records.rebuild(project)


def test_missing_section_warning_and_blank_summary(project, records):
    write(project, SPEC, SPEC_TEXT.replace("## 判断", "## 计算设计"))
    write(project, PROVENANCE, "{}")
    result = records.rebuild(project)
    assert len(result["warnings"]) == 1 and SPEC in result["warnings"][0]
    assert result["nodes"][1]["summary"] == ""
    write(project, SPEC, SPEC_TEXT.replace("目标正文", ""))
    result = records.sync(project, [SPEC], [])
    assert result["warnings"] == []
    assert result["nodes"][1]["summary"] == ""


def test_paths_cannot_escape_project(project, records):
    before = records.rebuild(project)
    for invalid in ("../" + RQ, str(project / RQ), ".research/outputs/results-demo/archive/report.html"):
        with pytest.raises(ValueError, match="未提交范围"):
            records.sync(project, [invalid], [])
    assert records.snapshot(project) == before


def test_parent_delete_and_duplicate_key_warning(project, records):
    before = records.rebuild(project)
    duplicate = SPEC.replace("-a.md", "-b.md")
    write(project, duplicate, SPEC_TEXT)
    assert any("重复" in w for w in records.sync(project, [duplicate], [])["warnings"])
    assert records.snapshot(project) == before
    with pytest.raises(ValueError, match="重复"):
        records.sync(project, [SPEC, SPEC], [])
    (project / RQ).unlink()
    partial = records.sync(project, [], [RQ])
    assert any("关联暂缺" in w for w in partial["warnings"])
    assert partial["nodes"][0]["kind"] == "spec"
    (project / SPEC).unlink()
    result = records.sync(project, [], [RQ, SPEC])
    assert [node["kind"] for node in result["nodes"]] == ["report"]


def test_central_store_overlapping_projects(project, records):
    import shutil
    other = project / "source"
    shutil.copytree(project / ".research", other / ".research")
    write(other, RQ, RQ_TEXT.replace("第一行", "第二项目"))
    own = records.rebuild(project)
    external = records.rebuild(project, source=other)
    assert external["edges"] == own["edges"]
    assert external["nodes"][0]["summary"] == "第二项目\n第二行"
    assert records.snapshot(project) == own
    with sqlite3.connect(project / ".research/ao/research.db") as db:
        for table in (*records.TABLES.values(), *records.LINKS):
            assert db.execute(f"SELECT count(distinct project_root) FROM {table}").fetchone() == (2,)
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    write(other, RQ, RQ_TEXT)
    assert records.sync(project, [RQ], [], source=other) == own
    (other / SPEC).unlink()
    (other / RQ).unlink()
    reduced = records.rebuild(project, source=other)
    assert not reduced["edges"]
    assert records.snapshot(project) == own
    assert records.rebuild(project) == own
    assert records.snapshot(project, source=other) == reduced
    assert not (other / ".research/ao").exists()
