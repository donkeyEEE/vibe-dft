"""Materialize reviewed Markdown method extracts from the development plan.

The selectors and retained-interface rationale are versioned audit data. Sources
are pinned by the D01 SHA-256 snapshot; this tool never edits source protocols.
It is not required by installed setup or research-project readers.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote

from materialize_project_knowledge_seed import (
    DEST, EVIDENCE, LOCAL_REV, ROOT, checked_source, metadata, read_rows, write,
)

SOURCE_URL = 'https://github.com/donkeyEEE/vibe-dft/blob/' + LOCAL_REV + '/'


def headings(text):
    lines = text.splitlines(keepends=True)
    result, fence = [], None
    for index, line in enumerate(lines):
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            char = marker[1][0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
            continue
        if fence:
            continue
        match = re.match(r'^(#{1,6})\s+(.+?)\s*\n?$', line)
        if match:
            result.append((index, len(match[1]), line.rstrip()))
    return lines, result


def section(text, heading):
    lines, found = headings(text)
    hits = [(index, level) for index, level, label in found if label == heading]
    if len(hits) != 1:
        raise ValueError(f'expected one section {heading!r}; got {len(hits)}')
    start, level = hits[0]
    end = next((index for index, other, _ in found if index > start and other <= level), len(lines))
    return ''.join(lines[start:end]), (start + 1, end)


def extract(text, entry):
    spans = []
    if entry.get('lines'):
        lines = text.splitlines(keepends=True)
        chunks = []
        for start, end in entry['lines']:
            if not 1 <= start <= end <= len(lines):
                raise ValueError(f'invalid pinned line range: {entry["source"]}')
            chunks.append(''.join(lines[start - 1:end]))
            spans.append({'lines': [start, end]})
        text = '\n'.join(chunks)
    elif entry.get('include'):
        chunks = []
        for heading in entry['include']:
            chunk, span = section(text, heading)
            chunks.append(chunk)
            spans.append({'heading': heading, 'lines': span})
        text = '\n'.join(chunks)
    else:
        spans.append({'lines': [1, len(text.splitlines())]})
        if text.startswith('---\n'):
            text = text.split('---', 2)[2]
    for heading in entry.get('drop', []):
        chunk, _span = section(text, heading)
        text = text.replace(chunk, '', 1)
    for before, after in entry.get('replace', []):
        if before not in text:
            raise ValueError(f'missing reviewed replacement in {entry["source"]}: {before!r}')
        text = text.replace(before, after)
    return text.strip(), spans


def rebase_links(text, source, targets):
    def destination(raw):
        path, marker, anchor = raw.partition('#')
        if not path or '://' in path or path.startswith(('mailto:', '#')):
            return raw
        target = (source.parent / path).resolve()
        if not target.exists():
            return raw
        suffix = marker + anchor
        if target in targets:
            return targets[target] + suffix
        # An unselected protocol is a source citation, not an installed dependency.
        if target.is_relative_to(ROOT):
            return SOURCE_URL + quote(target.relative_to(ROOT).as_posix()) + suffix
        raise ValueError(f'source link escapes repository: {source}: {raw}')
    return re.sub(r'\]\(([^)\s]+)\)', lambda match: '](' + destination(match[1]) + ')', text)


def main():
    plan = json.loads((EVIDENCE / 'extraction-plan.json').read_text())
    source_rows = {row['source']: row for row in read_rows('transfer-plan.tsv')}
    targets = {}
    for row in source_rows.values():
        target = row['project_target']
        if target:
            targets[(ROOT / row['source']).resolve()] = Path(target).name
    for entry in plan:
        targets[(ROOT / entry['source']).resolve()] = Path(entry['target']).name
    manifest_path = DEST / 'provenance.json'
    manifest = json.loads(manifest_path.read_text())
    for entry in plan:
        row = source_rows[entry['source']]
        source, data = checked_source(row, 'source_sha256')
        body, spans = extract(data.decode(), entry)
        body = rebase_links(body, source, targets)
        meta = metadata(entry['category'], entry['summary'], entry['tags'])
        source_link = SOURCE_URL + quote(entry['source'])
        if entry.get('context_note'):
            body = entry['context_note'] + '\n\n' + body
        result = '---\n' + meta + '\n---\n\n' + body + '\n\n## 资料来源\n\n'
        result += '[' + entry['source'] + '](' + source_link + ')\n'
        relative = entry['target'].removeprefix('.research/')
        write(DEST / relative, result.encode())
        manifest['sources'][relative] = {
            'source': entry['source'], 'source_sha256': row['source_sha256'],
            'source_revision': LOCAL_REV, 'selected_sections': spans,
            'retained_plugin_responsibility': entry['retained'],
            'changes': 'reviewed method extraction; project metadata; source links rebased; exact selection/edits in development extraction-plan.json',
        }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(f'{len(plan)} reviewed method extracts; {len(manifest["sources"])} total distributed materials')


if __name__ == '__main__':
    main()
