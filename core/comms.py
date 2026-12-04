"""core/comms.py — 📣 COMUNICADOS: Khipus como medio de comunicación con tus inversionistas (2026-12-04, pedido de Fabrizio:
«a cada persona que pone dinero mandarle un email cada que yo diga, o programarle a un agente para mandarles»).

  · LISTAS: «Inversionistas», «Socios»… nombre + correo de cada persona. Para guardar una lista con gente, la persona
    confirma que esos contactos ACEPTARON recibir sus correos (consentimiento). Por dueño (huella del navegador, la
    misma de 🧩 Conectores).
  · ENVÍO A UNA LISTA: el informe (el MISMO PDF de core/report_pdf) sale por TU Gmail con los destinatarios en copia
    oculta (nadie ve el correo de los demás) y un pie con «responde BAJA para no recibir más». Desde el chat
    (`send_to_list`) o la ventana 📣: siempre pendiente → clic + PIN (connectors_api.confirm).
  · AGENTE PROGRAMADO: «cada lunes 8:00 manda a Inversionistas: Resumen semanal de chips». Se aprueba UNA vez con PIN
    (aprobación permanente, se pausa o borra cuando quieras). En cada vuelta: pregunta a Khipu → arma el PDF → si hay
    una cifra sin verificar o un error, NO envía y lo deja anotado → si todo está bien, envía y deja la decisión.
    Lo corre un hilo propio (el reloj core/scheduler.py nunca llama a la IA).
  · Libro: cada guardado y cada envío deja policy.change con NOMBRES de lista y CANTIDAD de destinatarios — nunca los
    correos ni el contenido. Tope diario de destinatarios por dueño (COMMS_DAILY_MAX, 200).
Nunca órdenes de dinero; siempre «Información, no recomendación personalizada».
"""
import logging
import os
import re
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB

from ontology.models import Base

log = logging.getLogger('khipu')
MAX_MEMBERS = 200
LIST_TOOL = 'KHIPUS_SEND_LIST'
UNSUB_ES = 'Recibes esto porque aceptaste los informes de {who}. Para no recibir más, responde a este correo con la palabra BAJA.'
UNSUB_EN = 'You get this because you agreed to receive {who}\'s reports. To stop, reply to this email with the word STOP.'
_EMAIL_RX = re.compile(r'[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}')
_SENT = {}            # (owner, día) → destinatarios enviados hoy
_LOCK = threading.Lock()


def _uuid():
    return uuid.uuid4().hex[:20]


def _now():
    return datetime.now(timezone.utc)


class CommList(Base):
    __tablename__ = 'comm_lists'
    id = Column(String(40), primary_key=True, default=_uuid)
    owner = Column(String(64), nullable=False, index=True)          # connectors.user_id (kh_…)
    name = Column(String(80), nullable=False)
    members = Column(JSONB, nullable=False, default=list)           # [{name, email}]
    consent = Column(Boolean, nullable=False, default=False)        # la persona confirmó el consentimiento
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())


class CommProgram(Base):
    __tablename__ = 'comm_programs'
    id = Column(String(40), primary_key=True, default=_uuid)
    owner = Column(String(64), nullable=False, index=True)
    name = Column(String(80), nullable=False)
    list_id = Column(String(40), nullable=False, index=True)
    question = Column(Text, nullable=False)                         # lo que se le pregunta a Khipu en cada envío
    lang = Column(String(2), nullable=False, default='es')
    weekday = Column(Integer, nullable=True)                        # 0 = lunes … 6 = domingo; None = todos los días
    hour_utc = Column(Integer, nullable=False, default=13)
    status = Column(String(12), nullable=False, default='active')   # active | paused
    next_run_at = Column(DateTime(timezone=True), nullable=True, index=True)
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    last_result = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class CommsError(Exception):
    def __init__(self, msg, code='bad_request', status=400):
        super().__init__(msg)
        self.code, self.status = code, status


