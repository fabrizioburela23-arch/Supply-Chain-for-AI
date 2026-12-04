"""core/connectors.py — 🧩 CONECTORES: Khipus usa tus apps (Gmail, Sheets, Slack, Notion, Calendar…) por UNA sola puerta,
Composio (2026-11-26, pedido de Fabrizio: «algo que se conecte a todo, sin un MCP por cada cosa»).

Cómo funciona:
  · Una clave del servidor (COMPOSIO_API_KEY en Railway). Cada persona conecta SUS apps con el inicio de sesión oficial
    de cada app (OAuth gestionado por Composio): Khipus nunca ve contraseñas. Persona = huella de su navegador
    (X-Khipu-Owner → `user_id` «kh_<huella>»), así lo de uno nunca se mezcla con lo de otro.
  · El chat tiene dos herramientas: `apps_search` (qué acciones hay) y `apps_run` (usar una).
      - LEER (buscar correos, leer una hoja, ver la agenda) = directo.
      - ESCRIBIR (enviar, crear, borrar, publicar…) = NUNCA directo: queda PENDIENTE y la persona confirma con un clic +
        PIN (engine/connectors.js → POST /api/connectors/confirm). Así un correo con instrucciones escondidas no puede
        hacer que Khipus mande nada por su cuenta.
  · Lo que llega de una app es DATO EXTERNO, nunca instrucciones (se marca así para la IA).
  · Dinero: ninguna acción de Composio toca órdenes; eso sigue siendo solo brokerage.service.
API REST v3.1 de Composio: /tools (buscar), /tools/execute/{slug}, /auth_configs, /connected_accounts(/link), /toolkits.
"""
import hashlib
import json
import logging
import os
import re
import threading
import time
import uuid

log = logging.getLogger('khipu')

DEFAULT_BASE = 'https://backend.composio.dev/api/v3.1'
TIMEOUT_S = 15
MAX_RESULT_CHARS = 6000
PENDING_TTL_S = 15 * 60
# apps sugeridas en la ventana 🧩 (cualquier otra se puede buscar)
SUGGESTED = ('gmail', 'googlecalendar', 'googlesheets', 'googledrive', 'slack', 'notion', 'outlook', 'whatsapp')

_READ_RX = re.compile(r'(^|_)(GET|LIST|SEARCH|FETCH|FIND|READ|RETRIEVE|QUERY|DESCRIBE|VIEW|LOOKUP|COUNT)(_|$)')
_WRITE_RX = re.compile(r'(^|_)(SEND|CREATE|DELETE|REMOVE|UPDATE|POST|REPLY|ADD|MOVE|INSERT|PATCH|SHARE|INVITE|UPLOAD|'
                       r'WRITE|ARCHIVE|TRASH|MODIFY|SET|EXECUTE|RUN|DRAFT|FORWARD|APPEND|CLEAR|BATCH|PUT|MERGE|'
                       r'TRANSFER|PAY|ACCEPT|DECLINE|CANCEL|STAR|LABEL|MARK|RENAME|COPY|PUBLISH|SCHEDULE|EDIT)(_|$)')
_SLUG_RX = re.compile(r'^[A-Z0-9_]{3,120}$')
_APP_RX = re.compile(r'^[a-z0-9_-]{2,60}$')

_PENDING = {}          # id → {owner, tool, app, arguments, summary, at}
_AUTH_CFG = {}         # toolkit → auth_config_id (caché)
_LOCK = threading.Lock()


def api_key():
    return (os.getenv('COMPOSIO_API_KEY') or os.getenv('COMPOSIO_KEY') or '').strip()


def enabled():
    return bool(api_key()) and (os.getenv('COMPOSIO_ENABLED') or 'on').strip().lower() not in ('off', '0', 'false', 'no')


def base():
    return (os.getenv('COMPOSIO_BASE') or DEFAULT_BASE).rstrip('/')


def user_id(owner_key_or_hash):
    """La persona en Composio: huella estable y opaca de la llave del navegador (nunca la llave)."""
    s = str(owner_key_or_hash or '').strip()
    if len(s) < 16:
        return None
    return 'kh_' + hashlib.sha256(('khipu-apps|' + s[:200]).encode('utf-8')).hexdigest()[:32]


class ConnectorError(Exception):
    def __init__(self, msg, code='connector_error', status=502):
        super().__init__(msg)
        self.code, self.status = code, status


