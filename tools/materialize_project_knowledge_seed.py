"""Materialize reviewed, self-contained seed families during development.

Not an installed setup command. Runtime setup only reads the resulting assets.
Refuse source drift and conflicting generated files. Run after reviewing changes
to the inventory plans; do not use it to overwrite project-local knowledge.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/implementation/project-knowledge'
DEST = ROOT / 'plugins/calc-project/skills/calc-setup/assets/initial-library'
AICC = ROOT / 'reference/AI-Computational-Chemist'
AICC_REV = 'e27b555ecfee3a7b66472c19c93b01ad0a1ccae1'
AICC_URL = 'https://github.com/JCLiuGroup/AI-Computational-Chemist/blob/' + AICC_REV + '/'
LOCAL_REV = '8c2982c6584951df0834e689484064e675ca9758'


def read_rows(name):
    with (EVIDENCE / name).open() as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def checked_source(row, key):
    source = ROOT / row['source']
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != row[key]:
        raise ValueError(f'source drift: {source}')
    return source, data


def write(path, data, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f'refusing changed seed file: {path}')
    path.write_bytes(data)
    path.chmod(mode)


def metadata(category, summary, tags):
    return '\n'.join(f'{key}: {json.dumps(value, ensure_ascii=False)}' for key, value in {
        'category': category, 'summary': summary, 'tags': tags,
    }.items())


def annotated_native(data, meta, source):
    text = data.decode()
    lines = text.splitlines(keepends=True)
    # Keep a shebang and Python encoding cookie at their original legal positions.
    cursor = 1 if lines and lines[0].startswith('#!') else 0
    if cursor < len(lines) and re.search(r'coding[:=]\s*[-\w.]+', lines[cursor]):
        cursor += 1
    block = ''.join('# ' + line + '\n' for line in meta.splitlines())
    block += '# Source: ' + source + '\n'
    return (''.join(lines[:cursor]) + block + ''.join(lines[cursor:])).encode()


def adapt_aicc_links(text, source, targets):
    def resolve(raw):
        path = raw.split('#', 1)[0]
        anchor = '#' + raw.split('#', 1)[1] if '#' in raw else ''
        if not path or '://' in path or path.startswith(('mailto:', '#')):
            return raw
        candidate = (source.parent / path).resolve()
        if not candidate.exists():
            candidate = (AICC / path).resolve()
        if not candidate.is_relative_to(AICC) or not candidate.exists():
            return raw
        if candidate in targets:
            return targets[candidate] + anchor
        return AICC_URL + quote(candidate.relative_to(AICC).as_posix()) + anchor
    text = re.sub(r'\]\(([^)\s]+)\)', lambda match: '](' + resolve(match[1]) + ')', text)
    # Upstream installation paths are documentation, never installed runtime inputs.
    text = re.sub(r'`((?:tools|procedures|knowledge)/[^`\s]+)`', lambda match: '[' + match[1] + '](' + resolve(match[1]) + ')' if resolve(match[1]) != match[1] else match[0], text)
    return text


def main():
    manifest_path = DEST / 'provenance.json'
    provenance = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        'schema_version': 1,
        'package': 'calc-project',
        'package_version': json.loads((ROOT / 'plugins/calc-project/.codex-plugin/plugin.json').read_text())['version'],
        'sources': {},
    }
    for row in read_rows('asset-map.tsv'):
        source, data = checked_source(row, 'source_sha256')
        relative = row['target'].removeprefix('.research/')
        backend = source.relative_to(ROOT).parts[-2]
        tags = ['计算模板' if '/assets/' in row['source'] else '计算脚本', backend]
        meta = metadata('模板和脚本', '项目可适配的 ' + relative.split('/')[-1], tags)
        normalized = data.replace(b'#!/share/pyenv/bin/python3', b'#!/usr/bin/env python3')
        result = annotated_native(normalized, meta, row['source'])
        write(DEST / relative, result, int(row['source_mode'], 8))
        provenance['sources'][relative] = {
            'source': row['source'], 'source_sha256': row['source_sha256'],
            'source_revision': LOCAL_REV, 'dependencies': row['dependencies'],
            'normalized_source_sha256': hashlib.sha256(normalized).hexdigest(),
            'changes': 'flat distribution name; native metadata/source comments; obsolete machine-specific interpreter comment normalized to env; execution logic preserved',
        }
    aicc_rows = read_rows('aicc-plan.tsv')
    targets = {(ROOT / row['source']).resolve(): Path(row['project_target']).name for row in aicc_rows}
    for row in aicc_rows:
        source, data = checked_source(row, 'source_sha256')
        text = data.decode()
        title = next(line.removeprefix('# ') for line in text.splitlines() if line.startswith('# '))
        summary = next((line.removeprefix('> Covers: ').removeprefix('> Load this when: ') for line in text.splitlines() if line.startswith(('> Covers:', '> Load this when:'))), title)
        is_tool = '/tools/' in row['source']
        tags = ['VASP', '操作', '排障'] if is_tool else ['科学方法', source.stem]
        meta = metadata('工具知识' if is_tool else '科学知识', summary[:240], tags)
        text = adapt_aicc_links(text, source, targets)
        url = AICC_URL + quote(source.relative_to(AICC).as_posix())
        intro = (
            '> 适配说明：本文保留 AICC 的方法与经验作为可选择的参考；参数和操作示例不替代当前 Spec、证据或项目配置。'
            '重启、清理与输入调整在新的尝试副本中实施，历史 Run 和来源文件保持只读；资源与远程操作遵循执行入口的授权。\n\n'
        )
        attribution = (
            '\n\n## 来源与适配\n\n'
            f'改编自 [AICC / {source.relative_to(AICC).as_posix()}]({url})，'
            'The AICC authors (JCLiu Group, Nankai University)，2026。'
            '许可：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。'
            '本版本增加项目元数据及执行权威说明，将安装路径改为项目资料或固定版本来源链接。'
            '原始引文及来源支持范围保留；本次迁入不表示已在本项目复现。\n'
        )
        relative = row['project_target'].removeprefix('.research/')
        write(DEST / relative, ('---\n' + meta + '\n---\n\n' + intro + text + attribution).encode())
        provenance['sources'][relative] = {
            'source': url, 'source_sha256': row['source_sha256'],
            'source_revision': AICC_REV, 'license': 'CC-BY-NC-4.0',
            'changes': 'project metadata, authority note, installation-link adaptation, attribution',
        }
    # Card duplicates are compared by scientific body, not filename alone.
    cards = {}
    for row in read_rows('transfer-plan.tsv'):
        if row['project_target'] and ('/references/paper-writing/' in row['source'] or '/references/atoms/' in row['source']):
            cards.setdefault(row['project_target'].removeprefix('.research/'), []).append(row)
    for relative, rows in sorted(cards.items()):
        bodies, tags, source_records = [], set(), []
        for row in rows:
            source, data = checked_source(row, 'source_sha256')
            _empty, frontmatter, body = data.decode().split('---', 2)
            original = yaml.safe_load(frontmatter)
            tags.update(original.get('tags', []))
            bodies.append(body.strip())
            source_records.append({'source': row['source'], 'source_sha256': row['source_sha256'], 'source_revision': LOCAL_REV})
        if len(set(bodies)) != 1:
            raise ValueError(f'differing card bodies require content review: {relative}')
        body = bodies[0].replace('See `/home/donk/plugins/knowledge-distillation/prl/evidence/batch-01/` in the development repository.', 'Development evidence: batch-01 extraction records (not distributed here); original literature keys and page references are retained above.')
        summary = next(line.strip() for line in body.splitlines() if line.strip() and not line.startswith('#'))
        meta = metadata('写作方法和素材', summary[:240], sorted(tags))
        attribution = '\n\n## 资料来源\n\n' + '\n'.join('- ' + record['source'] for record in source_records) + '\n'
        write(DEST / relative, ('---\n' + meta + '\n---\n\n' + body + attribution).encode())
        provenance['sources'][relative] = {
            'origins': source_records,
            'changes': 'identical card bodies consolidated; tags unioned; original evidence/caveats preserved; private development-directory pointer replaced by source-record description',
        }
    # Reviewed local methods, reusable slide arcs and native correspondence templates.
    for row in read_rows('transfer-plan.tsv'):
        source_name = row['source']
        if not row['project_target']:
            continue
        owner_method = '/domain-research/references/' in source_name
        slide_arc = '/paper2ppt/static/fragments/paper_type/' in source_name
        review_template = '/literature-review/assets/review_template.md' in source_name
        latex_template = '/nature-response/templates/' in source_name
        if not any([owner_method, slide_arc, review_template, latex_template]):
            continue
        source, data = checked_source(row, 'source_sha256')
        relative = row['project_target'].removeprefix('.research/')
        tags = ['研究推理', '物理因果链', '计算剪枝'] if owner_method else ['论文汇报', source.stem] if slide_arc else ['文献综述', '模板'] if review_template else ['审稿回复', 'LaTeX', source.stem]
        category = '科学知识' if row['area'] == 'knowledge' else '写作方法和素材'
        text = data.decode()
        if latex_template:
            meta = metadata(category, '可适配的 LaTeX ' + source.stem + ' 模板', tags)
            result = ''.join('% ' + line + '\n' for line in meta.splitlines()) + '% Source: ' + source_name + '\n' + text
        else:
            if source.name == 'research-reasoning.md':
                text = text.replace('具体科学追加由所在工作流按设计和授权规则处理。', '')
                text = text.replace('(research-writing.md#处理低频假设)', '(../writing-materials/research-writing.md#处理低频假设)')
            if source.name == 'research-writing.md':
                text = text.replace('若限制已成为权威记录中的验收或停止规则，\n由拥有该科学判断的 Calc skill 决定是否修改。', '')
            if source.name == 'research-context.md':
                text = text.replace('本文件记录本技能采用的通用定义。', '本文件记录科研讨论使用的通用概念。')
            title = next(line.removeprefix('# ') for line in text.splitlines() if line.startswith('# '))
            meta = metadata(category, title, tags)
            result = '---\n' + meta + '\n---\n\n' + text + '\n\n## 资料来源\n\n' + source_name + '\n'
        write(DEST / relative, result.encode(), source.stat().st_mode & 0o777)
        provenance['sources'][relative] = {
            'source': source_name, 'source_sha256': row['source_sha256'],
            'source_revision': LOCAL_REV,
            'dependencies': 'LaTeX packages declared in document' if latex_template else [],
            'changes': 'project metadata and source; research workflow/authority clauses stay plugin-owned; research-writing link rebased',
        }
    write(DEST / 'LICENSE-AICC.txt', (AICC / 'LICENSE').read_bytes())
    manifest_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(f'{len(provenance["sources"])} materials recorded in {DEST.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
