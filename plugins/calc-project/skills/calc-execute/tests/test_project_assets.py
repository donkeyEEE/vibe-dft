from pathlib import Path
import json
import os
import subprocess
import sys

import pytest

SCRIPT = 'skills/calc-execute/scripts/materialize_project_input.py'
SETUP = 'skills/calc-setup/scripts/research_library.py'


def initialize(plugin_root, project, *files):
    command = [sys.executable, str(plugin_root / SETUP), 'init', '--project-root', str(project), '--apply']
    for name in files:
        command += ['--file', 'knowledge/' + name]
    subprocess.run(command, check=True, capture_output=True)


def test_project_source_revision_changes_new_input_without_rewriting_previous_run(plugin_root, load_script, tmp_path):
    project = tmp_path / 'independent/project'
    initialize(plugin_root, project, 'common-run.sh.template')
    library = project / '.research/knowledge'
    source = library / 'common-run.sh.template'
    source.write_text(source.read_text().replace('prepare_run() {', 'prepare_run() {\n    printf "project revision 1\\n"'))
    first = project / '原始数据/task/RUN-001'
    second = project / '原始数据/task/RUN-002'
    for run in (first, second):
        for area in ('inputs', 'outputs', 'logs'):
            (run / area).mkdir(parents=True)
    helper = plugin_root / 'skills/calc-execute/scripts/fingerprint_run.py'
    values = {'__FINGERPRINT_SOURCE__': str(helper), '__PREPARE_BODY__': 'true || return 1', '__VALIDATE_BODY__': 'true || return 1'}
    tool = load_script(SCRIPT)
    one = tool.materialize(project, source.name, first / 'inputs/run.sh', values)
    # Prestage the immutable helper so actual preparation does not require rsync in this local-only test.
    (first / 'inputs/fingerprint_run.py').write_bytes(helper.read_bytes())
    result = subprocess.run(['bash', str(first / 'inputs/run.sh'), 'prepare'], capture_output=True, text=True)
    assert result.returncode == 0 and 'project revision 1' in result.stdout
    old_bytes = (first / 'inputs/run.sh').read_bytes()
    source.write_text(source.read_text().replace('project revision 1', 'project revision 2'))
    two = tool.materialize(project, source.name, second / 'inputs/run.sh', values)
    (second / 'inputs/fingerprint_run.py').write_bytes(helper.read_bytes())
    result = subprocess.run(['bash', str(second / 'inputs/run.sh'), 'prepare'], capture_output=True, text=True)
    assert result.returncode == 0 and 'project revision 2' in result.stdout
    assert one['source_sha256'] != two['source_sha256']
    assert (first / 'inputs/run.sh').read_bytes() == old_bytes
    with pytest.raises(ValueError, match='existing Run input differs'):
        tool.materialize(project, source.name, first / 'inputs/run.sh', values)
    with pytest.raises(ValueError, match='placeholder'):
        tool.materialize(project, source.name, first / 'inputs/new.sh', {})
    assert not (first / 'inputs/new.sh').exists()


def test_native_copy_cli_uses_project_filename_permissions_and_independent_cwd(plugin_root, tmp_path):
    project = tmp_path / 'project'
    initialize(plugin_root, project, 'vampire-pack_magnetic_results.sh')
    native = project / '.research/knowledge/vampire-pack_magnetic_results.sh'
    native.write_text(native.read_text() + '\n# accepted project-specific revision\n')
    inputs = project / '原始数据/task/RUN-001/inputs'
    inputs.mkdir(parents=True)
    command = [sys.executable, str(plugin_root / SCRIPT), '--project-root', str(project), '--source', native.name, '--destination', str(inputs / 'pack.sh')]
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert json.loads(result.stdout)['status'] == 'created'
    assert (inputs / 'pack.sh').read_bytes() == native.read_bytes()
    assert os.access(inputs / 'pack.sh', os.X_OK)
    assert subprocess.run(['bash', '-n', str(inputs / 'pack.sh')]).returncode == 0
    assert json.loads(subprocess.check_output(command))['status'] == 'present'
    # Bundled assets cannot silently substitute for missing project assets.
    native.unlink()
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 2 and 'no bundled fallback' in result.stdout


def test_refuses_escape_symlinks_and_partial_writes(load_script, tmp_path):
    tool = load_script(SCRIPT)
    project = tmp_path / 'project'
    library = project / '.research/knowledge'
    library.mkdir(parents=True)
    source = library / 'method.sh'
    source.write_text('#!/bin/sh\ntrue\n')
    output = tmp_path / 'out.sh'
    with pytest.raises(ValueError, match='flat'):
        tool.materialize(project, '../outside.sh', output)
    link = library / 'linked.sh'
    link.symlink_to(source)
    with pytest.raises(ValueError, match='regular file'):
        tool.materialize(project, link.name, output)
    output.symlink_to(source)
    with pytest.raises(ValueError, match='ordinary'):
        tool.materialize(project, source.name, output)
    assert source.read_text() == '#!/bin/sh\ntrue\n'
    assert list(tmp_path.glob('.out.sh.*')) == []