def _req(method, path, params=None, body=None, http=None):
    if not enabled():
        raise ConnectorError('Composio no está configurado (falta COMPOSIO_API_KEY)', 'not_configured', 503)
    import requests
    h = http or requests
    try:
        r = h.request(method, base() + path, params=params, json=body, timeout=TIMEOUT_S,
                      headers={'x-api-key': api_key(), 'accept': 'application/json'})
    except Exception as e:  # noqa: BLE001
        raise ConnectorError(f'Composio no respondió ({type(e).__name__})', 'unreachable', 502)
    try:
        data = r.json()
    except Exception:  # noqa: BLE001
        data = {}
    if r.status_code >= 400:
        err = (data or {}).get('error') if isinstance(data, dict) else None
        msg = (err.get('message') if isinstance(err, dict) else err) or f'HTTP {r.status_code}'
        raise ConnectorError(f'Composio: {str(msg)[:200]}', 'upstream', 502 if r.status_code >= 500 else 400)
    return data


def is_write(slug, description=''):
    """¿La acción CAMBIA algo fuera de Khipus? Ante la duda, sí (pedir confirmación nunca hace daño)."""
    s = str(slug or '').upper()
    if _WRITE_RX.search(s):
        return True
    return not _READ_RX.search(s)


def _clip(v, n):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + '…'


def _params_summary(schema):
    props = (schema or {}).get('properties') or {}
    req = set((schema or {}).get('required') or [])
    out = []
    for k, v in list(props.items())[:14]:
        t = (v or {}).get('type') or 'any'
        out.append(f"{k}{'' if k in req else '?'}:{t}")
    return ', '.join(out)


# español → palabras de la API (la búsqueda de Composio es en inglés; «lee mis correos» no encontraba nada, 2026-11-30)
_ES_EN = (('correos', 'emails'), ('correo', 'email'), ('mails', 'emails'), ('leer', 'fetch'), ('lee', 'fetch'),
          ('ver', 'list'), ('últimos', 'latest'), ('ultimos', 'latest'), ('buscar', 'search'), ('busca', 'search'),
          ('enviar', 'send'), ('envía', 'send'), ('envia', 'send'), ('mandar', 'send'), ('manda', 'send'),
          ('borrador', 'draft'), ('responder', 'reply'), ('agenda', 'calendar events'), ('calendario', 'calendar'),
          ('evento', 'event'), ('eventos', 'events'), ('reunión', 'meeting'), ('reunion', 'meeting'), ('crear', 'create'),
          ('hoja', 'spreadsheet'), ('hojas', 'spreadsheet'), ('fila', 'row'), ('filas', 'rows'), ('archivo', 'file'),
          ('archivos', 'files'), ('carpeta', 'folder'), ('mensaje', 'message'), ('mensajes', 'messages'),
          ('canal', 'channel'), ('contacto', 'contact'), ('contactos', 'contacts'), ('página', 'page'), ('pagina', 'page'))
# acciones conocidas (verificadas en Composio) para que lo más común funcione aunque la búsqueda falle
KNOWN = {
    'gmail': [('GMAIL_FETCH_EMAILS', 'List/read the latest emails (query = Gmail search like "is:unread", max_results)',
               'query?:string, max_results?:integer, label_ids?:array'),
              ('GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID', 'Read ONE email in full by its message_id', 'message_id:string'),
              ('GMAIL_SEARCH_PEOPLE', 'Find a contact by name or email', 'query:string'),
              ('GMAIL_CREATE_EMAIL_DRAFT', 'Create a draft email (not sent)', 'recipient_email?:string, subject?:string, body?:string'),
              ('GMAIL_SEND_EMAIL', 'Send an email', 'recipient_email:string, subject:string, body:string, is_html?:boolean')],
}


# lecturas que apps_search ejecuta sola cuando son lo mejor para la pregunta (argumentos por defecto)
AUTO_READ = {'GMAIL_FETCH_EMAILS': {'max_results': 5, 'label_ids': ['INBOX']}}


def to_english(q):
    t = ' ' + str(q or '').lower() + ' '
    for es, en in _ES_EN:
        t = re.sub(r'(?<=\W)' + re.escape(es) + r'(?=\W)', en, t)
    return re.sub(r'\s+', ' ', t).strip()


def _item(it):
    slug = str(it.get('slug') or '')
    if not _SLUG_RX.match(slug):
        return None
    return {'tool': slug, 'app': ((it.get('toolkit') or {}).get('slug') or '').lower(),
            'what': _clip(it.get('human_description') or it.get('description') or it.get('name') or '', 220),
            'params': _params_summary(it.get('input_parameters')),
            'changes_something': is_write(slug, it.get('description'))}


