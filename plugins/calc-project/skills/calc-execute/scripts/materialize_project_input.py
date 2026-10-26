#!/usr/bin/env python3
"""Render or copy a selected project knowledge asset into one declared Run input."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile
import stat

TOKEN = re.compile(r'__[A-Z][A-Z_]+__')


def materialize(project, source_name, destination, values=None, member=None):
    project = Path(project).resolve()
    library = (project / '.research/knowledge').resolve()
    if not library.is_relative_to(project):
        raise ValueError('project knowledge directory escapes the selected project')
    if Path(source_name).name != source_name or source_name in {'', '.', '..'}:
        raise ValueError('select an exact flat knowledge filename')
    source = library / source_name
    if source.is_symlink() or not source.is_file():
        raise ValueError('selected project asset must be an existing regular file; no bundled fallback')
    original = source.read_bytes()
    mode = source.stat().st_mode & 0o777
    archive_digest = None
    render_name = source_name
    if member is not None:
        if source.suffix != '.zip' or Path(member).is_absolute() or '..' in Path(member).parts:
            raise ValueError('select an exact non-escaping member of a project ZIP')
        archive_digest = hashlib.sha256(original).hexdigest()
        with zipfile.ZipFile(source) as archive:
            entries = [info for info in archive.infolist() if info.filename == member]
            if len(entries) != 1 or entries[0].is_dir():
                raise ValueError('ZIP member is missing, duplicated or not a file')
            info = entries[0]
            native_mode = info.external_attr >> 16
            if stat.S_IFMT(native_mode) not in {0, stat.S_IFREG}:
                raise ValueError('ZIP member must be a regular file')
            original = archive.read(info)
            mode = native_mode & 0o777 or 0o644
            render_name = member
    payload = original
    values = values or {}
    if not isinstance(values, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in values.items()):
        raise ValueError('values must be a JSON object of exact placeholder strings and text replacements')
    if render_name.endswith('.template'):
        body = original.decode('utf-8')
        tokens = TOKEN.findall(body)
        if set(tokens) != set(values) or any(tokens.count(key) != 1 for key in tokens):
            raise ValueError('supply each declared placeholder exactly once, without extra keys')
        payload = TOKEN.sub(lambda match: values[match.group()], body).encode()
        if TOKEN.search(payload.decode()):
            raise ValueError('unresolved placeholder in rendered input')
    elif values:
        raise ValueError('values apply only to template sources')
    destination = Path(destination).absolute()
    if destination.is_symlink() or destination.parent.resolve() / destination.name == source:
        raise ValueError('destination must be a declared ordinary Run input, separate from project source')
    if not destination.parent.is_dir():
        raise ValueError('create the selected Run input directory before materializing')
    status = 'created'
    if destination.exists():
        if not destination.is_file() or destination.read_bytes() != payload:
            raise ValueError('existing Run input differs; preserve it and use the authorized correction/new-Run flow')
        status = 'present'
    else:
        descriptor, temporary = tempfile.mkstemp(prefix='.' + destination.name + '.', dir=destination.parent)
        try:
            with os.fdopen(descriptor, 'wb') as stream:
                stream.write(payload)
            Path(temporary).chmod(mode)
            os.link(temporary, destination)
        finally:
            Path(temporary).unlink(missing_ok=True)
    return {'schema_version': 1, 'source': '.research/knowledge/' + source_name + ('#' + member if member else ''), 'archive_sha256': archive_digest,
            'source_sha256': hashlib.sha256(original).hexdigest(),
            'input_sha256': hashlib.sha256(payload).hexdigest(),
            'destination': str(destination), 'status': status}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--source', required=True, help='exact flat project knowledge filename')
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--member', help='exact native ZIP member; optional for a multi-file project collection')
    parser.add_argument('--values', type=Path, help='JSON placeholder replacements; optional for native copies')
    args = parser.parse_args()
    try:
        values = json.loads(args.values.read_text()) if args.values else None
        print(json.dumps(materialize(args.project_root, args.source, args.destination, values, args.member)))
        return 0
    except (ValueError, OSError, UnicodeError, zipfile.BadZipFile) as error:
        print(json.dumps({'schema_version': 1, 'ok': False, 'error': str(error)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
