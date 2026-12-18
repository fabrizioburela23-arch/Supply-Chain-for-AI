---
tipo: "modulo"
capa: "Ontología y grafo temporal"
ruta: "ontology/link_isolated.py"
lenguaje: "python"
lineas: 197
aliases: ["ontology/link_isolated.py"]
tags: ["capa/ontologia", "tipo/modulo"]
---

# ontology/link_isolated.py

> Módulo · capa [[Capa Ontología y grafo temporal]] · 197 líneas · `ontology/link_isolated.py`

## Para qué sirve

LOTE PARA LAS EMPRESAS SUELTAS (2026-12-14, pedido de Fabrizio: «arma el lote para las 624 empresas sueltas»).

## API pública

- `enabled()` _(línea 44)_
- `batch_size()` _(línea 48)_
- `isolated_ids(session)` — Empresas vigentes (no retiradas) sin NINGÚN vínculo vigente con OTRA EMPRESA, en orden estable por id. Los vínculos a noticias, fuentes o … _(línea 55)_
- `propose_for(session, obj, suggest=…, per_side=…, min_score=…, dry_run=…)` — Propone hasta per_side proveedores + per_side clientes para UNA empresa suelta. Devuelve la lista. _(línea 87)_
- `run(session, limit=…, suggest=…, dry_run=…, now=…)` — Una vuelta del lote: toma hasta `limit` empresas sueltas (saltando las que no tuvieron sugerencias hace poco) y les propone vínculos. Cada … _(línea 122)_
- `tick()` — La vuelta que da el latido del servidor. Nunca lanza. _(línea 159)_
- `status(session=…)` — Progreso, de solo lectura: cuántas siguen sueltas y cuántos vínculos propuso el lote (y cuántos ya revisó una persona) — contados en la … _(línea 176)_

**Internas** (empiezan con `_`): `_profile`, `_pair_ever`, `_suggest`

## Depende de

- [[core.identity.py]] — importa `identity`
- [[matrix.tensor.py]] — importa `tensor`
- [[ontology.actions.py]] — importa `execute_action`
- [[ontology.db.py]] — importa `ontology_available`, `session_scope`
- [[ontology.models.py]] — importa `LinkRecord`, `ObjectRecord`

## Lo usan

- [[ontology.api.py]] — lo importa
- [[ontology.curation_loop.py]] — lo importa

_Además lo importan 1 pruebas (lista abajo)._

## Variables de entorno que lee (solo nombres)

- [[ENV ONTOLOGY_LINK_ISOLATED]]
- [[ENV ONTOLOGY_LINK_ISOLATED_BATCH]]

## Pruebas que lo cubren

- [[tests.test_link_isolated.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
