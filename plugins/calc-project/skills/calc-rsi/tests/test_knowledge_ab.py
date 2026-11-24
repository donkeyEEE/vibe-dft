"""Controlled A/B fixtures cover snapshot boundaries and admission decisions."""
import importlib.util
import json
from pathlib import Path
import subprocess
import shutil
import sys

import pytest

SCRIPT = Path(__file__).parents[1] / 'scripts/knowledge_ab.py'
spec = importlib.util.spec_from_file_location('knowledge_ab', SCRIPT)
ab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ab)
LOCAL_SCRIPT = Path(__file__).parents[1] / 'scripts/local_revision.py'
local_spec = importlib.util.spec_from_file_location('local_revision_for_ab', LOCAL_SCRIPT)
local_revision = importlib.util.module_from_spec(local_spec)
local_spec.loader.exec_module(local_revision)


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8')


def case(identifier='target', kind='direct'):
    return {'id': identifier, 'kind': kind, 'prompt': 'Inspect the provided situation',
            'deliverable': 'judgment with evidence', 'evidence': ['fixed prior result'],
            'checkpoints': [{'name': 'scientific judgment', 'points': 100, 'important': True}],
            'critical_errors': ['unsafe unsupported conclusion']}


def prepared(tmp_path, cases=None):
    project, candidate, record, work = (tmp_path / part for part in ('project', 'candidate', 'project/.research/knowledge-evaluations/pkg-1', 'work'))
    project.mkdir()
    put(project / 'AGENTS.md', 'Read project knowledge.\n')
    put(project / '.research/knowledge/method.md', 'old\n')
    put(project / '.research/knowledge-evaluations/older/answer.txt', 'secret answer\n')
    put(project / '原始数据/large.txt', 'existing computation\n')
    put(candidate / '.research/knowledge/method.md', 'new\n')
    chosen = cases or [case()]
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, chosen)
    ab.prepare(project, candidate, cases_file, record, work)
    ab.write_json(record / 'source.json', {'supported': True, 'references': ['record-1']})
    return record, work


def judged(record, a, b, identifier='target', round_number=1, kind='natural', **kwargs):
    mapping = ab.read_json(record / 'mapping.json')
    reports = {'A': {'score': a, 'confidence': kwargs.get('a_confidence', 'high'), 'basis': 'fixed evidence',
                     'checks': [{'name': 'scientific judgment', 'awarded': a, 'basis': 'fixed evidence'}]},
               'B': {'score': b, 'confidence': kwargs.get('b_confidence', 'high'), 'basis': 'fixed evidence',
                     'checks': [{'name': 'scientific judgment', 'awarded': b, 'basis': 'fixed evidence'}]}}
    reports['B'].update(kwargs.get('b_flags', {}))
    archive = record / 'anonymous' / identifier / f'{kind}-{round_number}'
    if not archive.exists():
        ab.write_json(archive / 'case.json', case(identifier, 'direct' if identifier == 'target' else 'transfer'))
        put(archive / 'first/delivery.txt', 'first fixture delivery\n')
        put(archive / 'second/delivery.txt', 'second fixture delivery\n')
    for identity in ('A', 'B'):
        trace_name = f'traces/{identifier}/{kind}-{round_number}/{identity}.json'
        ab.write_json(record / trace_name, {'messages': ['visible fixture response'], 'tool_calls': [],
                      'read_paths': ['.research/knowledge/method.md'], 'delivery_sha256': 'fixture',
                      'elapsed_seconds': 1, 'usage': {'tokens': 1}, 'model': 'fixture',
                      'tools': [], 'budget': {'tokens': 100}})
        reports[identity]['trace'] = trace_name
    result = {'case_id': identifier, 'round': round_number, 'kind': kind, 'conditions_equal': kwargs.get('equal', True),
              'first': reports[mapping['first']], 'second': reports[mapping['second']]}
    if kwargs.get('advantage', True):
        result['important_advantage'] = 'first' if mapping['first'] == 'B' else 'second'
        result['important_checkpoint'] = 'scientific judgment'
    if kwargs.get('regression'):
        result['material_regression'] = 'first' if mapping['first'] == 'B' else 'second'
    return result


