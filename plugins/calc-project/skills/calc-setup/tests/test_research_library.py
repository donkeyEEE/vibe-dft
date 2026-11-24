from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

SCRIPT = 'skills/calc-setup/scripts/research_library.py'


def test_metadata_reads_header_without_body(load_script):
    library = load_script(SCRIPT)
    header = '---\ncategory: 工具知识\nsummary: PRIVATE_SUMMARY\ntags: [VASP]\n---\n'
    class HeaderOnly(io.StringIO):
        def __next__(self):
            assert self.tell() < len(header), 'read into material body'
            return super().__next__()
    file = SimpleNamespace(suffix='.md', name='test.md', open=lambda **kw: HeaderOnly(header + 'body must not be read'))
    assert library.metadata(file)['tags'] == ['VASP']


def test_index_is_sorted_rebuildable_and_omits_summary(load_script, tmp_path):
    library = load_script(SCRIPT)
    knowledge = tmp_path / 'knowledge'
    knowledge.mkdir()
    for name in ['z.md', 'a.md']:
        (knowledge / name).write_text('---\ncategory: 工具知识\nsummary: PRIVATE_SUMMARY\ntags: [VASP, SCF]\n---\nbody')
    (knowledge / 'unclassified.md').write_text('plain searchable observation')
    result = library.rebuild_indexes(tmp_path)
    text = (knowledge / 'README.md').read_text()
    assert text.index('[a.md]') < text.index('[z.md]')
    assert 'PRIVATE_SUMMARY' not in text and 'VASP、SCF' in text
    assert result['warnings'][0]['path'] == 'knowledge/unclassified.md'
    assert (knowledge / 'unclassified.md').is_file()
    (knowledge / 'README.md').unlink()
    library.rebuild_indexes(tmp_path)
    assert (knowledge / 'README.md').read_text() == text


def test_selection_includes_native_dependencies_and_normalizes_paths(load_script, plugin_root):
    library = load_script(SCRIPT)
    names = library.selection(library.SEED, 'supplement', [], ['knowledge/vasp-band-run.pbs.template'], False)
    assert {'knowledge/common-run.sh.template', 'knowledge/vasp-cluster-env.sh.template', 'knowledge/wannier90-vest2.py'} <= set(names)
    assert all('..' not in Path(name).parts for name in names)
    names = library.selection(library.SEED, 'supplement', [], ['knowledge/research-reasoning.md'], False)
    assert 'writing-materials/research-writing.md' in names


def test_dry_run_conflicts_and_repeated_supplement_preserve_local_edits(load_script, tmp_path):
    library = load_script(SCRIPT)
    project = tmp_path / 'new project'
    files = ['knowledge/vasp-band-run.pbs.template']
    plan = library.supplement(project, library.SEED, files=files)
    assert not project.exists() and all(a['status'] == 'add' for a in plan['actions'])
    first = library.supplement(project, library.SEED, files=files, apply=True)
    assert first['ok']
    modified = project / '.research' / files[0]
    modified.write_text('local project adaptation')
    missing = project / '.research/knowledge/wannier90-vest2.py'
    missing.unlink()
    second = library.supplement(project, library.SEED, files=files, apply=True)
    assert not second['ok']
    assert modified.read_text() == 'local project adaptation'
    assert missing.is_file() and missing.stat().st_mode & 0o100
    assert any(a['status'] == 'conflict' for a in second['actions'])
    assert (project / '.research/initial-library-sources.json').is_file()


def test_failed_copy_can_resume_from_actual_files(load_script, tmp_path, monkeypatch):
    library = load_script(SCRIPT)
    original = library.create_new
    failed = False
    def fail_once(path, data, mode):
        nonlocal failed
        if not failed:
            failed = True
            raise OSError('simulated interrupted write')
        return original(path, data, mode)
    monkeypatch.setattr(library, 'create_new', fail_once)
    args = dict(files=['knowledge/vasp-band-run.pbs.template'], apply=True)
    result = library.supplement(tmp_path, library.SEED, **args)
    assert not result['ok'] and any(a['status'] == 'failed' for a in result['actions'])
    monkeypatch.setattr(library, 'create_new', original)
    assert library.supplement(tmp_path, library.SEED, **args)['ok']


