"""core/comms_api.py — /api/comms/* : la ventana 📣 Comunicados (engine/comms.js). Lógica en core/comms.py.

  GET  /api/comms                          → mis listas y mis agentes programados
  POST /api/comms/lists                    → crear/editar lista (PIN; policy.change 'comms.list')
  POST /api/comms/lists/<id>/delete        → borrar lista y sus agentes (PIN)
  POST /api/comms/programs                 → crear/editar agente programado = aprobación permanente (PIN; 'comms.program')
  POST /api/comms/programs/<id>/delete     → borrarlo (PIN)
  POST /api/comms/programs/<id>/run        → correrlo YA (prueba real; PIN; 'comms.send')
  POST /api/comms/send                     → deja PENDIENTE «enviar este informe a la lista X» (se confirma con PIN en
                                             /api/connectors/confirm, como todo lo que escribe)
Dueño = huella de X-Khipu-Owner (la misma persona que en 🧩 Conectores). Sin base de datos → 503.
"""
import logging

from flask import Blueprint, current_app, jsonify, request

from core import comms as M
from core import connectors as C
from core.http import rate_limit

log = logging.getLogger('khipu')
comms_bp = Blueprint('comms', __name__, url_prefix='/api/comms')


def _owner():
    return C.user_id(request.headers.get('X-Khipu-Owner'))


def _body():
    b = request.get_json(silent=True)
    return b if isinstance(b, dict) else {}


def _db():
    from ontology.db import ontology_available
    return ontology_available()


def _guard(pin=True):
    """→ (owner, None) o (None, respuesta de error)."""
    if pin:
        from core.pin import pin_error
        err = pin_error(where='comms', strict=True)
        if err:
            return None, err
    owner = _owner()
    if not owner:
        return None, (jsonify({'error': 'falta la llave del navegador', 'code': 'need_owner'}), 400)
    if not _db():
        return None, (jsonify({'error': 'sin base de datos', 'code': 'db_unavailable'}), 503)
    return owner, None


def _run(fn):
    from ontology.db import session_scope
    try:
        with session_scope() as s:
            return jsonify(fn(s))
    except M.CommsError as e:
        return jsonify({'error': str(e), 'code': e.code}), e.status
    except C.ConnectorError as e:
        return jsonify({'error': str(e), 'code': e.code}), e.status
    except Exception as e:  # noqa: BLE001 — sin libro no hay escritura
        log.warning('comunicados: %s', type(e).__name__)
        return jsonify({'error': 'no se pudo registrar; no se cambió nada', 'code': 'ledger_unavailable'}), 503


@comms_bp.route('', methods=['GET'])
@rate_limit(120, 300)
def overview():
    owner, err = _guard(pin=False)
    if err:
        return err
    return _run(lambda s: {'lists': M.lists_of(s, owner), 'programs': M.programs_of(s, owner),
                           'connectors': C.enabled(), 'daily_max': M.daily_max()})


@comms_bp.route('/lists', methods=['POST'])
@rate_limit(40, 600)
def save_list():
    owner, err = _guard()
    if err:
        return err
    b = _body()
    return _run(lambda s: M.save_list(s, owner, b.get('name'), b.get('members'), bool(b.get('consent')), b.get('id')))


@comms_bp.route('/lists/<list_id>/delete', methods=['POST'])
@rate_limit(40, 600)
def delete_list(list_id):
    owner, err = _guard()
    if err:
        return err
    return _run(lambda s: {'ok': M.delete_list(s, owner, list_id)})


@comms_bp.route('/programs', methods=['POST'])
@rate_limit(40, 600)
def save_program():
    owner, err = _guard()
    if err:
        return err
    b = _body()
    return _run(lambda s: M.save_program(s, owner, b, b.get('id')))


@comms_bp.route('/programs/<program_id>/delete', methods=['POST'])
@rate_limit(40, 600)
def delete_program(program_id):
    owner, err = _guard()
    if err:
        return err
    return _run(lambda s: {'ok': M.delete_program(s, owner, program_id)})


@comms_bp.route('/programs/<program_id>/run', methods=['POST'])
@rate_limit(10, 600)
def run_program(program_id):
    owner, err = _guard()
    if err:
        return err
    try:
        M._APP['app'] = M._APP['app'] or current_app._get_current_object()
    except Exception:  # noqa: BLE001
        pass

    def go(s):
        p = s.get(M.CommProgram, program_id)
        if p is None or p.owner != owner:
            raise M.CommsError('ese agente no existe', 'not_found', 404)
        return M.run_program(s, p)
    return _run(go)


@comms_bp.route('/send', methods=['POST'])
@rate_limit(20, 600)
def send():
    owner, err = _guard(pin=False)
    if err:
        return err
    if not C.enabled():
        return jsonify({'error': 'Conectores apagados (falta COMPOSIO_API_KEY)', 'code': 'not_configured'}), 503
    b = _body()
    rep = {'env': b.get('env') if isinstance(b.get('env'), dict) else None, 'question': str(b.get('question') or '')[:300],
           'lang': 'en' if b.get('lang') == 'en' else 'es', 'answer': str(b.get('answer') or '')[:8000]}
    if not rep['env'] and not rep['answer']:
        return jsonify({'error': 'no hay informe que enviar', 'code': 'bad_request'}), 400

    def go(s):
        lst = M.find_list(s, owner, b.get('list_id') or b.get('list'))
        if lst is None:
            raise M.CommsError('elige una de tus listas', 'not_found', 404)
        if not lst.consent or not lst.members:
            raise M.CommsError('la lista no tiene contactos con consentimiento confirmado', 'consent_required')
        pid = M.propose_list_send(owner, lst, rep)
        return {'ok': True, 'pending': [x for x in C.pending(owner) if x['id'] == pid]}
    return _run(go)