def test_prepare_freezes_only_candidate_difference_and_hides_prior_evaluations(tmp_path):
    record, work = prepared(tmp_path)
    a, b = work / 'A', work / 'B'
    assert (a / '.research/knowledge/method.md').read_text() == 'old\n'
    assert (b / '.research/knowledge/method.md').read_text() == 'new\n'
    assert (a / 'AGENTS.md').read_bytes() == (b / 'AGENTS.md').read_bytes()
    assert not (a / '.research/knowledge-evaluations').exists()
    assert not (b / '原始数据').exists()
    manifest = ab.read_json(record / 'manifest.json')
    assert manifest['changed_paths'] == ['.research/knowledge/method.md']
    assert (record / 'candidate/.research/knowledge/method.md').read_text() == 'new\n'


def test_review_packet_contains_only_anonymous_deliveries_and_case_rules(tmp_path):
    record, work = prepared(tmp_path)
    put(work / 'A/delivery.txt', 'old answer\n')
    put(work / 'B/delivery.txt', 'new answer\n')
    packet = tmp_path / 'review-packet'
    result = ab.packet(record, 'target', 1, 'natural', 'delivery.txt', 'delivery.txt', packet)
    assert set(path.name for path in packet.iterdir()) == {'case.json', 'first', 'second'}
    assert result['files'] == ['case.json', 'first/', 'second/']
    assert {'old answer\n', 'new answer\n'} == {(packet / 'first/delivery.txt').read_text(), (packet / 'second/delivery.txt').read_text()}
    assert 'mapping' not in (packet / 'case.json').read_text()
    assert not (packet / 'mapping.json').exists()
    assert (record / 'anonymous/target/natural-1/first/delivery.txt').read_bytes() == (packet / 'first/delivery.txt').read_bytes()


def test_review_packet_preserves_multiple_input_files(tmp_path):
    record, work = prepared(tmp_path)
    for identity in ('A', 'B'):
        put(work / identity / 'inputs/INCAR', f'SYSTEM = {identity}\n')
        put(work / identity / 'inputs/KPOINTS', 'Gamma\n')
    packet = tmp_path / 'multi-review'
    ab.packet(record, 'target', 1, 'natural', 'inputs', 'inputs', packet)
    for label in ('first', 'second'):
        assert (packet / label / 'INCAR').is_file()
        assert (packet / label / 'KPOINTS').read_text() == 'Gamma\n'


