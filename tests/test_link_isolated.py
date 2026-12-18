"""tests/test_link_isolated.py — lote para las empresas SUELTAS (ontology/link_isolated.py, 2026-12-14).

Lo que se blinda: solo toca empresas SIN vínculos vigentes; cada sugerencia entra como 'proposed' con confianza 0
(no pesa en el riesgo) y deja su decisión en el libro; respeta el tope por lado y el puntaje mínimo; no repite un par
que ya existió (ni uno rechazado); una empresa sin sugerencias se salta unos días; el latido lo llama y la ruta de
progreso es de solo lectura.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ontology import link_isolated as li  # noqa: E402

DATABASE_URL = os.getenv('DATABASE_URL', '')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sug(sup=(), cus=()):
    def mk(rows):
        return [{'id': i, 'rel': 'supply', 'score': sc, 'peers_with_link': 2, 'via': [{'id': 'amd', 'label': 'AMD'}]}
                for i, sc in rows]
    return lambda profile: {'suppliers': mk(sup), 'customers': mk(cus)}


def test_heartbeat_calls_the_batch_and_env_switch(monkeypatch):
    src = open(os.path.join(ROOT, 'ontology', 'curation_loop.py'), encoding='utf-8').read()
    assert 'link_isolated.tick()' in src
    monkeypatch.setenv('ONTOLOGY_LINK_ISOLATED', 'off')
    assert li.enabled() is False and li.tick() is None
    monkeypatch.setenv('ONTOLOGY_LINK_ISOLATED_BATCH', '999')
    assert li.batch_size() == 200
    monkeypatch.setenv('ONTOLOGY_LINK_ISOLATED_BATCH', 'x')
    assert li.batch_size() == 25


def test_docs_name_the_env_vars():
    doc = open(os.path.join(ROOT, 'CLAUDE.md'), encoding='utf-8').read()
    assert 'ONTOLOGY_LINK_ISOLATED' in doc and 'ONTOLOGY_LINK_ISOLATED_BATCH' in doc


@pytest.fixture()
def db(monkeypatch):
    if not DATABASE_URL:
        pytest.skip('requiere DATABASE_URL')
    from ontology.db import _get_engine, init_schema, session_scope
    from ontology.models import Base
    from ontology.service import apply_event
    monkeypatch.setattr(li, '_TRIED', {})
    engine = _get_engine()
    Base.metadata.drop_all(engine)
    assert init_schema(retries=1)
    with session_scope() as s:
        for oid, label in (('nvidia', 'NVIDIA'), ('tsmc', 'TSMC'), ('amd', 'AMD'), ('asml', 'ASML'),
                           ('suelta', 'Suelta SA'), ('otra', 'Otra Suelta'), ('vieja', 'Retirada SA')):
            apply_event(s, 'ObjectCreated', {'label': label, 'type': 'Company',
                                             'properties': {'retired': True} if oid == 'vieja' else {}},
                        valid_from='2000-01-01', source='test', actor='pytest', object_id=oid)
        apply_event(s, 'LinkCreated', {'rel_type': 'supply', 'properties': {}}, valid_from='2000-01-01',
                    source='test', actor='pytest', object_id='tsmc', target_id='nvidia')
        apply_event(s, 'LinkCreated', {'rel_type': 'supply', 'properties': {}}, valid_from='2000-01-01',
                    source='test', actor='pytest', object_id='asml', target_id='amd')
        # una noticia que habla de 'suelta': NO la conecta con otra empresa (así estaban las 624 en producción)
        apply_event(s, 'ObjectCreated', {'label': 'Nota de prensa', 'type': 'News'}, valid_from='2000-01-01',
                    source='test', actor='pytest', object_id='news_1')
        apply_event(s, 'LinkCreated', {'rel_type': 'about', 'properties': {}}, valid_from='2000-01-01',
                    source='test', actor='pytest', object_id='news_1', target_id='suelta')
    yield engine
    Base.metadata.drop_all(engine)


def test_only_isolated_live_companies(db):
    from ontology.db import session_scope
    with session_scope() as s:
        assert li.isolated_ids(s) == ['otra', 'suelta']          # sin 'vieja' (retirada) ni las conectadas


def test_batch_proposes_with_zero_confidence_and_leaves_decisions(db):
    from sqlalchemy import select

    from ontology.db import session_scope
    from ontology.models import LinkRecord
    sug = _sug(sup=[('tsmc', 0.9), ('asml', 0.6), ('amd', 0.5)], cus=[('nvidia', 0.7), ('amd', 0.1)])
    with session_scope() as s:
        rep = li.run(s, limit=1, suggest=sug)
    assert rep['checked'] == 1 and rep['proposed'] == 3      # 2 proveedores (tope) + 1 cliente (amd < 0,15)
    with session_scope() as s:
        rows = s.scalars(select(LinkRecord).where(LinkRecord.properties['lote'].astext == 'sueltas')).all()
        assert len(rows) == 3
        assert {(r.source_id, r.target_id) for r in rows} == {('tsmc', 'otra'), ('asml', 'otra'), ('otra', 'nvidia')}
        for r in rows:
            assert r.properties['status'] == 'proposed' and r.properties['confidence'] == 0.0
            assert r.properties['proposed_source'] == 'tensor_v2'
            assert r.properties['proposed_reason'] == 'structural_guess'
        from sqlalchemy import text
        n = s.execute(text("SELECT count(*) FROM decisions WHERE kind = 'ontology.action' "
                           "AND principal_id LIKE 'system:lote_sueltas%'")).scalar()
        assert n == 3                                            # una decisión por propuesta
        assert li.isolated_ids(s) == ['suelta']                  # 'otra' ya tiene propuestas
        st = li.status(s)
    assert st['isolated_now'] == 1 and st['links']['proposed'] == 3
    from ontology.link_review import queue                       # salen en la cola de 🩺 → 📥 Importar
    with session_scope() as s:
        q = queue(s, limit=10)
    assert q['by_reason'].get('structural_guess') == 3
    assert all('parecido' in i['reason_text'] for i in q['items'])


def test_no_repeat_of_existing_or_rejected_pairs_and_skip_when_no_match(db):
    from ontology.db import session_scope
    from ontology.service import apply_event
    with session_scope() as s:                                   # un par que existió y se cerró (rechazado)
        apply_event(s, 'LinkCreated', {'rel_type': 'supply', 'properties': {}}, valid_from='2001-01-01',
                    source='test', actor='pytest', object_id='tsmc', target_id='suelta')
        apply_event(s, 'LinkRemoved', {'rel_type': 'supply', 'properties': {'reason': 'rejected'}},
                    valid_from='2002-01-01', source='test', actor='pytest', object_id='tsmc', target_id='suelta')
    with session_scope() as s:
        assert 'suelta' in li.isolated_ids(s)
        rep = li.run(s, suggest=_sug(sup=[('tsmc', 0.9)]), now=1000.0)
    assert rep['proposed'] == 1 and rep['no_match'] == 1        # 'otra' sí; 'suelta' ya tuvo ese par (rechazado)
    assert rep['items'][0]['company'] == 'otra'
    with session_scope() as s:                                   # sin sugerencias → se salta RETRY_DAYS días
        assert li.run(s, suggest=_sug(sup=[('asml', 0.9)]), now=2000.0)['checked'] == 0
        rep = li.run(s, suggest=_sug(sup=[('asml', 0.9)]), now=1000.0 + li.RETRY_DAYS * 86400 + 1)
    assert rep['checked'] == 1 and rep['proposed'] == 1         # 'suelta' vuelve a probarse (y 'otra' ya no está suelta)


def test_dry_run_writes_nothing(db):
    from ontology.db import session_scope
    with session_scope() as s:
        rep = li.run(s, suggest=_sug(cus=[('nvidia', 0.8)]), dry_run=True)
    assert rep['proposed'] == 2
    with session_scope() as s:
        assert li.isolated_ids(s) == ['otra', 'suelta']
    assert li._TRIED == {}


def test_progress_route_is_read_only(db):
    import server
    c = server.app.test_client()
    r = c.get('/api/ontology/isolated')
    assert r.status_code == 200
    j = r.get_json()
    assert j['isolated_now'] == 2 and j['links'] == {'proposed': 0, 'confirmed': 0, 'rejected': 0}
