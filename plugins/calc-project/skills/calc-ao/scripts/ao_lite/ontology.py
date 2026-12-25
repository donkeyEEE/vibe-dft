"""AO native model exchange and project-specific presentation of the research schema."""
import argparse
from copy import deepcopy
import json
from functools import lru_cache
import os
from pathlib import Path
import tempfile

import yaml

STANDARD = Path(__file__).resolve().parents[2] / 'ontology' / 'research.yaml'
LOCAL = Path('.research/ao/ontology.local.yaml')
TABLES = dict(rq='research_question', spec='specification', task='task',
              run='calculation_run', report='report')
RELATIONS = [('rq','spec','has_spec'), ('spec','task','has_task'), ('task','run','has_run'),
             ('task','task','depends_on'), ('report','rq','references'), ('report','spec','references')]


def read(path):
    try:
        obj = yaml.safe_load(path.read_text(encoding='utf-8'))
    except yaml.YAMLError as exc:
        raise ValueError(f'{path}: {exc}') from exc
    if not isinstance(obj, dict) or not isinstance(obj.get('semantic_layer'), dict):
        raise ValueError(f'{path}: missing semantic_layer')
    return obj


def index(items):
    result = {}
    for item in items:
        key = item['id']
        if not isinstance(key, str) or not key or key in result:
            raise ValueError(f'invalid or duplicate ontology id {key}')
        result[key] = item
    return result


def combine(base, patch):
    # Lists inside one term (e.g. its column attributes) are replaced together.
    semantic = patch['semantic_layer'].copy()
    changes = index(semantic.pop('terms', []))
    target = base['semantic_layer']
    terms = index(target['terms'])
    for key, value in changes.items():
        terms[key] = {**terms.get(key, {}), **value}
    target.update(semantic, terms=list(terms.values()))
    for key in ('data_layer', 'zones'):
        if key in patch:
            base[key] = patch[key]
    return base


def validate(doc):
    layer = doc['data_layer']
    tables = index(t for db in layer['databases'] for s in db['schemas'] for t in s['tables'])
    cols = index(c for table in tables.values() for c in table['columns'])
    for fk in layer.get('foreign_keys', []):
        for name in ('source_column_id', 'target_column_id'):
            if fk[name] not in cols:
                raise ValueError(f'unknown foreign key column {fk[name]}')
    semantic = doc['semantic_layer']
    terms = index(semantic['terms'])
    attrs = index(a for term in terms.values() for a in term.get('columns_attributes', []))
    for key, term in terms.items():
        if not isinstance(term.get('name'), str) or not term['name'] or any(t not in tables for t in term.get('represents', [])):
            raise ValueError(f'invalid term {key}')
        if not isinstance(term.get('description',''), str):
            raise ValueError(f'invalid description for {key}')
        for a in term.get('columns_attributes', []):
            if not isinstance(a.get('name'), str):
                raise ValueError(f'invalid column attribute for {key}')
            if a.get('column_id') and a['column_id'] not in cols:
                raise ValueError(f'unknown column for {a["id"]}')
    for key, name in TABLES.items():
        if key not in terms or name not in [tables[t]['name'] for t in terms[key]['represents']]:
            raise ValueError(f'missing core mapping {key} → {name}')
    for fk in semantic.get('semantic_fks', []):
        if fk['column_attribute_id'] not in attrs or fk['column_id'] not in cols:
            raise ValueError('invalid semantic foreign key')
    for group in semantic.get('sql_attributes', {}).values():
        for a in group:
            if not isinstance(a.get('name'), str) or a.get('term_id') not in terms:
                raise ValueError(f'unknown SQL attribute term {a.get("term_id")}')
    return doc


@lru_cache(maxsize=1)
def _standard():
    return read(STANDARD)


def model(root, patch=None):
    try:
        path = root / LOCAL
        if patch is None and path.exists():
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError('ontology path outside project')
            patch = read(path)
        base = deepcopy(_standard())
        return validate(combine(base, patch) if patch else base)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f'invalid AO model mapping: {exc}') from exc


def load(root):
    terms = []
    semantic = model(root)['semantic_layer']
    for term in semantic['terms']:
        name, _, label = term['name'].partition('（')
        attrs = [a['name'] for a in term.get('columns_attributes', [])]
        attrs.extend(a['name'] for group in semantic.get('sql_attributes', {}).values()
                     for a in group if a.get('term_id') == term['id'])
        terms.append(dict(id=term['id'], name=name, label=label.rstrip('）') or name,
                          description=term.get('description',''), attributes=attrs))
    return dict(terms=terms, relations=[dict(source=a,target=b,relation=r) for a,b,r in RELATIONS])


def exchange(root, action, path, replace=False):
    root = root.resolve(strict=True)
    if action == 'export':
        document = model(root)
        with path.open('x', encoding='utf-8') as out:
            yaml.safe_dump(document, out, allow_unicode=True, sort_keys=False)
        return path
    patch = read(path)
    model(root, deepcopy(patch))
    dest = root / LOCAL
    if not dest.parent.resolve().is_relative_to(root) or dest.is_symlink():
        raise ValueError('invalid project ontology location')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, mode='w', encoding='utf-8', delete=False) as out:
        yaml.safe_dump(patch, out, allow_unicode=True, sort_keys=False)
    temp = Path(out.name)
    try:
        if replace:
            os.replace(temp, dest)
        else:
            os.link(temp, dest)
    finally:
        temp.unlink(missing_ok=True)
    return dest


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('action', choices=['export','import'])
    parser.add_argument('file', type=Path)
    parser.add_argument('--replace', action='store_true')
    args = parser.parse_args(argv)
    result = exchange(args.project, args.action, args.file, args.replace)
    print(json.dumps({'file':str(result)}, ensure_ascii=False))
