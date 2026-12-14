---
tipo: "modulo"
capa: "Ontología y grafo temporal"
ruta: "ontology/api.py"
lenguaje: "python"
lineas: 2017
aliases: ["ontology/api.py"]
tags: ["capa/ontologia", "tipo/modulo"]
---

# ontology/api.py

> Módulo · capa [[Capa Ontología y grafo temporal]] · 2.017 líneas · `ontology/api.py`

## Para qué sirve

API REST de la ontología: /api/ontology/\*

## API pública

- `isolated_status()` — Lote para las empresas SUELTAS (ontology/link_isolated.py): cuántas siguen sin conexiones y cuántos vínculos propuso / confirmó / rechazó. … _(línea 159)_
- `status()` _(línea 168)_
- `gates_status()` — Puertas de validación (INFRA_OPERATIVA paso 10): modo (sombra), versión e ir_hash de las formas, reglas, cuántas veces avisó cada regla … _(línea 188)_
- `objects_list()` _(línea 207)_
- `objects_get(object_id)` — Objeto materializado de hoy. Con ?as_of= y/o ?known_at= (paso 23, props_at): sus propiedades en la fecha as_of TAL COMO SE CONOCÍAN en κ, … _(línea 226)_
- `objects_links(object_id)` _(línea 257)_
- `objects_history(object_id)` — ?known_at= (paso 23): solo los eventos que Khipus ya conocía en κ (ISO o versión del grafo). _(línea 266)_
- `graph()` _(línea 286)_
- `graph_diff()` _(línea 308)_
- `actions_list()` — Panel '📋 Registro': timeline de Acciones ejecutadas, filtrable. _(línea 333)_
- `actions_execute(action_type)` — Catálogo de Acciones (Fase 2): CrearTesis, AnotarObjeto, MarcarRiesgo, ProponerVinculo, Confirmar/RechazarVinculo, RegistrarDecision, … _(línea 352)_
- `agents_run()` — Dispara una corrida de todos los agentes (o los que pida `only`). Pensado para un botón manual o un cron externo — ver ontology/agents.py … _(línea 390)_
- `agents_cycle()` — Ciclo EN VIVO (elección de Fabrizio 2026-07-10: automático + reversible): corre los 5 agentes, auto-aprueba las propuestas SEGURAS (anotar, … _(línea 454)_
- `bulk_import_route()` — Carga masiva AUDITADA: objects (solo tipos NO económicos del registro, p.ej. Seat) + links (vía ontology.bulk_import: validación de … _(línea 486)_
- `agents_investigar()` — Body: {query, actor, empresa_id?}. Responde al instante; el resultado aparece como ProposedAction en 🔔 Propuestas (y en GET de este estado). _(línea 597)_
- `agents_proposals_list()` _(línea 630)_
- `select_proposed(status, limit)` _(línea 643)_
- `agents_proposal_approve(proposal_id)` — Aprueba (con ediciones opcionales) → ejecuta la Acción real, auditada con actor='&lt;agente>, aprobado por &lt;humano>'. Reclamo atómico: ver … _(línea 723)_
- `agents_proposal_reject(proposal_id)` _(línea 767)_
- `agents_brief()` — Cronista: Brief Matinal — no requiere aprobación, es informativo. _(línea 792)_
- `alerts_list()` _(línea 811)_
- `select_alerts(owner)` _(línea 820)_
- `alerts_create()` — Body: {owner, rule:{entity,metric,op,value} o {region,event_type}, channel?}. _(línea 832)_
- `alerts_delete(alert_id)` _(línea 860)_
- `alerts_check()` — Evalúa las alertas activas (de `owner` si se pasa) y devuelve las que dispararon ahora — el cliente las convierte en notificaciones del … _(línea 883)_
- `search_objects()` — Búsqueda de entidades desde el SERVIDOR (Phase 1 · M5). _(línea 895)_
- `event_detail(event_id)` — Un evento concreto, con su procedencia resuelta (Phase 1 · M5). _(línea 947)_
- `object_timeline(object_id)` — Qué le ha pasado a esta entidad, en un solo hilo (Phase 1 · M5). Fusiona eventos del grafo y noticias, ordenado por cuándo fue cierto en el … _(línea 981)_
- `global_feed_route()` — Lo último que entró al grafo ENTERO (M6): noticias, relaciones nuevas o terminadas, tesis y acciones — sin la migración ni los precios. … _(línea 1017)_
- `object_news(object_id)` — Noticias que informan sobre una entidad, ya en el grafo (Phase 1 · M4). Solo LEE: no dispara ingesta, para que abrir una ficha no provoque … _(línea 1061)_
- `ingest_news()` — Ingiere noticias de una entidad AL GRAFO (Phase 1 · M4). Body: {entity_id, query?, limit?, actor?}. _(línea 1082)_
- `sources_list()` — Documentos que respaldan hechos del grafo (Phase 1 · M1). Query: ?kind=primary&min_trust=2&limit=50. Ordenadas por confiabilidad. _(línea 1143)_
- `object_provenance(object_id)` — De dónde salió lo que sabemos de este objeto: las fuentes que lo evidencian y los eventos que las citan (con fecha y confianza). _(línea 1173)_
- `events_create()` — Escritura de bajo nivel. En Fase 2 esto se envuelve con el catálogo de Acciones (validación por tipo, auditoría de actor humano). Por ahora … _(línea 1194)_
- `reconcile_plan()` — Dry-run: ?format=json (default) | md | html · ?lang=es|en · ?fresh=1. No escribe nada. _(línea 1271)_
- `reconcile_apply()` — Body: {actor, confirm_db, include: ['alias','duplicates',…], expect: {cat: n}}. Devuelve run_id. _(línea 1333)_
- `reconcile_rollback()` — Body: {actor, confirm_db, run_id}. Deshace con eventos nuevos. _(línea 1376)_
- `import_files()` — Subida por trozos. Body: {name, sha256 (del contenido entero sin comprimir), chunk, chunks, data (base64 del trozo comprimido con zlib), … _(línea 1559)_
- `import_plan()` — Plan PURO (no escribe): {file_sha | package | records[, updates], approve_categories?, batch?, full?: 0|1, format?: json|md, lang?: es|en, … _(línea 1652)_
- `import_apply()` — Aplica el plan que la persona revisó: {file_sha | package | records, approve_categories?, batch?, confirm_db, expect: {plan_sha}, … _(línea 1676)_
- `import_rollback()` — Deshace una corrida: {run_id, confirm_db}. Decisión ontology.import_rollback; de la más nueva a la más vieja. _(línea 1713)_
- `links_review()` — Cola de revisión de vínculos PROPUESTOS por importancia (ontology/link_review). Solo lectura: confirmar o rechazar = POST … _(línea 1740)_
- `import_runs()` — Corridas aplicadas/deshechas (las más nuevas primero) y cuántos vínculos esperan su contraparte. _(línea 1757)_
- `import_packages()` — Paquetes del repositorio listos para importar (lectura, sin PIN): nombre, fecha, título ES/EN, conteos, origen, resumen del saneador y si … _(línea 1985)_
- `import_package_plan()` — Plan PURO de un paquete del repositorio, SIN PIN (no escribe nada): ?package=&lt;nombre de la lista>. El mismo cálculo y la misma huella … _(línea 2005)_

**Internas** (empiezan con `_`): `_unavailable`, `_body`, `_BadArg`, `_int_arg`, `_bad_arg`, `_gate_violation`, `_ledger_unavailable`, `_principal`, `_require_db`, `_obj_to_dict`, `_mark_genesis`, `_link_to_dict`, `_event_to_dict`, `_known_bad`, `_action_event_to_dict`, `_proposal_to_dict`, `_cycle_bg`, `_try_start_cycle`, `_bulk_import_apply`, `_invest_bg`, `_claim_proposal`, `_cycle_may_auto_apply`, `_proposal_actor_and_id`, `_alert_to_dict`, `_recon_plan`, `_strict_operator`, `_strict_operator_required`, `_str_arg`, `_import_mod`, `_import_file`, `_import_bundle_from_body`, `_import_view_current`, `_import_plan_for`, `_import_plan_summary`, `_import_error`, `_import_packages`, `_pkg_side_json`, `_num_es`, `_import_package_meta`, `_pkg_release`, `_import_package`, `_import_panel_summary`, `_import_runs_by_file`

## Depende de

- [[core.__init__.py]] — importa `GateViolation`, `builder`, `core.gates`, `hot`, `signals`
- [[core.decision_sites.py]] — importa `decision_sites`
- [[core.decisions.py]] — importa `LedgerUnavailable`, `decisions`
- [[core.entities.py]] — importa `UMBRAL_BUSQUEDA`, `resolve`
- [[core.http.py]] — importa `rate_limit`
- [[core.identity.py]] — importa `identity`
- [[core.pin.py]] — importa `operator_strict`, `pin_error`, `require_operator`
- [[core.websearch.py]] — importa `_web_search_available`
- [[ontology.actions.py]] — importa `ActionError`, `execute_action`, `list_actions`
- [[ontology.agents.py]] — importa `AGENTS`, `AUTO_MIN_CONFIDENCE`, `SAFE_AUTO`, `auto_cycle`, `brief_matinal`, `check_alerts`, `run_agents`
- [[ontology.bitemporal.py]] — importa `KnownAtError`, `bitemporal`
- [[ontology.bulk_import.py]] — importa `(dinámico: ontology.bulk_import)`, `import_links_bulk`
- [[ontology.checkpoints.py]] — importa `checkpoints`
- [[ontology.company_import.py]] — importa `company_import`
- [[ontology.db.py]] — importa `ontology_available`, `session_scope`
- [[ontology.import_models.py]] — importa `import_models`
- [[ontology.ingest_news.py]] — importa `ingest_news_for`, `news_for_object`
- [[ontology.link_isolated.py]] — importa `link_isolated`
- [[ontology.link_review.py]] — importa `queue`
- [[ontology.models.py]] — importa `Alert`, `Event`, `LinkRecord`, `ObjectRecord`, `ProposedAction`
- [[ontology.provenance.py]] — importa `SOURCE_TYPE`, `provenance_for_object`, `source_to_dict`
- [[ontology.reconcile.py]] — importa `ReconcileError`, `reconcile`
- [[ontology.service.py]] — importa `OntologyError`, `_parse_dt`, `_utcnow`, `apply_event`, `as_of_graph`, `diff_graph`, `get_object`, `is_genesis` …
- [[ontology.timeline.py]] — importa `entity_timeline`, `global_feed`
- [[ontology.vocabulary.py]] — importa `is_economic`, `object_types`
- [[research.router.py]] — importa `dispatch_event`

## Lo usan

- [[ontology.curation_loop.py]] — lo importa
- [[server.py]] — lo importa

_Además lo importan 9 pruebas (lista abajo)._

## Endpoints que define

| Método | Ruta | Función | Lo llaman |
|---|---|---|---|
| `GET` | `/api/ontology/actions` | `actions_list` | [[engine.app_main.js]], [[engine.importer.js]], 1 prueba |
| `POST` | `/api/ontology/actions/<action_type>` | `actions_execute` | [[engine.importer.js]], [[engine.khipu_lang.js]], [[engine.temporal-graph.js]], 5 pruebas |
| `GET` | `/api/ontology/agents/brief` | `agents_brief` | 2 pruebas |
| `POST` | `/api/ontology/agents/cycle` | `agents_cycle` | [[engine.live.js]], 2 pruebas |
| `POST` | `/api/ontology/agents/investigar` | `agents_investigar` | [[engine.app_main.js]], 2 pruebas |
| `GET` | `/api/ontology/agents/proposals` | `agents_proposals_list` | [[engine.app_main.js]], 2 pruebas |
| `POST` | `/api/ontology/agents/proposals/<proposal_id>/approve` | `agents_proposal_approve` | [[engine.app_main.js]], 3 pruebas |
| `POST` | `/api/ontology/agents/proposals/<proposal_id>/reject` | `agents_proposal_reject` | [[engine.app_main.js]], 2 pruebas |
| `POST` | `/api/ontology/agents/run` | `agents_run` | [[engine.app_main.js]], 2 pruebas |
| `GET` | `/api/ontology/alerts` | `alerts_list` | [[engine.khipu_lang.js]], 4 pruebas |
| `POST` | `/api/ontology/alerts` | `alerts_create` | [[engine.khipu_lang.js]], 4 pruebas |
| `DELETE` | `/api/ontology/alerts/<alert_id>` | `alerts_delete` | [[engine.app_main.js]], 3 pruebas |
| `GET` | `/api/ontology/alerts/check` | `alerts_check` | [[engine.app_main.js]], 3 pruebas |
| `POST` | `/api/ontology/bulk/import` | `bulk_import_route` | 2 pruebas |
| `POST` | `/api/ontology/events` | `events_create` | 3 pruebas |
| `GET` | `/api/ontology/events/<event_id>` | `event_detail` | 1 prueba |
| `GET` | `/api/ontology/feed` | `global_feed_route` | [[engine.app_main.js]], [[engine.brief.js]], [[engine.khipu_lang.js]], 1 prueba |
| `GET` | `/api/ontology/gates` | `gates_status` | — |
| `GET` | `/api/ontology/graph` | `graph` | [[engine.maptime.js]], 3 pruebas |
| `GET` | `/api/ontology/graph/diff` | `graph_diff` | [[engine.khipu_lang.js]], 1 prueba |
| `POST` | `/api/ontology/import/apply` | `import_apply` | [[engine.importer.js]], [[scripts.import_companies.py]], 4 pruebas |
| `POST` | `/api/ontology/import/files` | `import_files` | [[engine.importer.js]], [[scripts.import_companies.py]], 4 pruebas |
| `GET` | `/api/ontology/import/packages` | `import_packages` | [[engine.importer.js]], 2 pruebas |
| `GET` | `/api/ontology/import/packages/plan` | `import_package_plan` | [[engine.importer.js]], 2 pruebas |
| `POST` | `/api/ontology/import/plan` | `import_plan` | [[engine.importer.js]], [[scripts.import_companies.py]], 4 pruebas |
| `POST` | `/api/ontology/import/rollback` | `import_rollback` | [[engine.importer.js]], [[scripts.import_companies.py]], 4 pruebas |
| `GET` | `/api/ontology/import/runs` | `import_runs` | [[engine.importer.js]], [[scripts.import_companies.py]], 3 pruebas |
| `POST` | `/api/ontology/ingest/news` | `ingest_news` | [[engine.app_main.js]], [[engine.temporal-graph.js]], 4 pruebas |
| `GET` | `/api/ontology/isolated` | `isolated_status` | 1 prueba |
| `GET` | `/api/ontology/links/review` | `links_review` | [[engine.importer.js]], 1 prueba |
| `GET` | `/api/ontology/objects` | `objects_list` | [[engine.fincard.js]], 1 prueba |
| `GET` | `/api/ontology/objects/<object_id>` | `objects_get` | [[engine.fincard.js]], [[engine.temporal-graph.js]], 1 prueba |
| `GET` | `/api/ontology/objects/<object_id>/history` | `objects_history` | [[engine.fincard.js]], 1 prueba |
| `GET` | `/api/ontology/objects/<object_id>/links` | `objects_links` | [[engine.fincard.js]] |
| `GET` | `/api/ontology/objects/<object_id>/news` | `object_news` | [[engine.fincard.js]], 1 prueba |
| `GET` | `/api/ontology/objects/<object_id>/provenance` | `object_provenance` | [[engine.fincard.js]], 1 prueba |
| `GET` | `/api/ontology/objects/<object_id>/timeline` | `object_timeline` | [[engine.app_main.js]], [[engine.fincard.js]], [[engine.temporal-graph.js]], 2 pruebas |
| `POST` | `/api/ontology/reconcile/apply` | `reconcile_apply` | [[engine.reconcile.js]], 3 pruebas |
| `GET` | `/api/ontology/reconcile/plan` | `reconcile_plan` | [[engine.reconcile.js]], 3 pruebas |
| `POST` | `/api/ontology/reconcile/rollback` | `reconcile_rollback` | [[engine.reconcile.js]], 3 pruebas |
| `GET` | `/api/ontology/search` | `search_objects` | 1 prueba |
| `GET` | `/api/ontology/sources` | `sources_list` | 1 prueba |
| `GET` | `/api/ontology/status` | `status` | [[engine.temporal-graph.js]], 1 prueba |

Grupos: [[API ontology]]

## Variables de entorno que lee (solo nombres)

- [[ENV RESEARCH_AUTO_EVENTS]]

## Pruebas que lo cubren

- [[tests.test_bitemporal.py]]
- [[tests.test_checkpoints.py]]
- [[tests.test_cierre_defectos.py]]
- [[tests.test_cierre_infra.py]]
- [[tests.test_gates_resulting_state.py]]
- [[tests.test_graph_api.py]]
- [[tests.test_import_lote2_e2e.py]]
- [[tests.test_import_panel.py]]
- [[tests.test_import_panel_browser.py]]
- [[tests.test_import_roundtrip.py]]
- [[tests.test_infra.py]]
- [[tests.test_ingest_news.py]]
- [[tests.test_ledger_callsites_committee.py]]
- [[tests.test_ledger_core.py]]
- [[tests.test_link_isolated.py]]
- [[tests.test_link_review.py]]
- [[tests.test_lotek_fixer.py]]
- [[tests.test_lotel_fixer.py]]
- [[tests.test_maptime_asof.py]]
- [[tests.test_ontology_agents.py]]
- [[tests.test_ontology_alerts.py]]
- [[tests.test_ops_identity.py]]
- [[tests.test_ops_review_steps568.py]]
- [[tests.test_overnight2_sistema_shell.py]]
- [[tests.test_provenance.py]]
- [[tests.test_reconcile.py]]
- [[tests.test_repair_graph.py]]
- [[tests.test_repair_ontology_review.py]]
- [[tests.test_repair_review2.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
