"""Build the reviewed Calc native-asset migration plan; never mutates sources.

Run from any working directory. The output is a development artifact, not a
runtime manifest. D02 materializes these exact destinations; D05 rewires users.
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OWNER = ROOT / 'plugins/calc-project/skills/calc-execute'
OUT = ROOT / 'docs/implementation/project-knowledge/asset-map.tsv'


def assets():
    for source in sorted((OWNER / 'assets/templates').rglob('*')):
        if source.is_file():
            relative = source.relative_to(OWNER / 'assets/templates')
            # Keep the existing common launcher name; all backend names are
            # prefixed to distinguish cluster-env and PBS files in a flat dir.
            yield source, '-'.join(relative.parts), '模板和脚本', 'calc-execute;calc-review', 'shell;PBS;configured backend;fingerprint_run.py stays plugin-owned'
    for backend in ['vasp', 'wannier90', 'vampire']:
        for source in sorted((OWNER / 'scripts' / backend).glob('*')):
            if not source.is_file():
                continue
            if source.name == 'compare_incar_parameters.sh':
                # A mechanical validator enforcing prepared-input identity.
                continue
            dependencies = ('Python;numpy' if source.name == 'vest2.py' else 'Python;numpy;matplotlib') if source.suffix == '.py' else 'bash;find;cp;dirname'
            yield source, backend + '-' + source.name, '模板和脚本', 'calc-execute;backend PBS templates', dependencies


def main():
    rows = []
    targets = set()
    for source, name, category, consumers, dependencies in assets():
        target = '.research/knowledge/' + name
        if target in targets:
            raise ValueError(f'flat destination collision: {target}')
        targets.add(target)
        rows.append([
            source.relative_to(ROOT).as_posix(), target, 'move-adapt',
            category, consumers, dependencies,
            hashlib.sha256(source.read_bytes()).hexdigest(),
            oct(source.stat().st_mode & 0o777),
        ])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='') as handle:
        writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
        writer.writerow(['source', 'target', 'handling', 'category', 'consumers', 'dependencies', 'source_sha256', 'source_mode'])
        writer.writerows(rows)
    print(f'{len(rows)} native assets, {len(targets)} unique flat destinations')


if __name__ == '__main__':
    main()
