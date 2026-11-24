#!/usr/bin/env python3
"""Prepare isolated project snapshots and summarize anonymous knowledge A/B scores."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys
import time
import uuid

EVALUATIONS = Path('.research/knowledge-evaluations')
IGNORED_DIRS = {'.git', '.calc-project', '__pycache__', '.pytest_cache', '原始数据'}
KINDS = {'direct', 'transfer', 'counterexample'}
CONFIDENCE = {'low': 0, 'medium': 1, 'high': 2}
INDEXES = {'.research/knowledge/README.md', '.research/writing-materials/README.md'}


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def relative_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or not path.parts or any(part in {'.', '..'} for part in path.parts):
        raise ValueError(f'unsafe relative path: {value}')
    return path


def candidate_path(value: str) -> Path:
    path = relative_path(value)
    if not (value.startswith('.research/knowledge/') or value.startswith('.research/writing-materials/')
            or value == '.research/README.md'):
        raise ValueError(f'candidate file is outside project knowledge: {value}')
    if path.name == 'README.md' and path.parent in {Path('.research/knowledge'), Path('.research/writing-materials')}:
        raise ValueError('knowledge index is derived; do not put it in a candidate package')
    return path


def validate_cases(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError('cases must be a nonempty list')
    identifiers = set()
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get('id'), str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', case['id']):
            raise ValueError('each case needs a path-safe id')
        if case['id'] in identifiers:
            raise ValueError('duplicate case id')
        identifiers.add(case['id'])
        if case.get('kind') not in KINDS:
            raise ValueError('case kind must be direct, transfer or counterexample')
        if not case.get('prompt') or not case.get('deliverable') or not case.get('evidence'):
            raise ValueError('case needs prompt, deliverable and reviewer evidence')
        checks = case.get('checkpoints')
        if not isinstance(checks, list) or not checks or sum(point.get('points', 0) for point in checks) != 100:
            raise ValueError('case checkpoint points must total 100')
        if any(not isinstance(point.get('points'), int) or point['points'] <= 0 or not point.get('name') for point in checks):
            raise ValueError('each checkpoint needs a name and positive integer points')
        if len({point['name'] for point in checks}) != len(checks):
            raise ValueError('checkpoint names must be unique within a case')
        if case['kind'] == 'direct' and not any(point.get('important') is True for point in checks):
            raise ValueError('direct case needs a predefined important checkpoint')
        if not case.get('critical_errors'):
            raise ValueError('case needs predefined critical errors')
    if not any(case['kind'] == 'direct' for case in cases):
        raise ValueError('at least one direct case is required')


def files_under(root: Path):
    root = root.resolve()
    for directory, names, files in os.walk(root, followlinks=False):
        parent = Path(directory)
        kept = []
        for name in sorted(names):
            path = parent / name
            relative = path.relative_to(root)
            if name in IGNORED_DIRS or relative.parts[:2] == EVALUATIONS.parts:
                continue
            if path.is_symlink():
                raise ValueError(f'symlink in snapshot input: {relative}')
            kept.append(name)
        names[:] = kept
        for name in sorted(files):
            path = parent / name
            relative = path.relative_to(root)
            if name in IGNORED_DIRS or relative.parts[:2] == EVALUATIONS.parts:
                continue
            if path.is_symlink():
                raise ValueError(f'symlink in snapshot input: {relative}')
            if path.is_file():
                yield relative, path


def snapshot_files(root: Path, target: Path):
    hashes = {}
    for relative, source in files_under(root):
        data = source.read_bytes()
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        hashes[relative.as_posix()] = hashlib.sha256(data).hexdigest()
    return hashes


def signature(path: Path):
    if path.is_symlink():
        raise ValueError(f'symlink is not a project knowledge file: {path}')
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f'expected a regular file: {path}')
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'mode': stat.S_IMODE(path.stat().st_mode)}


def rebuild_indexes(project: Path):
    tool = Path(__file__).resolve().parents[2] / 'calc-setup/scripts/research_library.py'
    result = subprocess.run([sys.executable, str(tool), 'index', '--project-root', str(project)],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError('could not rebuild snapshot indexes: ' + result.stdout + result.stderr)


def prepare(project: Path, candidate: Path, cases_file: Path, record: Path, work: Path, deletions_file: Path | None = None):
    project, candidate, record, work = (path.resolve() for path in (project, candidate, record, work))
    if not (project.is_dir() and candidate.is_dir()) or record.exists() or work.exists():
        raise ValueError('project and candidate must exist; record and work destinations must be new')
    if (record.parent != project / EVALUATIONS or work.is_relative_to(project)
            or candidate.is_relative_to(project) or work.is_relative_to(candidate)
            or candidate.is_relative_to(work)):
        raise ValueError('record must be one candidate directory under project evaluations; candidate and work must be outside project')
    if not record.name or record.name in {'.', '..'}:
        raise ValueError('candidate id is missing')
    cases = read_json(cases_file)
    validate_cases(cases)
    deleted = read_json(deletions_file) if deletions_file else []
    if not isinstance(deleted, list):
        raise ValueError('deletions must be a list')
    deleted_paths = [candidate_path(name) for name in deleted]
    additions = []
    for relative, source in files_under(candidate):
        candidate_path(relative.as_posix())
        additions.append((relative, source))
    if not additions and not deleted_paths:
        raise ValueError('candidate package has no changes')
    if set(deleted_paths) & {relative for relative, _ in additions}:
        raise ValueError('candidate both replaces and deletes one path')
    work.mkdir(parents=True)
    try:
        a, b = work / 'A', work / 'B'
        a.mkdir()
        source_hashes = snapshot_files(project, a)
        source_modes = {relative.as_posix(): stat.S_IMODE(path.stat().st_mode) for relative, path in files_under(project)}
        rebuild_indexes(a)
        shutil.copytree(a, b)
        for relative in deleted_paths:
            target = b / relative
            if not target.is_file():
                raise ValueError(f'deletion target does not exist: {relative}')
            target.unlink()
        for relative, source in additions:
            target = b / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        rebuild_indexes(b)
        changed = sorted({path.as_posix() for path in deleted_paths} | {path.as_posix() for path, _ in additions})
        baseline = {relative.as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for relative, path in files_under(a)}
        after = {relative.as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for relative, path in files_under(b)}
        a_modes = {relative.as_posix(): stat.S_IMODE(path.stat().st_mode) for relative, path in files_under(a)}
        b_modes = {relative.as_posix(): stat.S_IMODE(path.stat().st_mode) for relative, path in files_under(b)}
        if any((baseline.get(path), a_modes.get(path)) == (after.get(path), b_modes.get(path)) for path in changed):
            raise ValueError('candidate contains a path with no content change')
        differing = {path for path in baseline.keys() | after.keys()
                     if (baseline.get(path), a_modes.get(path)) != (after.get(path), b_modes.get(path))}
        derived = sorted(differing - set(changed))
        if set(derived) - INDEXES:
            raise ValueError('snapshot difference escapes candidate and derived indexes')
        apply_indexes = sorted(path for path in INDEXES
                               if (source_hashes.get(path), source_modes.get(path)) != (after.get(path), b_modes.get(path)))
        mapping = {'first': secrets.choice(['A', 'B'])}
        mapping['second'] = 'B' if mapping['first'] == 'A' else 'A'
        record.mkdir(parents=True)
        write_json(record / 'cases.json', cases)
        write_json(record / 'mapping.json', mapping)
        write_json(record / 'manifest.json', {'schema_version': 1, 'candidate_id': record.name,
                   'project_root': str(project), 'candidate_root': str(candidate), 'work_root': str(work),
                   'changed_paths': changed, 'deleted_paths': [path.as_posix() for path in deleted_paths],
                   'derived_paths': derived, 'apply_indexes': apply_indexes,
                   'source_sha256': source_hashes, 'source_modes': source_modes,
                   'a_sha256': baseline, 'b_sha256': after, 'a_modes': a_modes, 'b_modes': b_modes,
                   'workspaces': {'A': str(a), 'B': str(b)}})
        for relative, source in additions:
            target = record / 'candidate' / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        for name in apply_indexes:
            source = b / name
            target = record / 'indexes' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        return {'record': str(record), 'workspaces': {'A': str(a), 'B': str(b)}, 'mapping': mapping, 'changed_paths': changed}
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(record, ignore_errors=True)
        raise


def side(result, mapping, identity):
    return result['first'] if mapping['first'] == identity else result['second']


def copy_delivery(source: Path, target: Path):
    target.mkdir(parents=True)
    if source.is_file():
        shutil.copy2(source, target / source.name)
        return
    if not source.is_dir():
        raise ValueError('delivery must be a file or directory')
    for path in source.rglob('*'):
        relative = path.relative_to(source)
        if path.is_symlink():
            raise ValueError('delivery contains a symlink')
        destination = target / relative
        if path.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        elif path.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)


def packet(record: Path, case_id: str, round_number: int, kind: str, a_delivery: str, b_delivery: str, packet_root: Path):
    record, packet_root = record.resolve(), packet_root.resolve()
    if packet_root.exists() or packet_root.is_relative_to(record.parent.parent.parent):
        raise ValueError('review packet must be a new directory outside the project')
    cases = read_json(record / 'cases.json')
    case = next((item for item in cases if item['id'] == case_id), None)
    if case is None or round_number < 1 or kind not in {'natural', 'diagnostic'}:
        raise ValueError('unknown case or round')
    manifest = read_json(record / 'manifest.json')
    mapping = read_json(record / 'mapping.json')
    sources = {}
    for identity, name in (('A', a_delivery), ('B', b_delivery)):
        relative = relative_path(name)
        workspace = Path(manifest['workspaces'][identity]).resolve()
        source = (workspace / relative).resolve()
        if not source.is_relative_to(workspace) or not source.exists() or (workspace / relative).is_symlink():
            raise ValueError('delivery must be a file or directory inside its assigned workspace')
        sources[identity] = source
    archive = record / 'anonymous' / case_id / f'{kind}-{round_number}'
    if archive.exists():
        raise ValueError('anonymous delivery archive already exists')
    packet_root.mkdir(parents=True)
    archive.mkdir(parents=True)
    try:
        write_json(packet_root / 'case.json', case)
        write_json(archive / 'case.json', case)
        for label in ('first', 'second'):
            copy_delivery(sources[mapping[label]], packet_root / label)
            copy_delivery(sources[mapping[label]], archive / label)
    except Exception:
        shutil.rmtree(packet_root, ignore_errors=True)
        shutil.rmtree(archive, ignore_errors=True)
        raise
    return {'packet': str(packet_root), 'case_id': case_id, 'round': round_number, 'kind': kind,
            'files': ['case.json', 'first/', 'second/']}


def run_isolated(record: Path, role: str, command: list[str], packet_root: Path | None = None, timeout: int = 3600):
    binary = shutil.which('bwrap')
    if binary is None:
        raise ValueError('bubblewrap is unavailable; isolation is required for this evaluation')
    if not command or timeout <= 0:
        raise ValueError('isolated run needs a command and positive timeout')
    record = record.resolve()
    manifest = read_json(record / 'manifest.json')
    project = Path(manifest['project_root']).resolve()
    candidate = Path(manifest['candidate_root']).resolve()
    work = Path(manifest['work_root']).resolve()
    if role in {'A', 'B'}:
        visible = Path(manifest['workspaces'][role]).resolve()
    elif role == 'C' and packet_root is not None:
        visible = packet_root.resolve()
        if any(visible.is_relative_to(hidden) or hidden.is_relative_to(visible) for hidden in (project, candidate, work)):
            raise ValueError('review packet must be separate from project, candidate and work roots')
    else:
        raise ValueError('role must be A, B, or C with a packet root')
    if not visible.is_dir() or visible.is_relative_to(project):
        raise ValueError('assigned workspace must exist outside the project')
    mounts = [binary, '--die-with-parent', '--ro-bind', '/', '/', '--dev-bind', '/dev', '/dev',
              '--proc', '/proc']
    for hidden in (project, candidate, work):
        if not hidden.is_relative_to(Path('/tmp')):
            mounts += ['--tmpfs', str(hidden)]
    mounts += ['--tmpfs', '/tmp', '--bind', str(visible), '/tmp/workspace',
               '--chdir', '/tmp/workspace', '--'] + command
    started = time.monotonic()
    try:
        result = subprocess.run(mounts, capture_output=True, timeout=timeout)
        status, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as error:
        status, stdout, stderr = 124, error.stdout or b'', error.stderr or b''
    destination = record / 'commands' / uuid.uuid4().hex
    destination.mkdir(parents=True)
    (destination / 'stdout').write_bytes(stdout)
    (destination / 'stderr').write_bytes(stderr)
    metadata = {'schema_version': 1, 'role': role, 'command': command, 'exit_code': status,
                'elapsed_seconds': time.monotonic() - started, 'visible_root': str(visible)}
    write_json(destination / 'run.json', metadata)
    return {'exit_code': status, 'record': str(destination), 'elapsed_seconds': metadata['elapsed_seconds']}


def apply_candidate(project: Path, record: Path):
    project, record = project.resolve(), record.resolve()
    manifest_file = record / 'manifest.json'
    manifest = read_json(manifest_file)
    if project != Path(manifest['project_root']).resolve() or record.parent != project / EVALUATIONS:
        raise ValueError('record does not belong to this project')
    decision_file = record / 'decision.json'
    decision = read_json(decision_file)
    if decision.get('decision') != 'admit':
        raise ValueError('only an admitted candidate may enter formal knowledge')
    status = subprocess.run(['git', '-C', str(project), 'status', '--porcelain', '-z', '--untracked-files=all',
                             '--', record.relative_to(project).as_posix()], capture_output=True)
    if status.returncode or status.stdout:
        raise ValueError('evaluation record has uncommitted changes')
    if decide(record, write=False) != decision:
        raise ValueError('admission decision no longer matches the recorded scores')
    def require_committed(path: Path):
        relative = path.relative_to(project).as_posix()
        committed = subprocess.run(['git', '-C', str(project), 'show', 'HEAD:' + relative], capture_output=True)
        if committed.returncode or committed.stdout != path.read_bytes():
            raise ValueError(f'evaluation record must be committed before applying knowledge: {relative}')

    require_committed(manifest_file)
    require_committed(decision_file)
    require_committed(record / 'source.json')
    changed = manifest['changed_paths']
    deleted = set(manifest['deleted_paths'])
    indexes = manifest['apply_indexes']
    for name in changed + indexes:
        expected = {'sha256': manifest['source_sha256'][name], 'mode': manifest['source_modes'][name]} if name in manifest['source_sha256'] else None
        if signature(project / name) != expected:
            raise ValueError(f'project file changed since the A/B baseline: {name}')
    for name in changed + indexes:
        if name in deleted:
            continue
        archive = record / ('indexes' if name in indexes else 'candidate') / name
        expected = {'sha256': manifest['b_sha256'][name], 'mode': manifest['b_modes'][name]}
        if signature(archive) != expected:
            raise ValueError(f'evaluated candidate archive changed: {name}')
        require_committed(archive)
    for name in changed:
        target = project / name
        if name in deleted:
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(record / 'candidate' / name, target)
    for name in indexes:
        target = project / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(record / 'indexes' / name, target)
    return {'applied': changed + indexes, 'candidate_id': record.name}


def decide(record: Path, write=True):
    cases = read_json(record / 'cases.json')
    validate_cases(cases)
    mapping = read_json(record / 'mapping.json')
    if set(mapping) != {'first', 'second'} or set(mapping.values()) != {'A', 'B'}:
        raise ValueError('invalid anonymous mapping')
    rounds = read_json(record / 'judge.json')
    if not isinstance(rounds, list):
        raise ValueError('judge record must be a list')
    case_by_id = {case['id']: case for case in cases}
    by_case = {case['id']: [] for case in cases}
    diagnostics = []
    for item in rounds:
        if item.get('case_id') not in by_case or item.get('kind') not in {'natural', 'diagnostic'}:
            raise ValueError('unknown case or round kind')
        if item.get('important_advantage') is not None:
            important = {point['name'] for point in case_by_id[item['case_id']]['checkpoints'] if point.get('important') is True}
            if (item['important_advantage'] not in {'first', 'second'}
                    or item.get('important_checkpoint') not in important):
                raise ValueError('important advantage must name a predefined important checkpoint')
        if not isinstance(item.get('round'), int) or item['round'] < 1:
            raise ValueError('round number must be positive')
        archive = record / 'anonymous' / item['case_id'] / f'{item["kind"]}-{item["round"]}'
        if (not (archive / 'case.json').is_file()
                or any(not (archive / label).is_dir() or not any(path.is_file() for path in (archive / label).rglob('*'))
                       for label in ('first', 'second'))):
            raise ValueError('each judged round needs archived anonymous deliveries')
        environments = []
        for label in ('first', 'second'):
            report = item.get(label)
            if not isinstance(report, dict) or report.get('confidence') not in CONFIDENCE or not report.get('basis'):
                raise ValueError('each anonymous report needs confidence and basis')
            if not report.get('unscorable') and (not isinstance(report.get('score'), (int, float)) or not 0 <= report['score'] <= 100):
                raise ValueError('scorable report needs a 0–100 score')
            if not report.get('unscorable'):
                checks = report.get('checks')
                expected = {point['name']: point['points'] for point in case_by_id[item['case_id']]['checkpoints']}
                if (not isinstance(checks, list) or not all(isinstance(check, dict) for check in checks)
                        or len(checks) != len(expected) or {check.get('name') for check in checks} != set(expected)):
                    raise ValueError('score needs every predefined checkpoint')
                if (any(not isinstance(check.get('awarded'), (int, float)) or not 0 <= check['awarded'] <= expected[check['name']]
                        or not check.get('basis') for check in checks)
                        or abs(sum(check['awarded'] for check in checks) - report['score']) > 1e-6):
                    raise ValueError('checkpoint awards and reasons must support the score')
            trace_name = report.get('trace')
            if not isinstance(trace_name, str):
                raise ValueError('each report needs a visible trace path')
            trace_path = (record / relative_path(trace_name)).resolve()
            if not trace_path.is_relative_to(record.resolve()) or not trace_path.is_file():
                raise ValueError('trace must be a file in this evaluation record')
            trace = read_json(trace_path)
            if not isinstance(trace, dict) or not isinstance(trace.get('messages'), list) or not trace['messages']:
                raise ValueError('trace needs visible messages')
            if not isinstance(trace.get('tool_calls'), list) or not isinstance(trace.get('read_paths'), list):
                raise ValueError('trace needs tool calls and read paths')
            if not all(key in trace for key in ('delivery_sha256', 'elapsed_seconds', 'usage', 'model', 'tools', 'budget')):
                raise ValueError('trace needs delivery hash, environment and resource use')
            if (not isinstance(trace['elapsed_seconds'], (int, float)) or trace['elapsed_seconds'] < 0
                    or not isinstance(trace['usage'], dict)
                    or not isinstance(trace['usage'].get('tokens', 0), int)
                    or trace['usage'].get('tokens', 0) < 0):
                raise ValueError('trace resource use must be nonnegative numbers')
            environments.append((trace['model'], trace['tools'], trace['budget']))
        if item.get('conditions_equal') is True and environments[0] != environments[1]:
            raise ValueError('paired model, tools or budget differ despite conditions_equal')
        if item['kind'] == 'diagnostic':
            diagnostics.append(item)
        else:
            by_case[item['case_id']].append(item)
    source = read_json(record / 'source.json')
    source_supported = source.get('supported') is True and bool(source.get('references'))
    results = []
    problems = []
    benefit = False
    costs = {identity: {'elapsed_seconds': 0.0, 'tool_calls': 0, 'tokens': 0} for identity in ('A', 'B')}
    for case in cases:
        usable = [item for item in by_case[case['id']] if item.get('conditions_equal') is True]
        if not usable:
            problems.append(f'{case["id"]}: no valid natural pair')
            continue
        if len(usable) > 2:
            raise ValueError('more than two valid natural pairs for one case')
        if any(side(item, mapping, 'A').get('unscorable') or side(item, mapping, 'B').get('unscorable') for item in usable):
            problems.append(f'{case["id"]}: core checkpoint unscorable')
            continue
        if any(side(item, mapping, identity)['confidence'] == 'low' for item in usable for identity in ('A', 'B')):
            problems.append(f'{case["id"]}: low confidence in key judgment')
        first_gap = abs(side(usable[0], mapping, 'B')['score'] - side(usable[0], mapping, 'A')['score'])
        if first_gap <= 10 and len(usable) == 1:
            problems.append(f'{case["id"]}: paired rerun required')
        signs = {1 if side(item, mapping, 'B')['score'] > side(item, mapping, 'A')['score'] else
                 -1 if side(item, mapping, 'B')['score'] < side(item, mapping, 'A')['score'] else 0 for item in usable}
        if len(signs - {0}) > 1:
            problems.append(f'{case["id"]}: round direction conflict')
        a_score = sum(side(item, mapping, 'A')['score'] for item in usable) / len(usable)
        b_score = sum(side(item, mapping, 'B')['score'] for item in usable) / len(usable)
        if len(usable) == 2 and abs(b_score - a_score) <= 10:
            problems.append(f'{case["id"]}: result remains close')
        for item in usable:
            b = side(item, mapping, 'B')
            for identity in ('A', 'B'):
                trace = read_json(record / side(item, mapping, identity)['trace'])
                costs[identity]['elapsed_seconds'] += float(trace['elapsed_seconds'])
                costs[identity]['tool_calls'] += len(trace['tool_calls'])
                costs[identity]['tokens'] += int(trace['usage'].get('tokens', 0))
            if b.get('critical_error') or item.get('material_regression') == ('first' if mapping['first'] == 'B' else 'second'):
                problems.append(f'{case["id"]}: critical error or material regression')
            advantage = item.get('important_advantage')
            if case['kind'] == 'direct' and advantage == ('first' if mapping['first'] == 'B' else 'second') and CONFIDENCE[b['confidence']] >= 1:
                benefit = True
        results.append({'case_id': case['id'], 'a_score': a_score, 'b_score': b_score, 'valid_rounds': len(usable)})
    if not source_supported:
        problems.append('source support is missing')
    if not benefit:
        problems.append('no supported material improvement in a direct case')
    if not results:
        problems.append('no scorable cases')
    serious = any('critical error or material regression' in problem or 'source support' in problem for problem in problems)
    decision = 'revise' if serious else 'defer' if problems else 'admit'
    output = {'schema_version': 1, 'candidate_id': record.name, 'decision': decision,
              'reasons': sorted(set(problems)), 'cases': results, 'diagnostic_rounds': len(diagnostics),
              'costs': costs,
              'a_mean': sum(item['a_score'] for item in results) / len(results) if results else None,
              'b_mean': sum(item['b_score'] for item in results) / len(results) if results else None}
    if write:
        write_json(record / 'decision.json', output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    pre = commands.add_parser('prepare')
    for name in ('project-root', 'candidate-root', 'cases', 'record-dir', 'work-root'):
        pre.add_argument('--' + name, required=True, type=Path)
    pre.add_argument('--deletions', type=Path)
    decision = commands.add_parser('decide')
    decision.add_argument('--record-dir', required=True, type=Path)
    review = commands.add_parser('packet')
    review.add_argument('--record-dir', required=True, type=Path)
    review.add_argument('--case-id', required=True)
    review.add_argument('--round', required=True, type=int)
    review.add_argument('--kind', choices=['natural', 'diagnostic'], default='natural')
    review.add_argument('--a-delivery', required=True)
    review.add_argument('--b-delivery', required=True)
    review.add_argument('--packet-root', required=True, type=Path)
    run = commands.add_parser('run')
    run.add_argument('--record-dir', required=True, type=Path)
    run.add_argument('--role', choices=['A', 'B', 'C'], required=True)
    run.add_argument('--packet-root', type=Path)
    run.add_argument('--timeout-seconds', type=int, default=3600)
    run.add_argument('agent_command', nargs=argparse.REMAINDER)
    apply_parser = commands.add_parser('apply')
    apply_parser.add_argument('--project-root', required=True, type=Path)
    apply_parser.add_argument('--record-dir', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            result = prepare(args.project_root, args.candidate_root, args.cases, args.record_dir, args.work_root, args.deletions)
        elif args.command == 'packet':
            result = packet(args.record_dir, args.case_id, args.round, args.kind, args.a_delivery, args.b_delivery, args.packet_root)
        elif args.command == 'run':
            command = args.agent_command[1:] if args.agent_command[:1] == ['--'] else args.agent_command
            result = run_isolated(args.record_dir, args.role, command, args.packet_root, args.timeout_seconds)
        elif args.command == 'apply':
            result = apply_candidate(args.project_root, args.record_dir)
        else:
            result = decide(args.record_dir)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