# ── listas ────────────────────────────────────────────────────────────────────
def clean_members(raw):
    """Texto («Ana Pérez, ana@x.com» por línea) o lista de {name,email} → [{name,email}] sin repetidos (máx. 200)."""
    rows = []
    if isinstance(raw, str):
        for line in raw.splitlines():
            m = _EMAIL_RX.search(line)
            if m:
                name = line.replace(m.group(0), '').strip(' ,;:<>\t-')
                rows.append({'name': name, 'email': m.group(0)})
    elif isinstance(raw, list):
        for r in raw:
            if isinstance(r, dict):
                rows.append({'name': str(r.get('name') or ''), 'email': str(r.get('email') or '')})
            elif isinstance(r, str):
                rows += clean_members(r)
    out, seen = [], set()
    for r in rows:
        e = r['email'].strip().lower()
        if not _EMAIL_RX.fullmatch(e) or e in seen:
            continue
        seen.add(e)
        out.append({'name': re.sub(r'\s+', ' ', r['name']).strip()[:80], 'email': e})
        if len(out) >= MAX_MEMBERS:
            break
    return out


def list_view(lst):
    return {'id': lst.id, 'name': lst.name, 'members': lst.members or [], 'count': len(lst.members or []),
            'consent': bool(lst.consent), 'updated_at': lst.updated_at.isoformat() if lst.updated_at else None}


def program_view(p):
    return {'id': p.id, 'name': p.name, 'list_id': p.list_id, 'question': p.question, 'lang': p.lang,
            'weekday': p.weekday, 'hour_utc': p.hour_utc, 'status': p.status,
            'next_run_at': p.next_run_at.isoformat() if p.next_run_at else None,
            'last_run_at': p.last_run_at.isoformat() if p.last_run_at else None, 'last_result': p.last_result}


def _decision(session, policy, before, after, subject):
    from core import decision_sites as _ds
    _ds.policy_change(session, policy, before, after, subject=subject, task='comms')


def save_list(session, owner, name, members, consent, list_id=None):
    from sqlalchemy import select
    name = re.sub(r'\s+', ' ', str(name or '')).strip()[:80]
    if not name:
        raise CommsError('ponle un nombre a la lista')
    mem = clean_members(members)
    if mem and not consent:
        raise CommsError('confirma que estas personas aceptaron recibir tus correos', 'consent_required')
    lst = session.get(CommList, list_id) if list_id else None
    if list_id and (lst is None or lst.owner != owner):
        raise CommsError('esa lista no existe', 'not_found', 404)
    if lst is None:
        dup = session.scalars(select(CommList).where(CommList.owner == owner, CommList.name == name)).first()
        if dup:
            raise CommsError('ya tienes una lista con ese nombre')
        lst = CommList(id=_uuid(), owner=owner, name=name, members=[], consent=False)
        session.add(lst)
        before = None
    else:
        before = {'name': lst.name, 'count': len(lst.members or []), 'consent': bool(lst.consent)}
    lst.name, lst.members, lst.consent = name, mem, bool(consent) and bool(mem)
    session.flush()
    _decision(session, 'comms.list', before, {'name': name, 'count': len(mem), 'consent': lst.consent},
              {'list_id': lst.id})
    return list_view(lst)


def delete_list(session, owner, list_id):
    from sqlalchemy import select
    lst = session.get(CommList, list_id)
    if lst is None or lst.owner != owner:
        raise CommsError('esa lista no existe', 'not_found', 404)
    for p in session.scalars(select(CommProgram).where(CommProgram.list_id == list_id)).all():
        session.delete(p)
    _decision(session, 'comms.list', {'name': lst.name, 'count': len(lst.members or [])}, {'deleted': True},
              {'list_id': list_id})
    session.delete(lst)
    return True


def lists_of(session, owner):
    from sqlalchemy import select
    return [list_view(x) for x in session.scalars(select(CommList).where(CommList.owner == owner)
                                                 .order_by(CommList.name)).all()]


def find_list(session, owner, name_or_id):
    from sqlalchemy import select
    q = str(name_or_id or '').strip()
    rows = session.scalars(select(CommList).where(CommList.owner == owner)).all()
    for x in rows:
        if x.id == q or x.name.lower() == q.lower():
            return x
    hits = [x for x in rows if q and q.lower() in x.name.lower()]
    return hits[0] if len(hits) == 1 else None


