"""ontology/link_isolated.py — LOTE PARA LAS EMPRESAS SUELTAS (2026-12-14, pedido de Fabrizio: «arma el lote para las
624 empresas sueltas»).

En producción (dic-2026) 624 de 3.314 empresas no tenían NINGUNA conexión: no pesan en el riesgo, no aparecen como
proveedor ni cliente de nadie. Este lote les PROPONE proveedores y clientes por PARECIDO ESTRUCTURAL con el motor de
tensores de siempre (matrix/tensor.suggest_links, el mismo que usa IncorporarEmpresa): «empresas de tu misma
categoría / sector / país y con palabras parecidas le compran a X → probablemente tú también».

Reglas (las mismas que una empresa nueva):
  · Cada sugerencia entra como vínculo `proposed` con confianza 0 (fuente 'tensor_v2', `lote: 'sueltas'`): NO pesa en
    el riesgo hasta que una persona lo confirma con un clic. Confirmar solo sería ampliar SAFE_AUTO (PIN, Fabrizio).
  · Hasta PER_SIDE proveedores + PER_SIDE clientes por empresa, solo con puntaje ≥ MIN_SCORE.
  · Cada propuesta pasa por execute_action('ProponerVinculo') → deja SU decisión en el libro (principal
    system:lote_sueltas).
  · Nunca repite un par que ya existió (vigente, propuesto o rechazado): rechazar es definitivo para el lote.
  · Una empresa sin sugerencias se salta RETRY_DAYS días (el grafo cambia y quizá después sí haya).

Quién lo corre: el latido del servidor (ontology/curation_loop.py), BATCH empresas por vuelta (25 cada 20 min →
las 624 en unas 9 horas). Sin IA (solo cálculo), así que no gasta. ONTOLOGY_LINK_ISOLATED=off lo apaga;
ONTOLOGY_LINK_ISOLATED_BATCH cambia el tamaño. Progreso de solo lectura: GET /api/ontology/isolated.
"""
import logging
import os
import threading
import time

from sqlalchemy import select, func as sqlfunc

from ontology.models import ObjectRecord, LinkRecord

log = logging.getLogger('khipu')

NAME = 'lote_sueltas'
ACTOR = 'agent:lote_sueltas'
PER_SIDE = 2
MIN_SCORE = 0.15                     # medido sobre el catálogo: ~4 de cada 10 sugerencias coinciden con un vínculo real
RETRY_DAYS = 7

_TRIED = {}                          # company_id → epoch del último intento SIN sugerencias (se pierde al reiniciar)
_STATS = {'runs': 0, 'proposed': 0, 'checked': 0, 'no_match': 0, 'last': None, 'last_error': None}
_LOCK = threading.Lock()


def enabled():
    return (os.getenv('ONTOLOGY_LINK_ISOLATED') or 'on').strip().lower() not in ('off', '0', 'false', 'no')


def batch_size():
    try:
        return max(1, min(200, int(os.getenv('ONTOLOGY_LINK_ISOLATED_BATCH') or 25)))
    except ValueError:
        return 25


def isolated_ids(session):
    """Empresas vigentes (no retiradas) sin NINGÚN vínculo vigente con OTRA EMPRESA, en orden estable por id.
    Los vínculos a noticias, fuentes o factores (about/affects…) no cuentan: en producción (dic-2026) TODAS las 624
    sueltas tenían alguno de esos, y con la regla anterior («ningún vínculo») el lote no encontraba ninguna."""
    comps = dict(session.execute(select(ObjectRecord.id, ObjectRecord.properties)
                                 .where(ObjectRecord.type == 'Company')).all())
    linked = set()
    for a, b in session.execute(select(LinkRecord.source_id, LinkRecord.target_id)
                                .where(LinkRecord.valid_to.is_(None))).all():
        if a in comps and b in comps and a != b:
            linked.add(a)
            linked.add(b)
    return sorted(i for i, props in comps.items() if i not in linked and not (props or {}).get('retired'))


def _profile(obj):
    p = obj.properties or {}
    return {'label': obj.label, 'cat': p.get('cat'), 'sector': p.get('sector'), 'country': p.get('country'),
            'role': p.get('role') or p.get('description') or p.get('desc')}


def _pair_ever(session, a, b, rel):
    """¿Ese vínculo existió alguna vez (vigente, propuesto o rechazado)? → no se vuelve a proponer."""
    return session.execute(select(LinkRecord.id).where(
        LinkRecord.source_id == a, LinkRecord.target_id == b, LinkRecord.rel_type == rel).limit(1)).first() is not None


def _suggest(profile, m=None):
    from matrix import tensor
    return tensor.suggest_links(new=profile, m=m, n=10) or {}


