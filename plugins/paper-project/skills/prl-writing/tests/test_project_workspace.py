from pathlib import Path
import importlib.util

import pytest
import yaml

SCRIPT = Path(__file__).parents[1] / 'scripts/writing_workspace.py'
spec = importlib.util.spec_from_file_location('writing_workspace', SCRIPT)
workspace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workspace)


@pytest.fixture
def project(tmp_path):
    project = tmp_path / 'research'
    root = project / '.research/outputs/writing-test'
    root.mkdir(parents=True)
    (root / 'writing-project.yaml').write_text('current_working_draft: drafts/current.md\n')
    (root / 'drafts').mkdir()
    (root / 'drafts/current.md').write_text('original managed draft\n')
    (root / '草稿/02-已确认版本').mkdir(parents=True)
    return project, root


def test_search_reads_real_flat_materials_with_stale_index_and_body_fallback(project):
    project, root = project
    library = project / '.research/writing-materials'
    library.mkdir()
    (library / 'README.md').write_text('# Stale index with no entries\n')
    (library / 'method.md').write_text('---\ncategory: 方法\nsummary: bounded claim\ntags: [scope]\n---\n# Source-led method\nOriginal body with source.\n')
    (library / 'scope-named.md').write_text('# Missing metadata; directly searchable\nA different body\n')
    hits = workspace.search_materials(root, ['scope'])
    assert hits[0]['source_location'] == '.research/writing-materials/method.md'
    assert hits[0]['match_kind'] == 'tag'
    assert 'Original body with source' in hits[0]['text']
    assert hits[1]['match_kind'] == 'title'
    (library / 'scope-named.md').write_text('# No metadata\nunique_body_topic remains discoverable\n')
    hits = workspace.search_materials(root, ['unique_body_topic'])
    assert len(hits) == 1 and hits[0]['match_kind'] == 'text'
    assert 'unique_body_topic' in hits[0]['text']


def test_missing_materials_or_habits_do_not_initialize_a_library(project):
    project, root = project
    assert workspace.search_materials(root, ['none']) == []
    assert workspace.load_active_habits(root) == []
    assert not (project / '.research/writing-materials').exists()


def test_confirmed_style_feedback_preserves_free_prose_and_prior_record(project):
    project, root = project
    library = project / '.research/writing-materials'
    library.mkdir()
    style = library / 'writing-style.md'
    user_text = '# User prose must survive\n\nAn unrelated method and its source.\n'
    style.write_text(user_text)
    first = workspace.confirm_habit(root, {'scope': 'intro', 'preference': 'state the relation directly', 'source_paragraph': 'P1/user-confirmation'}, confirmed_at='2026-10-26')
    second = workspace.confirm_habit(root, {'scope': 'intro', 'preference': 'keep the confirmed condition', 'source_paragraph': 'P2/user-confirmation'}, confirmed_at='2026-10-26', supersedes=first)
    assert style.read_text().startswith(user_text)
    records = workspace.load_active_habits(root, section='intro')
    assert [record['id'] for record in records] == [second]
    assert 'superseded' in style.read_text() and first in style.read_text()
    assert 'P1/user-confirmation' in style.read_text() and 'P2/user-confirmation' in style.read_text()


def test_draft_and_snapshots_stay_in_outputs_without_overwriting_external_original(project, tmp_path):
    project, root = project
    external = tmp_path / 'original.md'
    external.write_text('unchanged external original\n')
    proposal = tmp_path / 'accepted.md'
    proposal.write_text('user accepted paragraph\n')
    target = workspace.update_working_draft(root, proposal)
    assert target.read_text() == 'user accepted paragraph\n'
    assert external.read_text() == 'unchanged external original\n'
    saved = workspace.snapshot_working_draft(root, timestamp='confirmed-1')
    assert saved.is_relative_to(project / '.research/outputs')
    with pytest.raises(FileExistsError):
        workspace.snapshot_working_draft(root, timestamp='confirmed-1')
    (root / 'writing-project.yaml').write_text('current_working_draft: ../../outside.md\n')
    with pytest.raises(workspace.WritingWorkspaceError, match='escapes'):
        workspace.update_working_draft(root, proposal)


def test_legacy_workspace_and_escaping_material_directory_are_rejected(project, tmp_path):
    project, root = project
    old = tmp_path / '07-论文写作库'
    old.mkdir()
    (old / 'writing-project.yaml').write_text('{}\n')
    with pytest.raises(workspace.WritingWorkspaceError, match='migrate'):
        workspace.search_materials(old, ['scope'])
    outside = tmp_path / 'outside'
    outside.mkdir()
    (project / '.research/writing-materials').symlink_to(outside)
    with pytest.raises(workspace.WritingWorkspaceError, match='escape'):
        workspace.search_materials(root, ['scope'])