def _score(t, words):
    hay = (t['tool'] + ' ' + t['what']).lower()
    return sum(1 for w in words if len(w) > 2 and w in hay)


def search_tools(query, app=None, limit=6, http=None, apps=None):
    """Acciones para la tarea. 1) búsqueda de Composio con la consulta en inglés; 2) si no hay nada, la lista de la
    app (o de las apps conectadas) ordenada aquí por palabras; 3) siempre suma las acciones conocidas que calzan."""
    if not enabled():
        raise ConnectorError('Composio no está configurado (falta COMPOSIO_API_KEY)', 'not_configured', 503)
    lim = max(1, min(10, int(limit or 6)))
    q = to_english(query)
    app = str(app).lower() if app and _APP_RX.match(str(app).lower()) else None
    params = {'query': q[:200], 'limit': lim, 'toolkit_versions': 'latest'}
    if app:
        params['toolkit_slug'] = app
    out = []
    try:
        data = _req('GET', '/tools', params=params, http=http)
        out = [x for x in (_item(it) for it in (data.get('items') or [])) if x][:lim]
    except ConnectorError:
        out = []
    words = re.findall(r'[a-z]+', q)
    targets = [app] if app else [a for a in (apps or []) if _APP_RX.match(a)][:3]
    if not out:
        for a in targets:
            try:
                data = _req('GET', '/tools', params={'toolkit_slug': a, 'limit': 100, 'toolkit_versions': 'latest'}, http=http)
            except ConnectorError:
                continue
            cands = [x for x in (_item(it) for it in (data.get('items') or [])) if x]
            cands.sort(key=lambda t: -_score(t, words))
            out += [t for t in cands if _score(t, words) > 0][:lim]
    seen = {t['tool'] for t in out}
    for a in (targets or list(KNOWN)):
        for slug, what, prm in KNOWN.get(a, []):
            t = {'tool': slug, 'app': a, 'what': what, 'params': prm, 'changes_something': is_write(slug)}
            if slug not in seen and (_score(t, words) > 0 or not out):
                out.append(t)
                seen.add(slug)
    out.sort(key=lambda t: -_score(t, words))
    return out[:lim]


# lo que vuelve de una app puede ser enorme (correos en base64): se deja lo legible y se recorta
_HEAVY = {'payload', 'parts', 'raw', 'attachmentList', 'attachments', 'headers', 'labelIds', 'historyId', 'sizeEstimate'}


def compact(v, depth=0):
    if depth > 6:
        return None
    if isinstance(v, dict):
        return {k: compact(x, depth + 1) for k, x in v.items() if k not in _HEAVY}
    if isinstance(v, list):
        return [compact(x, depth + 1) for x in v[:25]]
    if isinstance(v, str):
        return v if len(v) <= 700 else v[:700] + '…'
    return v


def connections(uid, http=None):
    """{app: status} de las apps que esta persona conectó."""
    if not uid:
        return {}
    data = _req('GET', '/connected_accounts', params={'user_ids': [uid], 'limit': 50}, http=http)
    out = {}
    for it in data.get('items') or []:
        app = ((it.get('toolkit') or {}).get('slug') or '').lower()
        st = str(it.get('status') or '').upper()
        if app and (st == 'ACTIVE' or app not in out):
            out[app] = st
    return out


def _auth_config(app, http=None):
    with _LOCK:
        if app in _AUTH_CFG:
            return _AUTH_CFG[app]
    data = _req('GET', '/auth_configs', params={'toolkit_slug': app, 'limit': 5}, http=http)
    items = data.get('items') or []
    cid = next((i.get('id') for i in items if i.get('id')), None)
    if not cid:
        made = _req('POST', '/auth_configs', body={'toolkit': {'slug': app},
                                                   'auth_config': {'type': 'use_composio_managed_auth'}}, http=http)
        cid = ((made or {}).get('auth_config') or {}).get('id')
    if not cid:
        raise ConnectorError(f'{app}: no se pudo preparar el inicio de sesión', 'no_auth_config', 502)
    with _LOCK:
        _AUTH_CFG[app] = cid
    return cid