# ── programas (agente) ───────────────────────────────────────────────────────
def next_run(weekday, hour_utc, after=None):
    after = after or _now()
    base = after.replace(minute=0, second=0, microsecond=0, hour=int(hour_utc) % 24)
    for d in range(0, 8):
        cand = base + timedelta(days=d)
        if cand > after and (weekday is None or cand.weekday() == int(weekday)):
            return cand
    return base + timedelta(days=7)


def save_program(session, owner, data, program_id=None):
    name = re.sub(r'\s+', ' ', str(data.get('name') or '')).strip()[:80]
    question = str(data.get('question') or '').strip()[:600]
    if not name or len(question) < 8:
        raise CommsError('ponle nombre y escribe qué quieres que Khipu informe')
    lst = session.get(CommList, str(data.get('list_id') or ''))
    if lst is None or lst.owner != owner:
        raise CommsError('elige una de tus listas', 'not_found', 404)
    if not lst.consent or not lst.members:
        raise CommsError('la lista no tiene contactos con consentimiento confirmado', 'consent_required')
    wd = data.get('weekday')
    wd = None if wd in (None, '', 'daily') else max(0, min(6, int(wd)))
    hour = max(0, min(23, int(data.get('hour_utc') if data.get('hour_utc') is not None else 13)))
    status = 'paused' if data.get('status') == 'paused' else 'active'
    p = session.get(CommProgram, program_id) if program_id else None
    if program_id and (p is None or p.owner != owner):
        raise CommsError('ese agente no existe', 'not_found', 404)
    before = program_view(p) if p else None
    if p is None:
        p = CommProgram(id=_uuid(), owner=owner)
        session.add(p)
    p.name, p.list_id, p.question, p.lang = name, lst.id, question, ('en' if data.get('lang') == 'en' else 'es')
    p.weekday, p.hour_utc, p.status = wd, hour, status
    p.next_run_at = next_run(wd, hour) if status == 'active' else None
    session.flush()
    after = {k: v for k, v in program_view(p).items() if k in ('name', 'list_id', 'weekday', 'hour_utc', 'status')}
    after['question_chars'] = len(question)
    _decision(session, 'comms.program', {k: before[k] for k in after if before and k in before} if before else None,
              after, {'program_id': p.id})
    return program_view(p)


def delete_program(session, owner, program_id):
    p = session.get(CommProgram, program_id)
    if p is None or p.owner != owner:
        raise CommsError('ese agente no existe', 'not_found', 404)
    _decision(session, 'comms.program', {'name': p.name, 'status': p.status}, {'deleted': True}, {'program_id': p.id})
    session.delete(p)
    return True


def programs_of(session, owner):
    from sqlalchemy import select
    return [program_view(x) for x in session.scalars(select(CommProgram).where(CommProgram.owner == owner)
                                                    .order_by(CommProgram.created_at)).all()]


# ── enviar ───────────────────────────────────────────────────────────────────
def daily_max():
    try:
        return max(1, int(os.getenv('COMMS_DAILY_MAX') or 200))
    except ValueError:
        return 200


def _take_quota(owner, n):
    key = (owner, _now().date().isoformat())
    with _LOCK:
        used = _SENT.get(key, 0)
        if used + n > daily_max():
            raise CommsError(f'tope diario de envíos alcanzado ({daily_max()} destinatarios)', 'daily_cap', 429)
        _SENT[key] = used + n


def send_report_to_list(session, owner, lst, report, subject=None, note=None, http=None, who='agent'):
    """El informe en PDF, por el Gmail del dueño, a la lista en copia oculta. Deja la decisión ANTES de enviar."""
    from core import connectors as C
    if not lst.consent or not lst.members:
        raise CommsError('la lista no tiene contactos con consentimiento confirmado', 'consent_required')
    emails = [m['email'] for m in lst.members][:MAX_MEMBERS]
    _take_quota(owner, len(emails))
    es = report.get('lang') != 'en'
    _decision(session, 'comms.send', None, {'list': lst.name, 'recipients': len(emails), 'by': who,
                                            'question_chars': len(report.get('question') or '')},
              {'list_id': lst.id})
    session.commit()                      # el libro primero: si el envío falla, igual queda que se intentó
    unsub = (UNSUB_ES if es else UNSUB_EN).format(who='Khipus')
    res = C.send_report(owner, {'arguments': {'to': '', 'subject': subject or '', 'note': note or '', 'bcc': emails,
                                              'footer': unsub},
                                'report': report}, http=http)
    return dict(res, recipients=len(emails), list=lst.name)


