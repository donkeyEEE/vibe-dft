import json
import subprocess
import sys

import pytest


def lookup(plugin_root, project, *paths):
    script = plugin_root / "skills/calc-ao/scripts/candidate_keys.py"
    return subprocess.run(
        [sys.executable, script, project, *paths, "--resource", "runs"],
        capture_output=True, text=True,
    )


@pytest.fixture
def tracker(tmp_path):
    path = tmp_path / "tracker.json"
    tasks = [
        {"id": task, "runs": [{"id": "RUN-001"}]}
        for task in ("TASK-001", "TASK-002")
    ]
    rq = {"id": "RQ-001", "specs": [{"id": "SPEC-001", "tasks": tasks}]}
    path.write_text(json.dumps({"schema_version": 1, "rq": rq}))
    return path


@pytest.mark.parametrize("project", ["alpha", "beta"])
def test_scoped_read_requests(plugin_root, tracker, project):
    result = lookup(plugin_root, project, tracker)
    assert result.returncode == 0, result.stderr
    assert [json.loads(line)["request"] for line in result.stdout.splitlines()] == [
        {"project_id": project, "resource": "runs",
         "key": f"{project}/RQ-001/SPEC-001/{task}/RUN-001"}
        for task in ("TASK-001", "TASK-002")
    ]


def test_no_partial_results(plugin_root, tracker, tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_text('{"schema_version":1,"rq":{"id":"RQ-002"}}')
    for other in (tracker, broken):
        result = lookup(plugin_root, "alpha", tracker, other)
        assert result.returncode != 0
        assert not result.stdout
        assert str(other) in result.stderr
