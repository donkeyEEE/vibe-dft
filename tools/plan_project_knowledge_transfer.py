"""Expand reviewed content-family decisions into an exact source/target ledger.

This is development tooling. It does not copy, delete, or activate resources.
Knowledge/method candidates with mixed protocol content are marked split; their
source file stays in the plugin until the owning migration implements the split.
The all-skill rationale and retained dependencies live in skill-dispositions.md.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/implementation/project-knowledge'
PROTECTED = {'yuanzhuo-skill', 'cangjie-skill'}
ALIASES = {
    ('domain-research', 'references/research-reasoning.md'): 'research-reasoning.md',
    ('domain-research', 'references/research-writing.md'): 'research-writing.md',
    ('domain-research', 'references/research-context.md'): 'research-concepts.md',
    ('get-notes', 'references/研究笔记模板.md'): 'literature-note-template.md',
    ('get-zotero', 'references/pdf-evidence-strategy.md'): 'pdf-evidence-strategy.md',
    ('pr-intro', 'references/writing/pr-introduction-logic.md'): 'pr-introduction-logic.md',
    ('citation-validator', 'static/core/support-grading.md'): 'citation-support-method.md',
    ('calc-execute', 'references/backends/vasp/common.md'): 'vasp-preparation.md',
}



def decide(owner: str, relative: str):
    """Return disposition, project category and rationale for reviewed families."""
    if owner in {'ppt-master', 'paper2ppt'}:
        return 'retain', '', 'user override: PPT methods, templates and visual materials stay with their consuming skills'
    if owner in PROTECTED:
        return 'unchanged', '', 'user exclusion, including all historical and active dependencies'
    if relative.startswith(('tests/', 'evals/', 'agents/', 'licenses/')):
        return 'retain', '', 'development evidence, invocation metadata or licensing'
    if owner == 'calc-to-spec' and relative.startswith('references/backends/'):
        return 'split', 'knowledge', 'scientific methods and diagnostics; retain Spec commitments and routing'
    if owner == 'domain-research' and relative.startswith('references/'):
        return 'split', 'writing-materials' if 'research-writing' in relative else 'knowledge', 'research methods/concepts; retain authority and context ownership'
    if owner == 'calc-execute' and relative.startswith('references/backends/'):
        if relative not in {'references/backends/vasp/common.md', 'references/backends/namd/namdwithsoc.md'}:
            return 'retain', '', 'Run input, copy/prepare, review and output contracts; scientific methods consolidated in calc-to-spec project guides'
        return 'split', 'knowledge', 'backend operations; retain immutable identity, prepare/review/acceptance interfaces'
    if owner == 'get-notes' and relative.startswith('references/'):
        return 'split', 'writing-materials', 'adaptable note template; retain evidence and deliverable fields'
    if owner == 'get-zotero' and relative in {'references/pdf-evidence-strategy.md', 'references/troubleshooting.md'}:
        return 'split', 'knowledge', 'reading/troubleshooting methods; retain artifact and endpoint contracts'
    if owner == 'liteparse' and relative in {'references/choosing_a_parser.md', 'references/ocr_and_formats.md'}:
        return 'split', 'knowledge', 'parser/OCR practice; retain self-contained wrapper and API contracts'
    if owner == 'literature-review':
        if relative.startswith('references/') or relative == 'assets/review_template.md':
            return 'move-adapt', 'knowledge' if 'database_strategies' in relative else 'writing-materials', 'search/writing reference or adaptable review template'
    if owner == 'citation-validator' and relative in {'static/core/support-grading.md', 'references/judgment-guidelines.md'}:
        return 'split', 'writing-materials', 'support judgment methods; retain grade enum and report schema'
    if owner == 'pr-intro' and relative in {'references/writing/pr-introduction-logic.md', 'references/writing/source-boundaries.md'}:
        return 'split', 'writing-materials', 'argument/source methods; retain confirmation, no-fabrication and output protocol'
    if owner == 'big-paper-helper' and relative.startswith('references/atoms/'):
        return 'move-adapt', 'writing-materials', 'thesis argument cards; preserve source/caveat metadata'
    if owner == 'prl-figure':
        if relative == 'references/template-catalog.md':
            return 'retain', '', 'production CSV schema and plot_templates CLI/output contract; method guidance lives in project figure references'
        if relative.startswith('assets/'):
            return 'move-adapt', 'writing-materials', 'adaptable examples/previews; preserve data/source and dependency closure'
        if relative.startswith('references/') and relative != 'references/api.md':
            return 'split', 'writing-materials', 'figure/design methods; retain script flags, backend/output and data-integrity contracts'
        if relative in {'static/core/prl-evidence-logic.md', 'static/fragments/backend/python.md', 'static/fragments/backend/r.md'}:
            return 'split', 'writing-materials', 'evidence/style methods; retain backend routing and tool invocation'
    if owner == 'prl-polishing':
        if relative.startswith(('references/', 'static/fragments/')) or relative in {'static/core/prl-argument-logic.md', 'static/core/failure-modes.md', 'static/core/stance.md'}:
            return 'split', 'writing-materials', 'writing methods/materials; retain interaction, output and workspace contracts'
    if owner == 'nature-response':
        if relative in {'references/action-mapping.md', 'references/intake-and-routing.md', 'references/latex-templates.md', 'references/qa-checklist.md', 'static/core/stance.md'}:
            return 'retain', '', 'action/readiness enums, intake, template filling and delivery gates; reusable methods extracted from companion references'
        if relative.startswith('templates/'):
            return 'move-adapt', 'writing-materials', 'native LaTeX correspondence templates'
        if relative.startswith('references/') or relative == 'static/core/stance.md':
            return 'split', 'writing-materials', 'response methods/cases; retain intake, source, QA and output requirements'
    if owner == 'scholar-evaluation' and relative == 'references/evaluation_framework.md':
        return 'split', 'writing-materials', 'evaluation rubric and contextual guidance; retain scorer input dimensions'
    if owner == 'paper2ppt' and relative.startswith(('references/paper-writing/', 'static/fragments/paper_type/')):
        return 'move-adapt', 'writing-materials', 'paper argument arcs and presentation methods'
    return 'retain', '', 'workflow, schema, invocation, tool implementation/dependency, navigation or licensing; see owner rationale'



def native_collection(source):
    parts = Path(source).parts
    if len(parts) >= 8 and parts[3:6] == ('prl-figure', 'assets', 'figures4papers'):
        return '/'.join(parts[:7]), f'.research/writing-materials/prl-figure-example-{parts[6]}.zip', 'figure-example'
    return None


def is_writing_card(source):
    return '/references/paper-writing/' in source or '/references/atoms/' in source


def card_body(source):
    text = (ROOT / source).read_text()
    return text.split('---', 2)[2].strip()


def main():
    with (EVIDENCE / 'paths.tsv').open() as handle:
        paths = list(csv.DictReader(handle, delimiter='\t'))
    with (EVIDENCE / 'asset-map.tsv').open() as handle:
        native = {row['source']: row for row in csv.DictReader(handle, delimiter='\t')}
    targets = {}
    rows = []
    for row in paths:
        source = row['path']
        parts = Path(source).parts
        if len(parts) < 5 or parts[2] != 'skills':
            rows.append([source, 'retain', '', '', row['skill_or_plugin_owner'], 'shared protocol, publishing/development or plugin metadata', row['sha256']])
            continue
        owner = parts[3]
        relative = '/'.join(parts[4:])
        action, area, reason = decide(owner, relative)
        if area == 'writing-materials' and owner != 'domain-research':
            action, area, reason = 'retain', '', 'user override: writing materials remain with their owning skill'
        target = ''
        if source in native:
            action, area, target = 'move-adapt', 'knowledge', native[source]['target']
            reason = native[source]['dependencies']
        elif area:
            target = f'.research/{area}/' + (Path(source).name if is_writing_card(source) else ALIASES.get((owner, relative), owner + '-' + '-'.join(parts[4:])))
        collection = native_collection(source) if area else None
        if collection:
            _collection_root, target, _kind = collection
            action = 'bundle-native'
            reason += '; preserve native multi-file relative paths in a flat, editable collection with metadata guide'
        if target:
            if target in targets:
                previous = targets[target]
                if not ((collection and native_collection(previous) == collection) or (is_writing_card(source) and is_writing_card(previous) and card_body(source) == card_body(previous))):
                    raise ValueError(f'destination collision or different card bodies: {previous} / {source}')
            if len(Path(target).name.encode()) > 255:
                raise ValueError(f'filename exceeds portable limit: {target}')
            targets[target] = source
        rows.append([source, action, target, area, owner, reason, row['sha256']])
    with (EVIDENCE / 'transfer-plan.tsv').open('w', newline='') as handle:
        writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
        writer.writerow(['source', 'action', 'project_target', 'area', 'consumer_owner', 'rationale_or_dependencies', 'source_sha256'])
        writer.writerows(rows)
    print(f'{len(rows)} source dispositions; {len(targets)} unique planned targets')


if __name__ == '__main__':
    main()
