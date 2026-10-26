from __future__ import annotations

import ast
import hashlib
import json
import re
import stat
import subprocess
import sys

import yaml


def seed(plugin_root):
    root = plugin_root / 'skills/calc-setup/assets/initial-library'
    return root, json.loads((root / 'provenance.json').read_text())['sources']


def test_native_assets_preserve_execution_body_and_mode(plugin_root):
    root, records = seed(plugin_root)
    native = {name: record for name, record in records.items() if name.endswith(('.py', '.template', '.sh', '.tex'))}
    assert native
    for name, record in native.items():
        path = root / name
        text = path.read_text()
        original = ''.join(line for line in text.splitlines(keepends=True)
                           if not re.match(r'^[#%] (category:|summary:|tags:|dependencies:|Source:)', line))
        assert hashlib.sha256(original.encode()).hexdigest() == record.get('normalized_source_sha256', record['source_sha256']), name
        if path.suffix == '.py':
            ast.parse(text)
        elif path.suffix == '.tex':
            assert r'\begin{document}' in text and r'\end{document}' in text
        else:
            result = subprocess.run(['bash', '-n', str(path)], capture_output=True, text=True)
            assert result.returncode == 0, (name, result.stderr)
        if path.suffix in {'.py', '.sh'}:
            assert path.stat().st_mode & stat.S_IXUSR, name




def test_distributed_references_have_metadata_and_attribution_without_clone(plugin_root):
    root, records = seed(plugin_root)
    for name, record in records.items():
        path = root / name
        if path.suffix != '.md':
            continue
        text = path.read_text()
        metadata = yaml.safe_load(text.split('---', 2)[1])
        assert metadata['category'] and metadata['summary'] and metadata['tags'], name
        assert 'reference/AI-Computational-Chemist' not in text
        assert '/home/donk/' not in text
        if record.get('license') == 'CC-BY-NC-4.0' and 'AI-Computational-Chemist' in record.get('source', ''):
            assert 'The AICC authors (JCLiu Group, Nankai University)' in text
            assert 'https://creativecommons.org/licenses/by-nc/4.0/' in text
            assert record['source'] in text
            assert '历史 Run 和来源文件保持只读' in text
    assert 'NonCommercial' in (root / 'LICENSE-AICC.txt').read_text()


def test_distributed_markdown_links_resolve_without_source_checkout(plugin_root):
    root, records = seed(plugin_root)
    for name in records:
        path = root / name
        if path.suffix != '.md':
            continue
        for raw in re.findall(r'\]\(([^)\s]+)\)', path.read_text()):
            target = raw.split('#', 1)[0]
            if not target or '://' in target or target.startswith('mailto:'):
                continue
            assert (path.parent / target).is_file(), (name, target)






def test_ppt_materials_remain_owned_by_original_skills(plugin_root):
    root, records = seed(plugin_root)
    prefixes = ('plugins/skill-incubator/skills/ppt-master/', 'plugins/skill-incubator/skills/paper2ppt/')
    for name, record in records.items():
        origins = record.get('origins') or [{'source': record.get('source', '')}]
        assert not any(origin['source'].startswith(prefixes) for origin in origins), name
    assert not list(root.rglob('ppt-master-*'))
    assert not list(root.rglob('paper2ppt-*'))
