"""Verify that this implementation left the complete PPT skills in their original location."""
import csv
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PREFIXES = ('plugins/skill-incubator/skills/ppt-master/', 'plugins/skill-incubator/skills/paper2ppt/')


def main():
    with (ROOT / 'docs/implementation/project-knowledge/paths.tsv').open() as stream:
        baseline = {row['path']: row for row in csv.DictReader(stream, delimiter='\t') if row['path'].startswith(PREFIXES)}
    result = subprocess.run(['rg', '--files', '--hidden', *[prefix.rstrip('/') for prefix in PREFIXES]],
                            cwd=ROOT, check=True, capture_output=True, text=True)
    current = set(result.stdout.splitlines())
    if current != set(baseline):
        raise ValueError(f'PPT source file set changed: {sorted(current ^ baseline.keys())[:10]}')
    for name, row in baseline.items():
        path = ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256'] or oct(path.stat().st_mode & 0o777) != row['mode']:
            raise ValueError('PPT source bytes or mode changed: ' + name)
    print(f'Skill-owned PPT retained unchanged: {len(current)} files in ppt-master and paper2ppt')


if __name__ == '__main__':
    main()
