#!/usr/bin/env python3
"""Snapshot and commit one knowledge-maintenance delta without staging other work."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

KNOWLEDGE_SCOPE = ('AGENTS.md', 'CONTEXT.md', 'ARCHITECTURE.md', '.research/README.md', '.research/initial-library-sources.json', '.research/knowledge/', '.research/writing-materials/')
EVALUATION_PREFIX = '.research/knowledge-evaluations/'
INDEXES = {'.research/knowledge/README.md', '.research/writing-materials/README.md'}


class Conflict(ValueError):
    pass


def allowed(path, scope='knowledge'):
    if scope == 'evaluation':
        parts = Path(path).parts
        return (path.startswith(EVALUATION_PREFIX) and len(parts) >= 4
                and parts[:2] == ('.research', 'knowledge-evaluations')
                and all(part not in {'.', '..'} for part in parts))
    if scope != 'knowledge':
        raise ValueError('scope must be knowledge or evaluation')
    return path in KNOWLEDGE_SCOPE or any(prefix.endswith('/') and path.startswith(prefix) for prefix in KNOWLEDGE_SCOPE)


def git(root, *args, data=None, index=None, identity=False, check=True):
    environment = {key: value for key, value in os.environ.items() if key not in {
        'GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE',
        'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE'}}
    environment['GIT_LITERAL_PATHSPECS'] = '1'
    if index is not None:
        environment['GIT_INDEX_FILE'] = str(index)
    command = ['git', '-C', str(root)]
    if identity:
        for key, fallback in [('user.name', 'calc-RSI'), ('user.email', 'calc-rsi@local.invalid')]:
            value = subprocess.run(command + ['config', '--get', key], capture_output=True).stdout.strip()
            if not value:
                command += ['-c', key + '=' + fallback]
    result = subprocess.run(command + list(args), input=data, capture_output=True, env=environment)
    if check and result.returncode:
        raise ValueError(result.stderr.decode(errors='replace').strip() or f'git {args[0]} failed')
    return result


def text(root, *args, **kwargs):
    return git(root, *args, **kwargs).stdout.decode().strip()


def root_path(path):
    root = Path(path).resolve()
    actual = Path(text(root, 'rev-parse', '--show-toplevel')).resolve()
    if root != actual:
        raise ValueError('select the project Git root explicitly')
    return root


def git_path(root, name):
    value = Path(text(root, 'rev-parse', '--git-path', name))
    return value if value.is_absolute() else root / value


def head(root):
    result = git(root, 'rev-parse', '--verify', 'HEAD', check=False)
    return result.stdout.decode().strip() if result.returncode == 0 else None


def tree_entries(root, revision):
    if revision is None:
        return {}
    result = {}
    for row in git(root, 'ls-tree', '-r', '-z', revision).stdout.split(b'\0'):
        if row:
            info, path = row.split(b'\t', 1)
            mode, kind, blob = info.decode().split()
            result[os.fsdecode(path)] = {'mode': mode, 'blob': blob}
    return result


def index_entries(root):
    result = {}
    for row in git(root, 'ls-files', '--stage', '-z').stdout.split(b'\0'):
        if row:
            info, path = row.split(b'\t', 1)
            mode, blob, stage = info.decode().split()
            if stage != '0':
                raise ValueError('existing unmerged index: preserve it and resolve before a maintenance commit')
            result[os.fsdecode(path)] = {'mode': mode, 'blob': blob}
    return result


def worktree(root, scope='knowledge'):
    paths = {os.fsdecode(path) for path in git(root, 'ls-files', '--cached', '--others', '--exclude-standard', '-z').stdout.split(b'\0') if path}
    result = {}
    for name in sorted(paths):
        if not allowed(name, scope):
            continue
        path = root / name
        if not path.parent.resolve().is_relative_to(root):
            raise ValueError('material parent escapes the selected project: ' + name)
        if path.is_symlink():
            data, mode = os.fsencode(os.readlink(path)), '120000'
        elif path.is_file():
            data = path.read_bytes()
            mode = '100755' if path.stat().st_mode & 0o111 else '100644'
        else:
            continue
        blob = text(root, 'hash-object', '-w', '--stdin', *([] if mode == '120000' else ['--path=' + name]), data=data)
        result[name] = {'mode': mode, 'blob': blob, 'raw_sha256': hashlib.sha256(data).hexdigest()}
    return result


def save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=path.name + '.', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8') as stream:
            json.dump(state, stream, indent=2, sort_keys=True)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def head_ref(root):
    result = git(root, 'symbolic-ref', '-q', 'HEAD', check=False)
    return result.stdout.decode().strip() if result.returncode == 0 else None


def index_digest(root):
    index = git_path(root, 'index')
    return hashlib.sha256(index.read_bytes()).hexdigest() if index.exists() else None


def unchanged(root, state):
    return (head(root) == state['head'] and head_ref(root) == state['head_ref']
            and index_entries(root) == state['index']
            and text(root, 'ls-files', '-v', '-z') == state['index_flags'])


def begin(project, state_path=None, scope='knowledge'):
    root = root_path(project)
    if scope not in {'knowledge', 'evaluation'}:
        raise ValueError('scope must be knowledge or evaluation')
    # Refuse an unresolved real index before snapshotting mutable documents.
    staged = index_entries(root)
    state = {'schema_version': 1, 'scope': scope, 'root': str(root), 'head': head(root), 'head_ref': head_ref(root), 'index': staged, 'index_flags': text(root, 'ls-files', '-v', '-z'), 'working': worktree(root, scope)}
    destination = Path(state_path).resolve() if state_path else git_path(root, 'calc-rsi/' + uuid.uuid4().hex + '.json')
    if destination.exists():
        raise ValueError('snapshot path already exists; do not overwrite an earlier baseline')
    save(destination, state)
    return {'schema_version': 1, 'snapshot': str(destination), 'scope': scope, 'head': state['head'], 'files': len(state['working'])}


def same(left, right):
    return (left and (left['mode'], left['blob'])) == (right and (right['mode'], right['blob']))


def merge(base: bytes, ours: bytes, theirs: bytes) -> bytes:
    """Use Git's conservative merge; overlapping hunks need a reviewed payload."""
    if ours == base:
        return theirs
    if theirs == base or theirs == ours:
        return ours
    with tempfile.TemporaryDirectory(prefix='calc-rsi-merge-') as directory:
        files = [Path(directory) / name for name in ('ours', 'base', 'theirs')]
        for file, data in zip(files, (ours, base, theirs)):
            file.write_bytes(data)
        result = subprocess.run(['git', 'merge-file', '-p', *map(str, files)], capture_output=True)
    if result.returncode:
        raise Conflict('overlapping changes require an explicit committed version')
    return result.stdout