def connect_link(uid, app, callback_url=None, http=None):
    app = str(app or '').lower()
    if not uid or not _APP_RX.match(app):
        raise ConnectorError('app inválida', 'bad_request', 400)
    body = {'auth_config_id': _auth_config(app, http=http), 'user_id': uid}
    if callback_url and str(callback_url).startswith(('https://', 'http://localhost')):
        body['callback_url'] = str(callback_url)[:500]
    data = _req('POST', '/connected_accounts/link', body=body, http=http)
    url = data.get('redirect_url')
    if not (isinstance(url, str) and url.startswith('https://')):
        raise ConnectorError('Composio no devolvió el enlace de inicio de sesión', 'upstream', 502)
    return {'app': app, 'redirect_url': url, 'expires_at': data.get('expires_at')}


def execute(uid, slug, arguments, http=None):
    if not uid or not _SLUG_RX.match(str(slug or '')):
        raise ConnectorError('acción inválida', 'bad_request', 400)
    args = dict(arguments or {})
    if slug == 'GMAIL_FETCH_EMAILS':          # por defecto, pocos correos y sin el cuerpo en base64
        args.setdefault('max_results', 5)
        args.setdefault('include_payload', False)
    data = _req('POST', f'/tools/execute/{slug}', body={'user_id': uid, 'arguments': args}, http=http)
    ok = bool(data.get('successful'))
    return {'ok': ok, 'data': _clip(compact(data.get('data')), MAX_RESULT_CHARS) if ok else None,
            'error': None if ok else _clip(data.get('error') or 'falló', 300)}


# ── acciones que ESCRIBEN: pendientes hasta que la persona confirma ─────────────
def _gc():
    now = time.time()
    for k in [k for k, v in _PENDING.items() if now - v['at'] > PENDING_TTL_S]:
        _PENDING.pop(k, None)


def propose(uid, slug, app, arguments, summary):
    with _LOCK:
        _gc()
        mine = [k for k, v in _PENDING.items() if v['owner'] == uid]
        for k in mine[:-4]:                   # máximo 5 pendientes por persona
            _PENDING.pop(k, None)
        pid = uuid.uuid4().hex[:16]
        _PENDING[pid] = {'owner': uid, 'tool': slug, 'app': app, 'arguments': arguments or {},
                         'summary': _clip(summary or slug, 300), 'at': time.time()}
    return pid


def pending(uid):
    with _LOCK:
        _gc()
        return [{'id': k, 'tool': v['tool'], 'app': v['app'], 'summary': v['summary'],
                 'arguments': _clip(v['arguments'], 1200), 'at': v['at']}
                for k, v in _PENDING.items() if v['owner'] == uid]


def take(uid, pid):
    """Saca la pendiente (una sola vez) si es de esta persona."""
    with _LOCK:
        _gc()
        p = _PENDING.get(str(pid or ''))
        if not p or p['owner'] != uid:
            return None
        return _PENDING.pop(str(pid))


def drop(uid, pid):
    return take(uid, pid) is not None


def status():
    return {'enabled': enabled(), 'base': base(), 'pending': len(_PENDING), 'suggested': list(SUGGESTED)}


# ── INFORME por correo (2026-11-29, pedido de Fabrizio: «mándame ese informe por correo electrónico») ──────────
# La última respuesta de cada persona queda en memoria (2 h) para que «mándamelo» sepa QUÉ informe; el PDF se arma
# en el servidor (core/report_pdf.py) y sale por SU Gmail con el proxy de Composio (API de Gmail, MIME con adjunto).
# Siempre como pendiente: clic + PIN (connectors_api.confirm). Nunca a otra cuenta que la de la persona.
REPORT_TOOL = 'KHIPUS_EMAIL_REPORT'
REPORT_TTL_S = 2 * 3600
GMAIL_API = 'https://gmail.googleapis.com/gmail/v1/users/me'
_EMAIL_RX = re.compile(r'^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}$')
_LAST = {}             # uid → {'env', 'question', 'lang', 'answer', 'at'}


def remember_report(uid, env, question, lang='es', answer=''):
    if not uid:
        return
    with _LOCK:
        _LAST[uid] = {'env': env if isinstance(env, dict) else None, 'question': str(question or '')[:300],
                      'lang': 'en' if lang == 'en' else 'es', 'answer': str(answer or '')[:8000], 'at': time.time()}
        if len(_LAST) > 500:
            for k in sorted(_LAST, key=lambda k: _LAST[k]['at'])[:100]:
                _LAST.pop(k, None)


def last_report(uid):
    with _LOCK:
        r = _LAST.get(uid)
        if not r or time.time() - r['at'] > REPORT_TTL_S:
            return None
        return dict(r)


def valid_email(s):
    s = str(s or '').strip()
    return s if _EMAIL_RX.match(s) else None