def test_existing_git_staging_is_unchanged_by_material_supplement(load_script, tmp_path):
    library = load_script(SCRIPT)
    subprocess.run(['git', 'init', str(tmp_path)], check=True, capture_output=True)
    (tmp_path / 'user.txt').write_text('staged by user')
    subprocess.run(['git', '-C', str(tmp_path), 'add', 'user.txt'], check=True)
    before = subprocess.check_output(['git', '-C', str(tmp_path), 'diff', '--cached', '--binary'])
    library.supplement(tmp_path, library.SEED, files=['knowledge/vasp-errors.md'], apply=True)
    assert subprocess.check_output(['git', '-C', str(tmp_path), 'diff', '--cached', '--binary']) == before


def test_escaping_dependency_fails_before_writing(load_script, tmp_path):
    library = load_script(SCRIPT)
    seed = tmp_path / 'seed'
    (seed / 'knowledge').mkdir(parents=True)
    (seed / 'knowledge/bad.md').write_text('---\ncategory: 工具知识\nsummary: bad\ntags: [test]\ndependencies: [../../escape]\n---\n')
    project = tmp_path / 'project'
    with pytest.raises(ValueError, match='escapes'):
        library.supplement(project, seed, files=['knowledge/bad.md'], apply=True)
    assert not project.exists()


def test_cli_resolves_project_independently_of_install_and_cwd(plugin_root, tmp_path):
    project = tmp_path / 'project'
    command = [sys.executable, str(plugin_root / SCRIPT), 'supplement', '--project-root', str(project), '--file', 'knowledge/vasp-errors.md', '--apply']
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)['schema_version'] == 1
    assert (project / '.research/knowledge/vasp-errors.md').is_file()


def test_empty_compute_project_gets_structure_and_git_without_research_objects(load_script, tmp_path):
    library = load_script(SCRIPT)
    root = tmp_path / 'compute'
    result = library.initialize(root, library.SEED, files=['knowledge/vasp-errors.md'], apply=True)
    assert result['ok']
    for name in ['AGENTS.md', 'CONTEXT.md', 'ARCHITECTURE.md', '.gitignore', '.research/README.md']:
        assert (root / name).is_file()
    for name in ['RQS', 'ISSUES', 'notes', 'outputs', 'knowledge-evaluations']:
        assert (root / '.research' / name).is_dir()
        assert not list((root / '.research' / name).iterdir())
    assert (root / '原始数据').is_dir()
    assert not (root / '.research/software-profiles.md').exists()
    architecture = (root / 'ARCHITECTURE.md').read_text()
    assert 'RQ location: .research/RQS/<rq-id>-<slug>/' in architecture
    assert 'Data root: 原始数据/' in architecture
    assert '## Progress Record Contract' in architecture
    assert '`.research/knowledge-evaluations/`' in architecture
    assert 'schema_version: 1' in architecture
    assert '立即同步受影响 RQ' in architecture
    assert 'ARCHITECTURE.md#progress-record-contract' in (root / 'AGENTS.md').read_text()
    assert subprocess.check_output(['git', '-C', str(root), 'rev-parse', '--show-toplevel'], text=True).strip() == str(root)
    assert subprocess.run(['git', '-C', str(root), 'rev-parse', '--verify', 'HEAD'], capture_output=True).returncode != 0