def blob_bytes(root, entry):
    return git(root, 'cat-file', 'blob', entry['blob']).stdout if entry else b''


def compose(root, base, ours, theirs):
    if same(ours, base):
        return theirs
    if same(theirs, base) or same(ours, theirs):
        return ours
    if theirs is None:
        # A maintenance deletion commits no pre-existing user bytes.
        return None
    content = merge(blob_bytes(root, base), blob_bytes(root, ours), blob_bytes(root, theirs))
    base_mode, ours_mode, theirs_mode = [entry['mode'] if entry else None for entry in (base, ours, theirs)]
    mode = theirs_mode if ours_mode == base_mode else ours_mode if theirs_mode == base_mode else theirs_mode if theirs_mode == ours_mode else None
    if mode is None:
        raise Conflict('overlapping file-mode changes require an explicit committed version')
    return {'mode': mode, 'blob': text(root, 'hash-object', '-w', '--stdin', data=content)}


def set_entry(root, index, name, entry):
    zero = '0' * len(text(root, 'mktree', data=b''))
    row = (entry['mode'] + ' ' + entry['blob'] if entry else '0 ' + zero) + '\t' + name + '\0'
    git(root, 'update-index', '-z', '--index-info', data=os.fsencode(row), index=index)


def explicit_versions(root, arguments, scope='knowledge'):
    versions = {}
    for argument in arguments:
        name, separator, file = argument.partition('=')
        if not separator or not allowed(name, scope) or '..' in Path(name).parts or Path(name).is_absolute():
            raise ValueError('explicit version must be an in-scope project path=temporary-file (or path=- for deletion)')
        versions[name] = None if file == '-' else Path(file).read_bytes()
    return versions


