"""Exercise the paired setup, CLI and browser using only an isolated synthetic project."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

from test_ao_records import RQ, RQ_TEXT, SPEC, SPEC_TEXT, REPORT, PROVENANCE

TESTS = Path(__file__).resolve().parent


def check(archive, work):
    home = work / 'home'
    home.mkdir()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1',
               AO_LITE_HOME=str(work / 'state'), CODEX_HOME=str(home / '.codex'),
               PIP_NO_INDEX='1')
    project = work / '项目 A'
    project.mkdir()
    with tarfile.open(archive) as package:
        version = json.load(package.extractfile("release.json"))["version"]
        for name in ("initialize_project.py", "install_skills.py"):
            source = package.extractfile("plugins/calc-project/skills/calc-setup/scripts/" + name)
            (work / name).write_bytes(source.read())
    setup = [work / "initialize_project.py", "--project", project, "--version", version,
             "--source", archive, "--ao-python", sys.executable, "--file", "knowledge/vasp-errors.md"]
    launcher = project / ".agents/skills/vibe-dft/calc-project/skills/calc-ao/scripts/launch.py"

    def command(*args):
        return json.loads(subprocess.check_output([sys.executable, *args], cwd=work,
                                                 env=env, encoding='utf-8'))

    def call(*args):
        return command(launcher, '--project', project, *args)

    preview = command(*setup)
    assert preview["ok"] and preview["anderson"]["action"] == "install"
    assert not (project / ".codex").exists()
    assert not (project / ".agents").exists()
    try:
        result = command(*setup, "--apply")
        assert result["ok"] and result["ao_lite"]["running"]
        assert result["anderson"]["action"] == "install"
        assert (project / ".codex/agents/anderson.toml").is_file()
        assert not (home / ".codex/agents/anderson.toml").exists()
        assert result["ao_lite"]["url"] == call("start")["url"]
        assert call("snapshot")["nodes"] == []
        assert call("status")["projects"] == []
        assert (project / "AGENTS.md").read_text(encoding='utf-8').count('通过 calc-ao') == 1
        for path, text in [(RQ, RQ_TEXT), (SPEC, SPEC_TEXT), (REPORT, '<title>示例</title>'),
                           (PROVENANCE, json.dumps(dict(rq='RQ-001', spec=SPEC)))]:
            target = project / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding='utf-8')
        assert not call("snapshot")["nodes"]
        call("add", project, "--name", "示例")
        call("sync", *[arg for p in (RQ, SPEC, REPORT, PROVENANCE) for arg in ("--update", p)])
        before = call("snapshot")
        assert len(before['nodes']) == 7 and len(before['ontology']['terms']) == 5
        assert not call("rebuild")["warnings"]
        assert call("snapshot") == before
        assert call("stop") == {"running": False}
        status = call("start")
        assert call("snapshot") == before
        subprocess.run(['node', TESTS/'ao_browser.cjs', status['url']], cwd=work, env=env, check=True)
    finally:
        if launcher.is_file() and (work/'state/service-v2.json').exists():
            call('stop')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        check(Path(sys.argv[1]).resolve(), Path(directory))
