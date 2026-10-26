"""Audit final seed coverage against the reviewed source/target plans."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/implementation/project-knowledge'
SEED = ROOT / 'plugins/calc-project/skills/calc-setup/assets/initial-library'


def rows(name):
    with (EVIDENCE / name).open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def main():
    records = json.loads((SEED / 'provenance.json').read_text())['sources']
    actual = {p.relative_to(SEED).as_posix() for area in ['knowledge', 'writing-materials'] for p in (SEED / area).iterdir() if p.is_file() and p.name != 'README.md'}
    if actual != set(records):
        raise ValueError(f'unrecorded/missing seed files: {actual ^ set(records)}')
    planned = [r for r in rows('transfer-plan.tsv') if r['project_target']]
    for row in planned:
        target = row['project_target'].removeprefix('.research/')
        record = records[target]
        origins = record.get('origins') or [record]
        if not any(origin.get('source') == row['source'] and origin['source_sha256'] == row['source_sha256'] for origin in origins):
            raise ValueError(f'source mapping not preserved: {row["source"]}')
    for row in rows('aicc-plan.tsv'):
        record = records[row['project_target'].removeprefix('.research/')]
        if record['source_sha256'] != row['source_sha256'] or record['license'] != 'CC-BY-NC-4.0':
            raise ValueError(f'AICC origin mismatch: {row["source"]}')
    for name, record in records.items():
        path = SEED / name
        if record.get('role') == 'asset' and path.suffix != '.zip':
            if hashlib.sha256(path.read_bytes()).hexdigest() != record['source_sha256']:
                raise ValueError(f'changed native preview: {name}')
        for dependency in record.get('dependencies', []):
            # Legacy native command dependency descriptions are prose strings,
            # while material/asset selection dependencies are explicit lists.
            if not isinstance(record['dependencies'], list):
                break
            target = (path.parent / dependency).resolve()
            if not target.is_relative_to(SEED.resolve()) or not target.is_file():
                raise ValueError(f'missing/escaping material dependency: {name}: {dependency}')
    logical = sum(record.get('role') != 'asset' for record in records.values())
    print(f'Complete seed map: {len(planned)} local origins, {len(rows("aicc-plan.tsv"))} AICC origins, {len(records)} distributed files, {logical} logical materials')


if __name__ == '__main__':
    main()