def test_writing_project_and_requested_cluster_are_separate_choices(load_script, tmp_path):
    library = load_script(SCRIPT)
    root = tmp_path / 'writing'
    result = library.initialize(root, library.SEED, profile='writing', files=['writing-materials/research-writing.md'], cluster=True, apply=True)
    assert result['ok']
    assert not (root / '原始数据').exists()
    assert 'Data root:' not in (root / 'ARCHITECTURE.md').read_text()
    assert 'unavailable' in (root / '.research/software-profiles.md').read_text()
    assert 'Software profile: .research/software-profiles.md' in (root / 'ARCHITECTURE.md').read_text()


def test_initialization_preserves_unmanaged_docs_and_staging(load_script, tmp_path):
    library = load_script(SCRIPT)
    subprocess.run(['git', 'init', str(tmp_path)], check=True, capture_output=True)
    user_bytes = b'User instructions must survive\r\nWhitespace  \r\n'
    (tmp_path / 'AGENTS.md').write_bytes(user_bytes)
    subprocess.run(['git', '-C', str(tmp_path), 'add', 'AGENTS.md'], check=True)
    staged = subprocess.check_output(['git', '-C', str(tmp_path), 'diff', '--cached', '--binary'])
    args = dict(files=['knowledge/vasp-errors.md'], apply=True)
    assert library.initialize(tmp_path, library.SEED, **args)['ok']
    first = (tmp_path / 'AGENTS.md').read_text()
    assert first.startswith('User instructions must survive\n')
    assert (tmp_path / 'AGENTS.md').read_bytes().startswith(user_bytes)
    assert library.initialize(tmp_path, library.SEED, **args)['ok']
    assert (tmp_path / 'AGENTS.md').read_text() == first
    assert subprocess.check_output(['git', '-C', str(tmp_path), 'diff', '--cached', '--binary']) == staged


def test_legacy_project_requires_migration_before_new_layout(load_script, tmp_path):
    library = load_script(SCRIPT)
    (tmp_path / '01-main/01-rqs').mkdir(parents=True)
    with pytest.raises(ValueError, match='migration'):
        library.initialize(tmp_path, library.SEED, files=['knowledge/vasp-errors.md'], apply=True)
    assert not (tmp_path / '.research').exists()


def test_existing_configuration_conflict_is_reported_before_writes(load_script, tmp_path):
    library = load_script(SCRIPT)
    content = '## Calculation Configuration\nRQ location: custom/\n'
    (tmp_path / 'ARCHITECTURE.md').write_text(content)
    result = library.initialize(tmp_path, library.SEED, files=['knowledge/vasp-errors.md'], apply=True)
    assert not result['ok']
    assert any(action['status'] == 'conflict' for action in result['documents'])
    assert not (tmp_path / '.research').exists()
    assert not (tmp_path / '.git').exists()
    assert (tmp_path / 'ARCHITECTURE.md').read_text() == content


def test_initialized_profile_accepts_verifier_and_repeat_keeps_evidence(load_script, plugin_root, tmp_path):
    import os
    library = load_script(SCRIPT)
    root = tmp_path / 'project'
    args = dict(files=['knowledge/vasp-errors.md'], cluster=True, apply=True)
    assert library.initialize(root, library.SEED, **args)['ok']
    profile = root / '.research/software-profiles.md'
    commands = tmp_path / 'commands'
    commands.mkdir()
    ssh = commands / 'ssh'
    ssh.write_text('#!/bin/sh\nprintf "synthetic probe available\\n"\n')
    ssh.chmod(0o755)
    verifier = plugin_root / 'skills/calc-setup/scripts/verify_cluster_profile.sh'
    result = subprocess.run(['bash', str(verifier), str(profile), 'fixture-cluster', 'VASP', 'test -x /fixture/vasp'], capture_output=True, text=True, env={**os.environ, 'PATH': str(commands) + os.pathsep + os.environ['PATH']})
    assert result.returncode == 0, result.stderr
    verified = profile.read_bytes()
    assert b'| verified |' in verified
    assert library.initialize(root, library.SEED, **args)['ok']
    assert profile.read_bytes() == verified