def propose_list_send(owner, lst, report, subject=None, note=None):
    from core import connectors as C
    es = report.get('lang') != 'en'
    summary = (f'Enviar el informe «{(report.get("question") or "")[:70]}» a la lista «{lst.name}» '
               f'({len(lst.members or [])} personas, copia oculta)') if es else \
              (f'Send the report "{(report.get("question") or "")[:70]}" to the list "{lst.name}" '
               f'({len(lst.members or [])} people, BCC)')
    pid = C.propose(owner, LIST_TOOL, 'gmail', {'list': lst.name, 'list_id': lst.id, 'subject': subject or '',
                                                'note': str(note or '')[:1500]}, summary)
    with C._LOCK:
        if pid in C._PENDING:
            C._PENDING[pid]['report'] = {k: report.get(k) for k in ('env', 'question', 'lang', 'answer')}
    return pid


# ── el agente: corre los programas que tocan ─────────────────────────────────
_APP = {'app': None}
_STARTED = {'on': False}


def ask_khipu(question, lang, owner):
    from core import khipu_chat as kc
    ctx = {'genui': 1, 'mode': 'simple', 'apps_user': owner}
    out = kc.run_chat(question, [], lang, ctx, app=_APP['app'])
    env = out.get('ui') if isinstance(out.get('ui'), dict) else None
    return out, env


def run_program(session, p, http=None, ask=None):
    """Una vuelta de un programa. Nunca lanza: deja el resultado en last_result y programa la siguiente."""
    lst = session.get(CommList, p.list_id)
    res = {'at': _now().isoformat()}
    try:
        if lst is None:
            raise CommsError('la lista ya no existe', 'not_found')
        out, env = (ask or ask_khipu)(p.question, p.lang, p.owner)
        answer = str(out.get('answer') or '')
        if out.get('error') or not answer.strip():
            raise CommsError('Khipu no pudo armar el informe; no se envió nada', 'no_report')
        if 'cifra no verificada' in answer:
            raise CommsError('el informe tenía una cifra sin verificar; no se envió nada', 'unverified')
        report = {'env': env, 'question': p.question, 'lang': p.lang, 'answer': answer}
        sent = send_report_to_list(session, p.owner, lst, report, subject=p.name, http=http, who=f'program:{p.id}')
        res.update(ok=True, recipients=sent['recipients'], message_id=sent.get('message_id'))
    except Exception as e:  # noqa: BLE001 — un programa roto no tumba a los demás
        res.update(ok=False, error=str(e)[:200], code=getattr(e, 'code', type(e).__name__))
    p.last_run_at = _now()
    p.last_result = res
    p.next_run_at = next_run(p.weekday, p.hour_utc) if p.status == 'active' else None
    session.flush()
    return res


def run_due(now=None, ask=None, http=None):
    from sqlalchemy import select

    from ontology.db import ontology_available, session_scope
    if not ontology_available():
        return []
    now = now or _now()
    done = []
    with session_scope() as s:
        due = s.scalars(select(CommProgram).where(CommProgram.status == 'active', CommProgram.next_run_at <= now)
                        .limit(10)).all()
        for p in due:
            done.append((p.id, run_program(s, p, http=http, ask=ask)))
    return done


def enabled():
    off = ('off', '0', 'false', 'no')
    return ((os.getenv('COMMS_AGENT') or 'on').strip().lower() not in off
            and (os.getenv('KHIPU_SCHEDULER') or 'on').strip().lower() not in off)


def start(app=None):
    """Hilo del agente de comunicados (cada 5 min mira qué programas tocan). Idempotente."""
    _APP['app'] = app
    if not enabled() or _STARTED['on']:
        return False
    _STARTED['on'] = True

    def _loop():
        time.sleep(90)
        while True:
            try:
                run_due()
            except Exception as e:  # noqa: BLE001
                log.warning('comunicados: vuelta (%s)', type(e).__name__)
            time.sleep(300)
    threading.Thread(target=_loop, name='comms-agent', daemon=True).start()
    return True
