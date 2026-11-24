"""Observe committed trees, index contents and untouched worktrees in real local Git repos."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).parents[1] / 'scripts/local_revision.py'
spec = importlib.util.spec_from_file_location('local_revision', SCRIPT)
revision = importlib.util.module_from_spec(spec)
spec.loader.exec_module(revision)
FILE = '.research/knowledge/method.md'


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, check=True)
    return result.stdout


def write(root, name, value):
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(value)
    return target


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, 'init', '-q')
    git(tmp_path, 'config', 'user.name', 'Fixture')
    git(tmp_path, 'config', 'user.email', 'fixture@local.invalid')
    write(tmp_path, FILE, 'user staged: old\n\nuser working: old\n\nknowledge: old\n')
    write(tmp_path, 'other.txt', 'original\n')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-qm', 'baseline')
    return tmp_path


def test_same_file_user_staged_and_unstaged_changes_stay_out_of_commit(repo):
    write(repo, FILE, 'user staged: new\n\nuser working: old\n\nknowledge: old\n')
    git(repo, 'add', FILE)
    working = 'user staged: new\n\nuser working: new\n\nknowledge: old\n'
    write(repo, FILE, working)
    write(repo, 'other.txt', 'user staged outside scope\n')
    git(repo, 'add', 'other.txt')
    write(repo, 'untracked.txt', 'keep me\n')
    baseline = revision.begin(repo)
    write(repo, FILE, working.replace('knowledge: old', 'knowledge: supported'))
    result = revision.revision(repo, baseline['snapshot'], 'Supported method')
    assert result['paths'] == [FILE]
    assert git(repo, 'show', 'HEAD:' + FILE).decode() == 'user staged: old\n\nuser working: old\n\nknowledge: supported\n'
    assert git(repo, 'show', ':' + FILE).decode() == 'user staged: new\n\nuser working: old\n\nknowledge: supported\n'
    assert (repo / FILE).read_text() == working.replace('knowledge: old', 'knowledge: supported')
    assert git(repo, 'show', ':other.txt') == b'user staged outside scope\n'
    assert (repo / 'untracked.txt').read_text() == 'keep me\n'
    assert git(repo, 'diff', '--cached', '--name-only').decode().splitlines() == [FILE, 'other.txt']


def test_noop_and_corrective_commit_preserve_history(repo):
    start = revision.begin(repo)
    original_head = git(repo, 'rev-parse', 'HEAD')
    assert revision.revision(repo, start['snapshot'], 'noop')['commit'] is None
    write(repo, FILE, 'mistaken interpretation\n')
    first = revision.revision(repo, start['snapshot'], 'Initial interpretation')['commit']
    correction = revision.begin(repo)
    write(repo, FILE, 'supported correction; source: record-1\n')
    second = revision.revision(repo, correction['snapshot'], 'Correct from record-1')['commit']
    assert git(repo, 'rev-parse', second + '^').decode().strip() == first
    assert git(repo, 'rev-parse', first + '^') == original_head
    assert git(repo, 'diff', '--cached') == b''
    with pytest.raises(ValueError, match='consumed'):
        revision.revision(repo, correction['snapshot'], 'again')


def test_new_unborn_repo_does_not_commit_preexisting_seed_or_staged_work(tmp_path):
    git(tmp_path, 'init', '-q')
    git(tmp_path, 'config', 'user.name', 'Fixture')
    git(tmp_path, 'config', 'user.email', 'fixture@local.invalid')
    write(tmp_path, 'user.txt', 'already staged\n')
    git(tmp_path, 'add', 'user.txt')
    write(tmp_path, FILE, '---\ncategory: Science\nsummary: prior material\ntags: [prior]\n---\nPrior user material\n')
    old_index = '# Prior navigation\n\n[method](method.md)\n'
    write(tmp_path, '.research/knowledge/README.md', old_index)
    start = revision.begin(tmp_path)
    added = '.research/knowledge/new.md'
    write(tmp_path, added, '---\ncategory: Science\nsummary: new material\ntags: [new]\n---\nNew sourced material\n')
    write(tmp_path, '.research/knowledge/README.md', '# Updated navigation\n\n[method](method.md)\n[new](new.md)\n')
    result = revision.revision(tmp_path, start['snapshot'], 'New knowledge')
    assert sorted(result['paths']) == ['.research/knowledge/README.md', added]
    assert git(tmp_path, 'ls-tree', '-r', '--name-only', 'HEAD').decode().splitlines() == result['paths']
    navigation = git(tmp_path, 'show', 'HEAD:.research/knowledge/README.md').decode()
    assert 'new.md' in navigation and 'method.md' not in navigation
    assert git(tmp_path, 'show', ':user.txt') == b'already staged\n'
    assert (tmp_path / FILE).exists()


def test_overlapping_change_accepts_reviewed_explicit_payload(repo, tmp_path):
    write(repo, FILE, 'user changed entire explanation\n')
    git(repo, 'add', FILE)
    start = revision.begin(repo)
    working = 'user explanation plus maintenance correction\n'
    write(repo, FILE, working)
    with pytest.raises(revision.Conflict):
        revision.revision(repo, start['snapshot'], 'must resolve')
    payload = write(tmp_path, 'reviewed-content', 'corrected original explanation\n')
    old_stage = git(repo, 'show', ':' + FILE)
    result = revision.revision(repo, start['snapshot'], 'Reviewed correction', commit_versions=[FILE + '=' + str(payload)])
    assert git(repo, 'show', 'HEAD:' + FILE) == b'corrected original explanation\n'
    assert (repo / FILE).read_text() == working
    assert result['staged_overlaps_preserved'] == [FILE]
    assert git(repo, 'show', ':' + FILE) == old_stage


def test_rename_delete_permissions_and_unrelated_index(repo):
    start = revision.begin(repo)
    new = '.research/knowledge/renamed.sh'
    (repo / FILE).unlink()
    path = write(repo, new, '#!/bin/sh\nprintf supported\n')
    path.chmod(0o755)
    result = revision.revision(repo, start['snapshot'], 'Replace old material')
    assert set(result['paths']) == {FILE, new}
    assert git(repo, 'ls-tree', 'HEAD', new).startswith(b'100755 ')
    assert git(repo, 'diff', '--cached') == b''


def test_head_or_index_race_aborts_without_changing_user_work(repo):
    start = revision.begin(repo)
    write(repo, FILE, 'maintenance\n')
    write(repo, 'other.txt', 'concurrent staged work\n')
    git(repo, 'add', 'other.txt')
    head = git(repo, 'rev-parse', 'HEAD')
    staged = git(repo, 'diff', '--cached', '--binary')
    with pytest.raises(revision.Conflict, match='staged'):
        revision.revision(repo, start['snapshot'], 'should abort')
    assert git(repo, 'rev-parse', 'HEAD') == head
    assert git(repo, 'diff', '--cached', '--binary') == staged
    assert (repo / FILE).read_text() == 'maintenance\n'


def test_preview_and_existing_index_lock_leave_head_and_index_untouched(repo):
    start = revision.begin(repo)
    write(repo, FILE, 'maintenance\n')
    head = git(repo, 'rev-parse', 'HEAD')
    index = (repo / '.git/index').read_bytes()
    result = revision.revision(repo, start['snapshot'], 'preview', dry_run=True)
    assert result['commit'] is None and result['paths'] == [FILE]
    lock = write(repo, '.git/index.lock', 'another process owns this\n')
    with pytest.raises(FileExistsError):
        revision.revision(repo, start['snapshot'], 'locked')
    assert lock.read_text() == 'another process owns this\n'
    assert git(repo, 'rev-parse', 'HEAD') == head
    assert (repo / '.git/index').read_bytes() == index


def test_different_branch_at_same_head_is_a_race(repo):
    start = revision.begin(repo)
    write(repo, FILE, 'maintenance\n')
    git(repo, 'checkout', '-qb', 'another-branch')
    with pytest.raises(revision.Conflict):
        revision.revision(repo, start['snapshot'], 'wrong branch')


def test_recover_after_ref_updated_before_index_publication(repo, monkeypatch):
    write(repo, 'other.txt', 'prior stage\n')
    git(repo, 'add', 'other.txt')
    start = revision.begin(repo)
    write(repo, FILE, 'maintenance\n')
    real_replace = revision.os.replace
    def fail_publish(source, target):
        if Path(target) == repo / '.git/index':
            raise OSError('injected interrupted publication')
        return real_replace(source, target)
    monkeypatch.setattr(revision.os, 'replace', fail_publish)
    with pytest.raises(OSError, match='injected'):
        revision.revision(repo, start['snapshot'], 'maintenance')
    monkeypatch.setattr(revision.os, 'replace', real_replace)
    outcome = revision.recover(repo, start['snapshot'])
    assert outcome['commit'] == git(repo, 'rev-parse', 'HEAD').decode().strip()
    assert git(repo, 'diff', '--cached', '--name-only') == b'other.txt\n'
    assert git(repo, 'show', ':other.txt') == b'prior stage\n'
    assert (repo / FILE).read_text() == 'maintenance\n'


def test_crlf_git_filter_preserves_raw_working_bytes(tmp_path):
    git(tmp_path, 'init', '-q')
    git(tmp_path, 'config', 'user.name', 'Fixture')
    git(tmp_path, 'config', 'user.email', 'fixture@local.invalid')
    write(tmp_path, '.gitattributes', '*.md text eol=lf\n')
    target = write(tmp_path, FILE, 'old\n')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-qm', 'baseline')
    start = revision.begin(tmp_path)
    target.write_bytes(b'new\r\n')
    revision.revision(tmp_path, start['snapshot'], 'new')
    assert git(tmp_path, 'show', 'HEAD:' + FILE) == b'new\n'
    assert target.read_bytes() == b'new\r\n'
    assert git(tmp_path, 'diff', '--cached') == b''


def test_unrelated_index_flags_and_symlink_payload_are_preserved(repo):
    git(repo, 'update-index', '--assume-unchanged', 'other.txt')
    flags = git(repo, 'ls-files', '-v', 'other.txt')
    start = revision.begin(repo)
    link = repo / '.research/knowledge/link.md'
    link.symlink_to('method.md')
    revision.revision(repo, start['snapshot'], 'Link material')
    assert git(repo, 'ls-files', '-v', 'other.txt') == flags
    assert git(repo, 'ls-tree', 'HEAD', '.research/knowledge/link.md').startswith(b'120000 ')
    assert git(repo, 'show', 'HEAD:.research/knowledge/link.md') == b'method.md'
    assert link.is_symlink()


def test_recovery_refuses_subsequent_user_staging(repo, monkeypatch):
    start = revision.begin(repo)
    write(repo, FILE, 'maintenance\n')
    real_replace = revision.os.replace
    def fail_publish(source, target):
        if Path(target) == repo / '.git/index':
            raise OSError('injected interruption')
        return real_replace(source, target)
    monkeypatch.setattr(revision.os, 'replace', fail_publish)
    with pytest.raises(OSError):
        revision.revision(repo, start['snapshot'], 'maintenance')
    monkeypatch.setattr(revision.os, 'replace', real_replace)
    write(repo, 'other.txt', 'new user work after interruption\n')
    git(repo, 'add', 'other.txt')
    staged = git(repo, 'diff', '--cached', '--binary')
    with pytest.raises(revision.Conflict, match='index changed'):
        revision.recover(repo, start['snapshot'])
    assert git(repo, 'diff', '--cached', '--binary') == staged


def test_detached_head_and_linked_worktree(tmp_path):
    main = tmp_path / 'main'
    main.mkdir()
    git(main, 'init', '-q')
    git(main, 'config', 'user.name', 'Fixture')
    git(main, 'config', 'user.email', 'fixture@local.invalid')
    write(main, FILE, 'old\n')
    git(main, 'add', '.')
    git(main, 'commit', '-qm', 'baseline')
    linked = tmp_path / 'linked'
    git(main, 'worktree', 'add', '--detach', str(linked), 'HEAD')
    start = revision.begin(linked)
    write(linked, FILE, 'linked update\n')
    result = revision.revision(linked, start['snapshot'], 'linked')
    assert git(linked, 'show', 'HEAD:' + FILE) == b'linked update\n'
    assert git(main, 'show', 'HEAD:' + FILE) == b'old\n'
    assert git(linked, 'diff', '--cached') == b''
    assert result['commit']


def test_evaluation_commit_is_separate_from_knowledge_and_preserves_user_work(repo):
    record = '.research/knowledge-evaluations/candidate-1/decision.json'
    write(repo, 'other.txt', 'user staged change\n')
    git(repo, 'add', 'other.txt')
    start = revision.begin(repo, scope='evaluation')
    write(repo, record, '{"decision":"admit"}\n')
    preview = revision.revision(repo, start['snapshot'], 'Record candidate-1', dry_run=True)
    assert preview['paths'] == [record]
    first = revision.revision(repo, start['snapshot'], 'Record candidate-1')['commit']
    assert git(repo, 'show', 'HEAD:' + record) == b'{"decision":"admit"}\n'
    assert git(repo, 'show', 'HEAD:' + FILE).decode().startswith('user staged: old')
    assert git(repo, 'show', ':other.txt') == b'user staged change\n'
    assert (repo / FILE).read_text().startswith('user staged: old')

    second_start = revision.begin(repo, scope='knowledge')
    write(repo, FILE, 'candidate knowledge\nsource: record-1\n')
    second = revision.revision(repo, second_start['snapshot'], 'Admit candidate-1')['commit']
    assert git(repo, 'rev-parse', second + '^').decode().strip() == first
    assert git(repo, 'show', 'HEAD:' + FILE) == b'candidate knowledge\nsource: record-1\n'
    assert git(repo, 'show', ':other.txt') == b'user staged change\n'


def test_evaluation_scope_is_available_through_cli(repo):
    result = subprocess.run([sys.executable, str(SCRIPT), 'begin', '--project-root', str(repo),
                             '--scope', 'evaluation'], capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(result.stdout)['scope'] == 'evaluation'
