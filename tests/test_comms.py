"""tests/test_comms.py — 📣 Comunicados: listas con consentimiento, envío a una lista (copia oculta) y agente programado.

Se blinda: sin consentimiento no se guardan contactos ni se envía; el libro guarda nombres y cantidades, nunca
correos ni contenido; los destinatarios van en Bcc; un informe con cifra sin verificar NO se envía; tope diario; todo
lo que guarda o envía exige PIN; el chat solo deja pendiente.
"""
import base64
import email
import os
import sys
from datetime import datetime, timezone

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from core import comms as M  # noqa: E402
from core import connectors as C  # noqa: E402

DATABASE_URL = os.getenv('DATABASE_URL', '')
KEY = 'c' * 32
OWNER = C.user_id(KEY)


def test_members_parse_dedupe_and_cap():
    txt = 'Ana Pérez, ana@x.com\nbeto@y.org\nANA@x.com\nsin correo\nCarla <carla@z.net>'
    assert M.clean_members(txt) == [{'name': 'Ana Pérez', 'email': 'ana@x.com'}, {'name': '', 'email': 'beto@y.org'},
                                    {'name': 'Carla', 'email': 'carla@z.net'}]
    many = '\n'.join(f'p{i}@m.com' for i in range(300))
    assert len(M.clean_members(many)) == M.MAX_MEMBERS


def test_next_run_weekly_and_daily():
    now = datetime(2026, 12, 4, 10, 30, tzinfo=timezone.utc)          # viernes
    assert M.next_run(0, 13, now) == datetime(2026, 12, 7, 13, 0, tzinfo=timezone.utc)      # lunes
    assert M.next_run(None, 13, now) == datetime(2026, 12, 4, 13, 0, tzinfo=timezone.utc)   # hoy más tarde
    assert M.next_run(None, 9, now) == datetime(2026, 12, 5, 9, 0, tzinfo=timezone.utc)     # mañana


def test_daily_cap(monkeypatch):
    monkeypatch.setenv('COMMS_DAILY_MAX', '5')
    monkeypatch.setattr(M, '_SENT', {})
    M._take_quota('kh_x', 3)
    with pytest.raises(M.CommsError):
        M._take_quota('kh_x', 3)


def test_wiring():
    html = open(os.path.join(ROOT, 'app.html'), encoding='utf-8').read()
    assert 'engine/comms.js' in html
    assert "'/engine/comms.js'" in open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    assert "id: 'comms'" in open(os.path.join(ROOT, 'engine/cockpit.js'), encoding='utf-8').read()
    js = open(os.path.join(ROOT, 'engine/comms.js'), encoding='utf-8').read()
    assert '_tradeFetch' in js and 'consent' in js


# ── con base de datos ─────────────────────────────────────────────────────────
class GmailHTTP:
    def __init__(self):
        self.calls = []

    def request(self, method, url, params=None, json=None, timeout=None, headers=None):
        class R:
            def __init__(s, st, d):
                s.status_code, s._d = st, d

            def json(s):
                return s._d
        path = url.split('/api/v3.1')[-1]
        self.calls.append((method, path, params, json))
        if path == '/connected_accounts':
            return R(200, {'items': [{'id': 'ca_g', 'toolkit': {'slug': 'gmail'}, 'status': 'ACTIVE'}]})
        if path == '/tools/execute/proxy':
            if json['endpoint'].endswith('/profile'):
                return R(200, {'status': 200, 'data': {'emailAddress': 'yo@gmail.com'}})
            return R(200, {'status': 200, 'data': {'id': 'm1'}})
        return R(404, {'error': {'message': 'no'}})


@pytest.fixture()
def db(monkeypatch):
    if not DATABASE_URL:
        pytest.skip('requiere DATABASE_URL')
    from ontology.db import _get_engine, init_schema
    from ontology.models import Base
    engine = _get_engine()
    Base.metadata.drop_all(engine)
    assert init_schema(retries=1)
    monkeypatch.setenv('COMPOSIO_API_KEY', 'k')
    monkeypatch.setenv('TRADE_PIN', '4321')
    monkeypatch.setattr(M, '_SENT', {})
    monkeypatch.setattr(C, '_PENDING', {})
    monkeypatch.setattr(C, '_LAST', {})
    yield engine
    Base.metadata.drop_all(engine)


def _mk_list(s, members='Ana, ana@x.com\nbeto@y.org', consent=True, name='Inversionistas'):
    return M.save_list(s, OWNER, name, members, consent)