def derived_index(root, entries, name, temporary):
    """Rebuild only committed navigation when an unborn/dirty baseline cannot compose."""
    project = temporary / ('navigation-' + uuid.uuid4().hex)
    for path, entry in entries.items():
        if not path.startswith(('.research/knowledge/', '.research/writing-materials/')) or entry['mode'] not in {'100644', '100755'}:
            continue
        target = project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob_bytes(root, entry))
    tool = Path(__file__).resolve().parents[2] / 'calc-setup/scripts/research_library.py'
    result = subprocess.run([os.sys.executable, str(tool), 'index', '--project-root', str(project)], capture_output=True, text=True)
    if result.returncode:
        raise Conflict('could not rebuild committed index through calc-setup: ' + result.stdout)
    data = (project / name).read_bytes()
    return {'mode': '100644', 'blob': text(root, 'hash-object', '-w', '--stdin', data=data)}


def revision(project, snapshot, message, dry_run=False, commit_versions=(), index_versions=()):
    root = root_path(project)
    state_path = Path(snapshot).resolve()
    state = json.loads(state_path.read_text())
    if state.get('schema_version') != 1 or Path(state['root']) != root or state.get('committed'):
        raise ValueError('invalid, foreign or already consumed snapshot')
    scope = state.get('scope', 'knowledge')
    if scope not in {'knowledge', 'evaluation'}:
        raise ValueError('invalid snapshot scope')
    if state.get('prepared'):
        raise Conflict('interrupted publication: use recover before another revision')
    if not unchanged(root, state):
        raise Conflict('HEAD or staged content changed since snapshot; coordinate before committing')
    working = worktree(root, scope)
    changed = sorted(path for path in state['working'].keys() | working.keys() if not same(state['working'].get(path), working.get(path)))
    overrides, stage_overrides = explicit_versions(root, commit_versions, scope), explicit_versions(root, index_versions, scope)
    if set(overrides) - set(changed) or set(stage_overrides) - set(changed):
        raise ValueError('an explicit version may only address a path changed in this maintenance')
    if not changed:
        return {'schema_version': 1, 'commit': None, 'paths': [], 'reason': 'no maintenance changes'}
    original = tree_entries(root, state['head'])
    candidate = dict(original)
    with tempfile.TemporaryDirectory(prefix='calc-rsi-', dir=git_path(root, '')) as directory:
        temporary = Path(directory)
        commit_index, staged_index = temporary / 'commit-index', temporary / 'staged-index'
        git(root, 'read-tree', state['head'] if state['head'] else '--empty', index=commit_index)
        real_index = git_path(root, 'index')
        if real_index.exists():
            shutil.copy2(real_index, staged_index)
        else:
            git(root, 'read-tree', '--empty', index=staged_index)
        for name in sorted(changed, key=lambda path: path in INDEXES):
            if name in overrides:
                data = overrides[name]
                mode = (working.get(name) or original.get(name) or {'mode': '100644'})['mode']
                entry = None if data is None else {'mode': mode, 'blob': text(root, 'hash-object', '-w', '--stdin', '--path=' + name, data=data)}
            else:
                try:
                    entry = compose(root, state['working'].get(name), original.get(name), working.get(name))
                except Conflict:
                    if name not in INDEXES:
                        raise Conflict(name + ': provide only this maintenance’s committed content with --commit-version')
                    entry = derived_index(root, candidate, name, temporary)
            if entry:
                candidate[name] = entry
            else:
                candidate.pop(name, None)
            set_entry(root, commit_index, name, entry)
        tree = text(root, 'write-tree', index=commit_index)
        before = state['head'] or text(root, 'mktree', data=b'')
        paths = [os.fsdecode(p) for p in git(root, 'diff', '--name-only', '-z', before, tree).stdout.split(b'\0') if p]
        if not paths:
            return {'schema_version': 1, 'commit': None, 'paths': [], 'reason': 'no committed delta'}
        if not set(paths) <= set(changed) or not all(allowed(path, scope) for path in paths):
            raise ValueError('candidate includes changes outside this maintenance')
        overlaps = []
        for name in paths:
            if name in stage_overrides:
                data = stage_overrides[name]
                entry = None if data is None else {'mode': (state['index'].get(name) or candidate.get(name) or {'mode': '100644'})['mode'], 'blob': text(root, 'hash-object', '-w', '--stdin', '--path=' + name, data=data)}
            else:
                try:
                    entry = compose(root, original.get(name), candidate.get(name), state['index'].get(name))
                except Conflict:
                    entry = state['index'].get(name)
                    overlaps.append(name)
            set_entry(root, staged_index, name, entry)
        result = {'schema_version': 1, 'commit': None, 'paths': paths, 'tree': tree, 'staged_overlaps_preserved': overlaps}
        if dry_run:
            return result
        lock = real_index.with_name(real_index.name + '.lock')
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, 'wb') as stream:
                if not unchanged(root, state) or worktree(root, scope) != working:
                    raise Conflict('HEAD, index or worktree changed while preparing the maintenance commit')
                stream.write(staged_index.read_bytes())
                stream.flush()
                os.fsync(stream.fileno())
            args = ['commit-tree', tree]
            if state['head']:
                args += ['-p', state['head']]
            if text(root, 'config', '--bool', 'commit.gpgsign', check=False) == 'true':
                args += ['-S']
            commit = text(root, *args, '-m', message, identity=True)
            recovery_index = state_path.with_suffix('.index')
            shutil.copyfile(staged_index, recovery_index)
            recovery_index.chmod(0o600)
            state['prepared'] = {'commit': commit, 'original_index_digest': index_digest(root),
                                 'index': str(recovery_index), 'index_digest': hashlib.sha256(recovery_index.read_bytes()).hexdigest()}
            save(state_path, state)
            zero = '0' * len(commit)
            git(root, 'update-ref', '-m', 'calc-rsi: ' + message.splitlines()[0], state['head_ref'] or 'HEAD', commit, state['head'] or zero, identity=True)
            if head_ref(root) != state['head_ref'] or head(root) != commit:
                raise Conflict('branch changed during publication; use recover after coordination')
            lock.chmod(real_index.stat().st_mode & 0o777 if real_index.exists() else 0o644)
            os.replace(lock, real_index)
            result['commit'] = commit
            state['committed'] = commit
            state.pop('prepared')
            save(state_path, state)
            recovery_index.unlink(missing_ok=True)
        finally:
            lock.unlink(missing_ok=True)
        return result


