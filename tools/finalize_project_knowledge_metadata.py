"""Declare seed data dependencies in metadata, without changing native bodies."""
from __future__ import annotations

import json
from pathlib import Path
import re

import yaml

from materialize_project_knowledge_seed import DEST

NATIVE_DEPENDENCIES = {
    'vasp-scf-run.pbs.template': ['common-run.sh.template', 'vasp-cluster-env.sh.template'],
    'vasp-band-run.pbs.template': ['common-run.sh.template', 'vasp-cluster-env.sh.template', 'wannier90-vest2.py'],
    'vasp-wannier-prerun-run.pbs.template': ['common-run.sh.template', 'vasp-wannier-prerun-cluster-env.sh.template'],
    'wannier90-run.pbs.template': ['common-run.sh.template', 'wannier90-cluster-env.sh.template', 'wannier90-wannier-run.env.template', 'wannier90-plot_wannier_fit_up.py', 'wannier90-plot_wannier_fit_dn.py'],
    'tb2j-run.pbs.template': ['common-run.sh.template', 'tb2j-cluster-env.sh.template'],
    'vampire-run.pbs.template': ['common-run.sh.template', 'vampire-cluster-env.sh.template', 'vampire-plot.py'],
}


def main():
    path = DEST / 'provenance.json'
    manifest = json.loads(path.read_text())
    for name, record in manifest['sources'].items():
        target = DEST / name
        dependencies = set()
        if target.suffix == '.md':
            text = target.read_text()
            _prefix, header, body = text.split('---', 2)
            meta = yaml.safe_load(header)
            for raw in re.findall(r'\]\(([^)\s]+)\)', body):
                reference = raw.split('#', 1)[0]
                if not reference or '://' in reference or reference.startswith('mailto:'):
                    continue
                resolved = (target.parent / reference).resolve()
                if not resolved.is_relative_to(DEST.resolve()) or not resolved.is_file():
                    raise ValueError(f'invalid seed link: {name}: {reference}')
                dependencies.add(reference)
            if meta.get('asset'):
                dependencies.add(meta['asset'])
            new_line = 'dependencies: ' + json.dumps(sorted(dependencies), ensure_ascii=False)
            header = re.sub(r'^dependencies:.*\n?', '', header, flags=re.M)
            header = header.rstrip() + '\n' + new_line + '\n'
            target.write_text('---' + header + '---' + body)
        elif target.suffix in {'.template', '.py', '.sh', '.tex'}:
            dependencies.update(NATIVE_DEPENDENCIES.get(target.name, []))
            text = target.read_text()
            prefix = '%' if target.suffix == '.tex' else '#'
            text = re.sub(r'^[#%] dependencies:.*\n', '', text, flags=re.M)
            marker = prefix + ' Source:'
            offset = text.index(marker)
            target.write_text(text[:offset] + prefix + ' dependencies: ' + json.dumps(sorted(dependencies), ensure_ascii=False) + '\n' + text[offset:])
        else:
            continue
        previous = record.get('dependencies')
        if isinstance(previous, str):
            record.setdefault('runtime_dependencies', previous.split(';'))
        record['dependencies'] = sorted(dependencies)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print('Metadata dependency closure declared; native execution/data bodies unchanged')


if __name__ == '__main__':
    main()
