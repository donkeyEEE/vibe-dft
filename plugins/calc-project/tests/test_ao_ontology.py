import sqlite3
from pathlib import Path

import pytest
import yaml


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "skills/calc-ao/scripts"))
    from ao_lite import ontology
    return ontology


def test_native_exchange_and_sqlite_columns(model, tmp_path):
    from ao_lite import records
    (tmp_path / ".research").mkdir()
    records.initialize(tmp_path)
    path = model.exchange(tmp_path, "export", tmp_path / "research.yaml")
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    tables = document['data_layer']['databases'][0]['schemas'][0]['tables']
    assert len(tables) == 8
    with sqlite3.connect(tmp_path / ".research/ao/research.db") as db:
        for t in tables:
            actual = {r[1] for r in db.execute(f"PRAGMA table_info({t['name']})")}
            assert {c['name'] for c in t['columns']} <= actual
        sql = 'SELECT count(*) FROM calculation_run WHERE current = 1'
        assert db.execute(sql).fetchone()[0] == 0
    semantic = document['semantic_layer']
    semantic['terms'][0]['description'] = '本项目的科学问题'
    semantic['sql_attributes']['manual'] = [dict(id='selected', name='当前结果数', term_id='run', sql=sql)]
    semantic['terms'].append(dict(id='other', name='Other', represents=['task','report']))
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    dest = model.exchange(tmp_path, "import", path)
    before = dest.read_bytes()
    records.rebuild(tmp_path)
    assert dest.read_bytes() == before
    assert model.model(tmp_path) == document
    view = model.load(tmp_path)
    assert len(view['terms']) == 6 and len(view['relations']) == 6
    assert view['terms'][0]['description'] == '本项目的科学问题'
    assert '当前结果数' in view['terms'][3]['attributes']
    with pytest.raises(FileExistsError):
        model.exchange(tmp_path, "import", path)


def test_minimal_override_and_invalid_mapping(model, tmp_path):
    src = tmp_path / "patch.yaml"
    src.write_text('semantic_layer:\n  terms: [{id: rq, name: Question}]', encoding='utf-8')
    dest = model.exchange(tmp_path, 'import', src)
    assert model.load(tmp_path)['terms'][0]['name'] == 'Question'
    previous = dest.read_bytes()
    src.write_text('semantic_layer:\n  terms: [{id: rq, represents: [unknown]}]', encoding='utf-8')
    with pytest.raises(ValueError):
        model.exchange(tmp_path,'import',src,replace=True)
    assert dest.read_bytes() == previous