def propose_for(session, obj, suggest=None, per_side=PER_SIDE, min_score=MIN_SCORE, dry_run=False):
    """Propone hasta per_side proveedores + per_side clientes para UNA empresa suelta. Devuelve la lista."""
    from ontology.actions import execute_action
    from core import identity
    sug = (suggest or _suggest)(_profile(obj))
    out = []
    for side in ('suppliers', 'customers'):
        k = 0
        for c in sug.get(side) or []:
            if k >= per_side or (c.get('score') or 0) < min_score:
                break
            other = c.get('id')
            if not other or other == obj.id or not session.get(ObjectRecord, other):
                continue
            src, dst = (other, obj.id) if side == 'suppliers' else (obj.id, other)
            rel = c.get('rel') or 'supply'
            if _pair_ever(session, src, dst, rel):
                continue
            via = ', '.join(v.get('label') or v.get('id') or '' for v in c.get('via') or [])
            item = {'from': src, 'to': dst, 'rel_type': rel, 'score': c.get('score'), 'via': via}
            if not dry_run:
                r = execute_action(session, 'ProponerVinculo', {
                    'from_id': src, 'to_id': dst, 'tipo': rel, 'fuente': 'tensor_v2',
                    'metadata': {'confidence': 0.0, 'tensor_score': c.get('score'),
                                 'peers_with_link': c.get('peers_with_link'), 'lote': 'sueltas',
                                 'proposed_reason': 'structural_guess',
                                 'rel_label': f'Propuesto por parecido estructural (como {via}) — revisar',
                                 'rel_label_en': f'Proposed by structural similarity (like {via}) — review'}},
                    ACTOR, principal=identity.system(NAME), correlation_id=f'{NAME}:{obj.id}')
                item['link_id'] = r.get('link_id')
            out.append(item)
            k += 1
    return out


def run(session, limit=None, suggest=None, dry_run=False, now=None):
    """Una vuelta del lote: toma hasta `limit` empresas sueltas (saltando las que no tuvieron sugerencias hace poco)
    y les propone vínculos. Cada empresa en su SAVEPOINT: una que falle no tumba la vuelta."""
    limit = limit or batch_size()
    now = now or time.time()
    todo = [i for i in isolated_ids(session) if i not in _TRIED or now - _TRIED[i] > RETRY_DAYS * 86400][:limit]
    rep = {'checked': 0, 'proposed': 0, 'no_match': 0, 'errors': 0, 'items': []}
    for oid in todo:
        obj = session.get(ObjectRecord, oid)
        if obj is None:
            continue
        rep['checked'] += 1
        sp = session.begin_nested()
        try:
            got = propose_for(session, obj, suggest=suggest, dry_run=dry_run)
            sp.commit()
        except Exception as e:  # noqa: BLE001 — una empresa con datos raros no frena el lote
            sp.rollback()
            rep['errors'] += 1
            log.warning('lote sueltas: %s (%s)', oid, type(e).__name__)
            continue
        if got:
            rep['proposed'] += len(got)
            rep['items'].append({'company': oid, 'links': got})
        else:
            rep['no_match'] += 1
            if not dry_run:
                _TRIED[oid] = now
    if not dry_run:
        with _LOCK:
            _STATS['runs'] += 1
            for k in ('checked', 'proposed', 'no_match'):
                _STATS[k] += rep[k]
            _STATS['last'] = now
    return rep


def tick():
    """La vuelta que da el latido del servidor. Nunca lanza."""
    if not enabled():
        return None
    try:
        from ontology.db import ontology_available, session_scope
        if not ontology_available():
            return None
        with session_scope() as s:
            return run(s)
    except Exception as e:  # noqa: BLE001
        with _LOCK:
            _STATS['last_error'] = type(e).__name__
        log.warning('lote sueltas: vuelta (%s)', type(e).__name__)
        return None


def status(session=None):
    """Progreso, de solo lectura: cuántas siguen sueltas y cuántos vínculos propuso el lote (y cuántos ya revisó una
    persona) — contados en la base, así sobreviven a un reinicio."""
    out = {'enabled': enabled(), 'batch': batch_size(), 'per_side': PER_SIDE, 'min_score': MIN_SCORE,
           'session': dict(_STATS)}
    if session is None:
        return out
    out['isolated_now'] = len(isolated_ids(session))
    lote = LinkRecord.properties['lote'].astext == 'sueltas'
    st = LinkRecord.properties['status'].astext
    rows = session.execute(select(st, LinkRecord.valid_to.is_(None), sqlfunc.count())
                           .where(lote).group_by(st, LinkRecord.valid_to.is_(None))).all()
    tot = {'proposed': 0, 'confirmed': 0, 'rejected': 0}
    for s_, alive, n in rows:
        if not alive:
            tot['rejected'] += n
        elif s_ == 'confirmed':
            tot['confirmed'] += n
        else:
            tot['proposed'] += n
    out['links'] = tot
    return out