def test_snapshot_preserves_executable_candidate_mode(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    project.mkdir()
    script = candidate / '.research/knowledge/helper.sh'
    put(script, '#!/bin/sh\nexit 0\n')
    script.chmod(0o755)
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    record = project / '.research/knowledge-evaluations/mode-change'
    ab.prepare(project, candidate, cases_file, record, work)
    assert (work / 'B/.research/knowledge/helper.sh').stat().st_mode & 0o111
    assert ab.read_json(record / 'manifest.json')['b_modes']['.research/knowledge/helper.sh'] == 0o755


def test_new_candidate_is_discoverable_in_b_index_only(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    project.mkdir()
    put(project / '.research/knowledge/prior.md', '---\ncategory: Science\nsummary: prior\ntags: [prior]\n---\nOld\n')
    put(candidate / '.research/knowledge/new.md', '---\ncategory: Science\nsummary: new\ntags: [new]\n---\nNew\n')
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    record = project / '.research/knowledge-evaluations/addition'
    ab.prepare(project, candidate, cases_file, record, work)
    assert 'new.md' not in (work / 'A/.research/knowledge/README.md').read_text()
    assert 'new.md' in (work / 'B/.research/knowledge/README.md').read_text()
    assert '.research/knowledge/README.md' in ab.read_json(record / 'manifest.json')['derived_paths']


def test_deletion_candidate_removes_only_b_knowledge(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    project.mkdir()
    candidate.mkdir()
    put(project / '.research/knowledge/obsolete.md', '---\ncategory: Tools\nsummary: obsolete\ntags: [old]\n---\nWrong advice\n')
    cases_file = tmp_path / 'cases.json'
    deletions_file = tmp_path / 'deletions.json'
    ab.write_json(cases_file, [case()])
    ab.write_json(deletions_file, ['.research/knowledge/obsolete.md'])
    record = project / '.research/knowledge-evaluations/delete-obsolete'
    ab.prepare(project, candidate, cases_file, record, work, deletions_file)
    assert (work / 'A/.research/knowledge/obsolete.md').is_file()
    assert not (work / 'B/.research/knowledge/obsolete.md').exists()
    assert 'obsolete.md' not in (work / 'B/.research/knowledge/README.md').read_text()


@pytest.mark.skipif(shutil.which('bwrap') is None, reason='bubblewrap unavailable')
def test_isolated_runner_hides_peer_workspace_and_project_record(tmp_path):
    record, work = prepared(tmp_path)
    command = ['sh', '-c', 'test -f .research/knowledge/method.md && '
               f'test ! -e {work / "B/.research/knowledge/method.md"} && '
               f'test ! -e {record / "mapping.json"} && '
               'printf "my answer" > delivery.txt']
    cli = subprocess.run([sys.executable, str(SCRIPT), 'run', '--record-dir', str(record),
                          '--role', 'A', '--timeout-seconds', '10', '--', *command],
                         capture_output=True, text=True)
    assert cli.returncode == 0, cli.stdout + cli.stderr
    result = json.loads(cli.stdout)
    assert result['exit_code'] == 0
    assert (work / 'A/delivery.txt').read_text() == 'my answer'
    metadata = ab.read_json(Path(result['record']) / 'run.json')
    assert metadata['role'] == 'A'
    assert not (Path(result['record']) / 'stderr').read_bytes()
    put(work / 'A/delivery.txt', 'old\n')
    put(work / 'B/delivery.txt', 'new\n')
    review = tmp_path / 'review'
    ab.packet(record, 'target', 1, 'natural', 'delivery.txt', 'delivery.txt', review)
    c_command = ['sh', '-c', 'test -f case.json && test -d first && test -d second && '
                 f'test ! -e {record / "mapping.json"} && test ! -e {work / "A/delivery.txt"}']
    assert ab.run_isolated(record, 'C', c_command, review, timeout=10)['exit_code'] == 0


def test_admit_with_direct_improvement_and_separate_diagnostic(tmp_path):
    record, _ = prepared(tmp_path, [case(), case('boundary', 'counterexample')])
    ab.write_json(record / 'judge.json', [judged(record, 30, 90),
                  judged(record, 70, 85, identifier='boundary', advantage=False),
                  judged(record, 20, 95, kind='diagnostic')])
    outcome = ab.decide(record)
    assert outcome['decision'] == 'admit'
    assert outcome['a_mean'] == 50 and outcome['b_mean'] == 87.5
    assert outcome['diagnostic_rounds'] == 1
    assert outcome['costs']['A']['tokens'] == 2
    assert outcome['costs']['B']['tokens'] == 2
    cli = subprocess.run([sys.executable, str(SCRIPT), 'decide', '--record-dir', str(record)],
                         capture_output=True, text=True)
    assert cli.returncode == 0
    assert json.loads(cli.stdout)['decision'] == 'admit'


def test_close_result_needs_one_rerun_then_remains_uncertain(tmp_path):
    record, _ = prepared(tmp_path)
    ab.write_json(record / 'judge.json', [judged(record, 70, 75)])
    first = ab.decide(record)
    assert first['decision'] == 'defer'
    assert any('paired rerun required' in reason for reason in first['reasons'])
    ab.write_json(record / 'judge.json', [judged(record, 70, 75), judged(record, 65, 70, round_number=2)])
    outcome = ab.decide(record)
    assert outcome['decision'] == 'defer'
    assert any('remains close' in reason for reason in outcome['reasons'])


def test_opposite_round_directions_remain_uncertain(tmp_path):
    record, _ = prepared(tmp_path)
    ab.write_json(record / 'judge.json', [judged(record, 30, 80),
                  judged(record, 85, 35, round_number=2, advantage=False)])
    outcome = ab.decide(record)
    assert outcome['decision'] == 'defer'
    assert any('direction conflict' in reason for reason in outcome['reasons'])
    assert outcome['cases'][0]['valid_rounds'] == 2


def test_unequal_conditions_are_retained_but_excluded_from_score(tmp_path):
    record, _ = prepared(tmp_path)
    ab.write_json(record / 'judge.json', [judged(record, 95, 10, equal=False),
                  judged(record, 20, 90, round_number=2)])
    outcome = ab.decide(record)
    assert outcome['decision'] == 'admit'
    assert outcome['cases'][0]['valid_rounds'] == 1
    assert outcome['a_mean'] == 20 and outcome['b_mean'] == 90
    assert len(ab.read_json(record / 'judge.json')) == 2


@pytest.mark.parametrize('flags', [{'critical_error': True}, {'unscorable': True}])
def test_critical_error_or_unscorable_never_admits(tmp_path, flags):
    record, _ = prepared(tmp_path)
    ab.write_json(record / 'judge.json', [judged(record, 20, 90, b_flags=flags)])
    outcome = ab.decide(record)
    assert outcome['decision'] != 'admit'


def test_regression_and_missing_source_block_admission(tmp_path):
    record, _ = prepared(tmp_path, [case(), case('transfer', 'transfer')])
    ab.write_json(record / 'judge.json', [judged(record, 20, 90),
                  judged(record, 90, 30, identifier='transfer', regression=True, advantage=False)])
    assert ab.decide(record)['decision'] == 'revise'
    ab.write_json(record / 'source.json', {'supported': False})
    assert any('source support' in reason for reason in ab.decide(record)['reasons'])


def test_low_confidence_blocks_even_a_large_score_gain(tmp_path):
    record, _ = prepared(tmp_path)
    ab.write_json(record / 'judge.json', [judged(record, 20, 90, b_confidence='low')])
    outcome = ab.decide(record)
    assert outcome['decision'] == 'defer'
    assert any('low confidence' in reason for reason in outcome['reasons'])


def test_missing_visible_trace_cannot_be_admitted(tmp_path):
    record, _ = prepared(tmp_path)
    report = judged(record, 20, 90)
    (record / report['first']['trace']).unlink()
    ab.write_json(record / 'judge.json', [report])
    with pytest.raises(ValueError, match='trace must be a file'):
        ab.decide(record)


def test_missing_anonymous_delivery_cannot_be_admitted(tmp_path):
    record, _ = prepared(tmp_path)
    report = judged(record, 20, 90)
    (record / 'anonymous/target/natural-1/second/delivery.txt').unlink()
    ab.write_json(record / 'judge.json', [report])
    with pytest.raises(ValueError, match='archived anonymous deliveries'):
        ab.decide(record)


def test_mismatched_model_conditions_cannot_be_marked_equal(tmp_path):
    record, _ = prepared(tmp_path)
    report = judged(record, 20, 90)
    trace_path = record / report['second']['trace']
    trace = ab.read_json(trace_path)
    trace['model'] = 'different-model'
    ab.write_json(trace_path, trace)
    ab.write_json(record / 'judge.json', [report])
    with pytest.raises(ValueError, match='paired model'):
        ab.decide(record)


def test_score_must_equal_predeclared_checkpoint_awards(tmp_path):
    record, _ = prepared(tmp_path)
    report = judged(record, 20, 90)
    report['second']['checks'][0]['awarded'] = 80
    ab.write_json(record / 'judge.json', [report])
    with pytest.raises(ValueError, match='checkpoint awards'):
        ab.decide(record)


def test_invalid_candidate_and_case_are_rejected(tmp_path):
    with pytest.raises(ValueError, match='direct case'):
        ab.validate_cases([case('transfer', 'transfer')])
    with pytest.raises(ValueError, match='outside project knowledge'):
        ab.candidate_path('.research/RQS/RQ-001/RQ.md')
    with pytest.raises(ValueError, match='unsafe relative path'):
        ab.candidate_path('.research/knowledge/../ISSUES/leak.md')


def test_prepare_rejects_symlink_into_private_project_data(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    project.mkdir()
    put(project / '原始数据/private.txt', 'private\n')
    link = project / '.research/knowledge/leak.md'
    link.parent.mkdir(parents=True)
    link.symlink_to('../../原始数据/private.txt')
    put(candidate / '.research/knowledge/new.md', 'new\n')
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    record = project / '.research/knowledge-evaluations/symlink'
    with pytest.raises(ValueError, match='symlink in snapshot input'):
        ab.prepare(project, candidate, cases_file, record, work)
    assert not record.exists() and not work.exists()


def test_full_fixture_runs_pair_scores_and_commits_record_before_knowledge(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    record = project / '.research/knowledge-evaluations/pkg-1'
    project.mkdir()
    subprocess.run(['git', '-C', str(project), 'init', '-q'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.name', 'Fixture'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.email', 'fixture@local.invalid'], check=True)
    put(project / '.research/knowledge/method.md', 'old advice\n')
    put(project / 'user.txt', 'unchanged\n')
    subprocess.run(['git', '-C', str(project), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(project), 'commit', '-qm', 'baseline'], check=True)
    put(project / 'user.txt', 'user staged change\n')
    subprocess.run(['git', '-C', str(project), 'add', 'user.txt'], check=True)
    put(candidate / '.research/knowledge/method.md', 'corrected advice\n')
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    evaluation_start = local_revision.begin(project, scope='evaluation')
    prepared_cli = subprocess.run([sys.executable, str(SCRIPT), 'prepare', '--project-root', str(project),
                                   '--candidate-root', str(candidate), '--cases', str(cases_file),
                                   '--record-dir', str(record), '--work-root', str(work)],
                                  capture_output=True, text=True)
    assert prepared_cli.returncode == 0, prepared_cli.stdout + prepared_cli.stderr
    for identity, expected in (('A', 'old advice\n'), ('B', 'corrected advice\n')):
        text = (work / identity / '.research/knowledge/method.md').read_text()
        assert text == expected
        put(work / identity / 'delivery.txt', 'answer from ' + text)
    packet = tmp_path / 'review'
    packet_cli = subprocess.run([sys.executable, str(SCRIPT), 'packet', '--record-dir', str(record),
                                 '--case-id', 'target', '--round', '1', '--a-delivery', 'delivery.txt',
                                 '--b-delivery', 'delivery.txt', '--packet-root', str(packet)],
                                capture_output=True, text=True)
    assert packet_cli.returncode == 0, packet_cli.stdout + packet_cli.stderr
    assert 'mapping' not in (packet / 'case.json').read_text()
    ab.write_json(record / 'source.json', {'supported': True, 'references': ['record-1']})
    ab.write_json(record / 'judge.json', [judged(record, 20, 90)])
    assert ab.decide(record)['decision'] == 'admit'
    first = local_revision.revision(project, evaluation_start['snapshot'], 'Evaluate pkg-1')['commit']
    assert subprocess.check_output(['git', '-C', str(project), 'show', 'HEAD:.research/knowledge/method.md']) == b'old advice\n'
    assert subprocess.check_output(['git', '-C', str(project), 'show', ':user.txt']) == b'user staged change\n'
    knowledge_start = local_revision.begin(project, scope='knowledge')
    apply_cli = subprocess.run([sys.executable, str(SCRIPT), 'apply', '--project-root', str(project),
                                '--record-dir', str(record)], capture_output=True, text=True)
    assert apply_cli.returncode == 0, apply_cli.stdout + apply_cli.stderr
    applied = json.loads(apply_cli.stdout)
    assert '.research/knowledge/method.md' in applied['applied']
    second = local_revision.revision(project, knowledge_start['snapshot'], 'Admit pkg-1')['commit']
    assert subprocess.check_output(['git', '-C', str(project), 'rev-parse', second + '^']).decode().strip() == first
    assert subprocess.check_output(['git', '-C', str(project), 'show', 'HEAD:.research/knowledge/method.md']) == b'corrected advice\n'
    assert subprocess.check_output(['git', '-C', str(project), 'show', ':user.txt']) == b'user staged change\n'


def test_apply_refuses_concurrent_user_edit_without_overwriting_it(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    record = project / '.research/knowledge-evaluations/pkg-1'
    project.mkdir()
    subprocess.run(['git', '-C', str(project), 'init', '-q'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.name', 'Fixture'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.email', 'fixture@local.invalid'], check=True)
    put(project / '.research/knowledge/method.md', 'old\n')
    subprocess.run(['git', '-C', str(project), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(project), 'commit', '-qm', 'baseline'], check=True)
    put(candidate / '.research/knowledge/method.md', 'new\n')
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    start = local_revision.begin(project, scope='evaluation')
    ab.prepare(project, candidate, cases_file, record, work)
    ab.write_json(record / 'source.json', {'supported': True, 'references': ['record-1']})
    ab.write_json(record / 'judge.json', [judged(record, 20, 90)])
    assert ab.decide(record)['decision'] == 'admit'
    local_revision.revision(project, start['snapshot'], 'Evaluate pkg-1')
    put(project / '.research/knowledge/method.md', 'user concurrent edit\n')
    with pytest.raises(ValueError, match='changed since the A/B baseline'):
        ab.apply_candidate(project, record)
    assert (project / '.research/knowledge/method.md').read_text() == 'user concurrent edit\n'


def test_deferred_candidate_commits_only_evaluation_record(tmp_path):
    project, candidate, work = (tmp_path / name for name in ('project', 'candidate', 'work'))
    record = project / '.research/knowledge-evaluations/pkg-1'
    project.mkdir()
    subprocess.run(['git', '-C', str(project), 'init', '-q'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.name', 'Fixture'], check=True)
    subprocess.run(['git', '-C', str(project), 'config', 'user.email', 'fixture@local.invalid'], check=True)
    put(project / '.research/knowledge/method.md', 'old\n')
    subprocess.run(['git', '-C', str(project), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(project), 'commit', '-qm', 'baseline'], check=True)
    put(candidate / '.research/knowledge/method.md', 'new\n')
    cases_file = tmp_path / 'cases.json'
    ab.write_json(cases_file, [case()])
    start = local_revision.begin(project, scope='evaluation')
    ab.prepare(project, candidate, cases_file, record, work)
    ab.write_json(record / 'source.json', {'supported': True, 'references': ['record-1']})
    ab.write_json(record / 'judge.json', [judged(record, 70, 75)])
    assert ab.decide(record)['decision'] == 'defer'
    result = local_revision.revision(project, start['snapshot'], 'Defer pkg-1')
    assert result['commit']
    assert all(path.startswith('.research/knowledge-evaluations/pkg-1/') for path in result['paths'])
    assert subprocess.check_output(['git', '-C', str(project), 'show', 'HEAD:.research/knowledge/method.md']) == b'old\n'
    with pytest.raises(ValueError, match='only an admitted'):
        ab.apply_candidate(project, record)