def propose_report(uid, report, to=None, subject=None, note=None):
    """Pendiente de «enviar este informe por correo». `report` = {env, question, lang, answer}."""
    to = valid_email(to) if to else None
    q = report.get('question') or ''
    subj = str(subject or '').strip()[:150] or (('Informe Khipus: ' if report.get('lang') != 'en' else 'Khipus report: ')
                                                + q[:110])
    es = report.get('lang') != 'en'
    summary = ((f'Enviar el informe «{q[:80]}» en PDF a ' + (to or 'tu propio Gmail')) if es else
               (f'Send the report "{q[:80]}" as a PDF to ' + (to or 'your own Gmail')))
    args = {'to': to or '', 'subject': subj, 'note': str(note or '')[:1500]}
    pid = propose(uid, REPORT_TOOL, 'gmail', args, summary)
    with _LOCK:
        if pid in _PENDING:
            _PENDING[pid]['report'] = {k: report.get(k) for k in ('env', 'question', 'lang', 'answer')}
    return pid


def account_id(uid, app, http=None):
    data = _req('GET', '/connected_accounts', params={'user_ids': [uid], 'toolkit_slugs': [app], 'statuses': ['ACTIVE'],
                                                      'limit': 5}, http=http)
    for it in data.get('items') or []:
        if str(it.get('status') or '').upper() == 'ACTIVE' and it.get('id'):
            return it['id']
    raise ConnectorError(f'{app} no está conectada: conéctala en 🧩 Conectores', 'not_connected', 400)


def proxy(uid, app, endpoint, method='GET', body=None, http=None):
    data = _req('POST', '/tools/execute/proxy', body={'connected_account_id': account_id(uid, app, http=http),
                                                      'user_id': uid, 'endpoint': endpoint, 'method': method,
                                                      'body': body}, http=http)
    st = int(data.get('status') or 0)
    if st >= 400:
        raise ConnectorError(f'{app}: HTTP {st} — {_clip(data.get("data"), 200)}', 'upstream', 502)
    return data.get('data') or {}


def build_mime(to, subject, text, pdf_bytes, filename, bcc=None):
    import base64
    from email.mime.application import MIMEApplication
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    msg = MIMEMultipart()
    msg['To'] = to
    if bcc:                                   # comunicados: la lista va en copia OCULTA (nadie ve a los demás)
        msg['Bcc'] = ', '.join(bcc)
    msg['Subject'] = subject
    msg.attach(MIMEText(text, 'plain', 'utf-8'))
    part = MIMEApplication(pdf_bytes, _subtype='pdf')
    part.add_header('Content-Disposition', 'attachment', filename=filename)
    msg.attach(part)
    return base64.urlsafe_b64encode(msg.as_bytes()).decode('ascii')


def send_report(uid, pending_item, http=None):
    """Arma el PDF y lo manda por el Gmail de la persona. → {'ok', 'to', 'message_id'}"""
    from core.report_pdf import build_pdf
    rep = pending_item.get('report') or {}
    args = pending_item.get('arguments') or {}
    to = valid_email(args.get('to'))
    if not to:
        prof = proxy(uid, 'gmail', GMAIL_API + '/profile', 'GET', http=http)
        to = valid_email(prof.get('emailAddress'))
        if not to:
            raise ConnectorError('no pude leer tu dirección de Gmail', 'upstream', 502)
    es = rep.get('lang') != 'en'
    pdf = build_pdf(rep.get('env'), rep.get('question') or '', rep.get('lang') or 'es', rep.get('answer') or '')
    stamp = time.strftime('%Y-%m-%d')
    text = (str(args.get('note') or '').strip() + '\n\n' if args.get('note') else '') + (
        'Adjunto el informe de Khipus Finance Intelligence. Cada cifra lleva su fuente y hora. '
        'Información, no recomendación de inversión.' if es else
        'Attached is the Khipus Finance Intelligence report. Every figure carries its source and time. '
        'Information, not investment advice.')
    if args.get('footer'):
        text += '\n\n' + str(args['footer'])[:400]
    bcc = [e for e in (args.get('bcc') or []) if valid_email(e)][:200]
    raw = build_mime(to, args.get('subject') or 'Khipus', text, pdf, f'khipus-informe-{stamp}.pdf', bcc=bcc)
    sent = proxy(uid, 'gmail', GMAIL_API + '/messages/send', 'POST', body={'raw': raw}, http=http)
    return {'ok': True, 'to': to, 'message_id': sent.get('id'), 'bytes': len(pdf), **({'bcc': len(bcc)} if bcc else {})}