def test_consent_required_and_ledger_has_no_emails(db):
    from core import decisions
    from ontology.db import session_scope
    with session_scope() as s:
        with pytest.raises(M.CommsError):
            _mk_list(s, consent=False)
    with session_scope() as s:
        v = _mk_list(s)
        assert v['count'] == 2 and v['consent']
        rows = [str(d) for d in decisions.list_decisions(s, redact=False, limit=50) if d['kind'] == 'policy.change']
    assert any('comms.list' in r for r in rows) and not any('ana@x.com' in r for r in rows)


def test_program_runs_sends_bcc_and_blocks_unverified(db):
    from ontology.db import session_scope
    with session_scope() as s:
        lst = _mk_list(s)
        p = M.save_program(s, OWNER, {'name': 'Resumen semanal', 'question': 'Resumen semanal de chips', 'list_id': lst['id'],
                                      'weekday': 0, 'hour_utc': 13})
    assert p['status'] == 'active' and p['next_run_at']
    good = lambda q, lang, owner: ({'answer': '**Chips suben.** Resumen.'}, None)          # noqa: E731
    h = GmailHTTP()
    with session_scope() as s:
        prog = s.get(M.CommProgram, p['id'])
        res = M.run_program(s, prog, http=h, ask=good)
    assert res['ok'] and res['recipients'] == 2
    raw = [c for c in h.calls if c[1] == '/tools/execute/proxy' and c[3]['method'] == 'POST'][0][3]['body']['raw']
    msg = email.message_from_bytes(base64.urlsafe_b64decode(raw))
    assert msg['To'] == 'yo@gmail.com' and msg['Bcc'] == 'ana@x.com, beto@y.org' and msg['Subject'] == 'Resumen semanal'
    body = [x for x in msg.walk() if x.get_content_type() == 'text/plain'][0].get_payload(decode=True).decode()
    assert 'BAJA' in body
    assert any(x.get_content_type() == 'application/pdf' for x in msg.walk())
    bad = lambda q, lang, owner: ({'answer': 'Sube 12 % (⚠ cifra no verificada)'}, None)  # noqa: E731
    h2 = GmailHTTP()
    with session_scope() as s:
        res2 = M.run_program(s, s.get(M.CommProgram, p['id']), http=h2, ask=bad)
    assert not res2['ok'] and res2['code'] == 'unverified' and not h2.calls


def test_run_due_only_runs_what_is_due(db, monkeypatch):
    from ontology.db import session_scope
    with session_scope() as s:
        lst = _mk_list(s)
        p = M.save_program(s, OWNER, {'name': 'Diario', 'question': 'Resumen diario de chips', 'list_id': lst['id'],
                                      'weekday': None, 'hour_utc': 13})
    ran = []
    monkeypatch.setattr(M, 'run_program', lambda s, prog, http=None, ask=None: ran.append(prog.id) or {'ok': True})
    assert M.run_due(now=datetime(2000, 1, 1, tzinfo=timezone.utc)) == []
    M.run_due(now=datetime(2100, 1, 1, tzinfo=timezone.utc))
    assert ran == [p['id']]


def _client():
    from flask import Flask

    from core.comms_api import comms_bp
    from core.connectors_api import connectors_bp
    app = Flask('comms')
    app.register_blueprint(comms_bp)
    app.register_blueprint(connectors_bp)
    return app.test_client()


def test_api_needs_pin_and_chat_send_waits_for_confirmation(db, monkeypatch):
    c = _client()
    hdr = {'X-Khipu-Owner': KEY}
    r = c.post('/api/comms/lists', json={'name': 'Socios', 'members': 'a@b.co', 'consent': True}, headers=hdr)
    assert r.status_code in (401, 403)
    r = c.post('/api/comms/lists', json={'name': 'Socios', 'members': 'a@b.co', 'consent': True},
               headers=dict(hdr, **{'X-Trade-Pin': '4321'}))
    assert r.status_code == 200, r.get_json()
    assert c.get('/api/comms', headers=hdr).get_json()['lists'][0]['name'] == 'Socios'
    # el chat: «mándalo a Socios» → pendiente, nada enviado
    from core import khipu_chat as kc
    C.remember_report(OWNER, None, '¿Cómo van los chips?', 'es', 'Los chips suben.')
    out = kc.x_send_to_list('socios', apps_user=OWNER)
    assert out['status'] == 'waiting_for_user_confirmation' and out['recipients'] == 1
    sent = []
    monkeypatch.setattr(C, 'send_report', lambda uid, p, http=None: sent.append(p['arguments']['bcc']) or {'ok': True, 'to': 'yo@gmail.com'})
    r = c.post('/api/connectors/confirm', json={'id': out['pending_id']}, headers=dict(hdr, **{'X-Trade-Pin': '4321'}))
    assert r.status_code == 200 and r.get_json()['recipients'] == 1, r.get_json()
    assert sent == [['a@b.co']]