def recover(project, snapshot):
    """Complete a recorded local publication; never reset HEAD or working files."""
    root = root_path(project)
    state_path = Path(snapshot).resolve()
    state = json.loads(state_path.read_text())
    if state.get('schema_version') != 1 or Path(state['root']) != root or not state.get('prepared'):
        raise ValueError('no interrupted publication for this project')
    prepared = state['prepared']
    if head_ref(root) != state['head_ref']:
        raise Conflict('selected branch changed; coordinate before recovery')
    if head(root) == state['head']:
        if index_digest(root) != prepared['original_index_digest']:
            raise Conflict('index changed after interruption; preserve and coordinate it')
        state.pop('prepared')
        save(state_path, state)
        Path(prepared['index']).unlink(missing_ok=True)
        return {'schema_version': 1, 'commit': None, 'reason': 'ref was not published; preview and retry'}
    if head(root) != prepared['commit']:
        raise Conflict('HEAD advanced after interruption; preserve and coordinate it')
    target = git_path(root, 'index')
    lock = target.with_name(target.name + '.lock')
    descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            digest = index_digest(root)
            if digest not in {prepared['original_index_digest'], prepared['index_digest']}:
                raise Conflict('index changed after interruption; preserve and coordinate it')
            recovery = Path(prepared['index']).read_bytes()
            if hashlib.sha256(recovery).hexdigest() != prepared['index_digest']:
                raise Conflict('recovery index damaged; preserve files and coordinate repair')
            stream.write(recovery)
            stream.flush()
            os.fsync(stream.fileno())
        lock.chmod(target.stat().st_mode & 0o777 if target.exists() else 0o644)
        os.replace(lock, target)
        state['committed'] = prepared['commit']
        state.pop('prepared')
        save(state_path, state)
        Path(prepared['index']).unlink(missing_ok=True)
        return {'schema_version': 1, 'commit': state['committed'], 'recovered': True}
    finally:
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['begin', 'preview', 'commit', 'recover'])
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--snapshot', type=Path)
    parser.add_argument('--scope', choices=['knowledge', 'evaluation'], default='knowledge', help='scope for begin; later commands use the saved scope')
    parser.add_argument('--message', default='Maintain project knowledge')
    parser.add_argument('--commit-version', action='append', default=[])
    parser.add_argument('--index-version', action='append', default=[])
    args = parser.parse_args()
    try:
        if args.command == 'begin':
            result = begin(args.project_root, args.snapshot, args.scope)
        else:
            if args.snapshot is None:
                raise ValueError('--snapshot is required')
            result = recover(args.project_root, args.snapshot) if args.command == 'recover' else revision(args.project_root, args.snapshot, args.message, args.command == 'preview', args.commit_version, args.index_version)
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except (ValueError, OSError) as error:
        print(json.dumps({'schema_version': 1, 'ok': False, 'error': str(error)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
