---
tipo: "modulo"
capa: "Ontología y grafo temporal"
ruta: "ontology/db.py"
lenguaje: "python"
lineas: 277
aliases: ["ontology/db.py"]
tags: ["capa/ontologia", "tipo/modulo"]
---

# ontology/db.py

> Módulo · capa [[Capa Ontología y grafo temporal]] · 277 líneas · `ontology/db.py`

## Para qué sirve

conexión a Postgres (fuente única de verdad de la ontología).

## API pública

- `ontology_available()` _(línea 20)_
- `get_session_factory()` _(línea 104)_
- `session_scope()` — Sesión con commit/rollback automático. Uso: with session_scope() as s: ... _(línea 110)_
- `schema_outdated(engine=…)` — ¿Falta alguna de las columnas tardías? Permite detectar una base con el esquema viejo SIN tener que provocar el error en una consulta real. _(línea 158)_
- `init_schema(retries=…, delay=…)` — Crea/actualiza el esquema (idempotente). Se llama al arrancar el server y desde el script de migración. _(línea 181)_

**Internas** (empiezan con `_`): `_normalize_url`, `_env_int`, `_engine_kwargs`, `_get_engine`

## Depende de

- [[brokerage.models.py]] — importa `(dinámico: brokerage.models)`
- [[core.__init__.py]] — importa `signals`
- [[core.comms.py]] — importa `(dinámico: core.comms)`
- [[core.governance.py]] — importa `governance`
- [[core.ledger_ddl.py]] — importa `ledger_ddl`
- [[core.ops_check.py]] — importa `(dinámico: core.ops_check)`
- [[mcp_server.models.py]] — importa `(dinámico: mcp_server.models)`
- [[ontology.checkpoints.py]] — importa `(dinámico: ontology.checkpoints)`
- [[ontology.import_models.py]] — importa `(dinámico: ontology.import_models)`
- [[ontology.models.py]] — importa `Base`
- [[research.models.py]] — importa `research.models`

## Lo usan

- [[brokerage.api.py]] — lo importa
- [[brokerage.service.py]] — lo importa
- [[brokerage.sleeves.py]] — lo importa
- [[core.agents_api.py]] — lo importa
- [[core.ai_calls.py]] — lo importa
- [[core.ai_usage.py]] — lo importa
- [[core.comms.py]] — lo importa
- [[core.comms_api.py]] — lo importa
- [[core.connectors_api.py]] — lo importa
- [[core.decide.py]] — lo importa
- [[core.decision_sites.py]] — lo importa
- [[core.decisions.py]] — lo importa
- [[core.geosit.py]] — lo importa
- [[core.governance.py]] — lo importa
- [[core.governance_api.py]] — lo importa
- [[core.governance_flow.py]] — lo importa
- [[core.khipu_chat.py]] — lo importa
- [[core.ledger.py]] — lo importa
- [[core.ledger_api.py]] — lo importa
- [[core.ledger_guard.py]] — lo importa
- [[core.live_caps.py]] — lo importa
- [[core.ops_check.py]] — lo importa
- [[core.portfolio_advisor.py]] — lo importa
- [[core.portfolio_ai.py]] — lo importa
- [[core.portfolio_reports_api.py]] — lo importa
- [[core.prices_store.py]] — lo importa
- [[core.replay.py]] — lo importa
- [[core.retention.py]] — lo importa
- [[core.sleeve_agents.py]] — lo importa
- [[core.trading_agent.py]] — lo importa
- [[core.voice_api.py]] — lo importa
- [[matrix.api.py]] — lo importa
- [[mcp_server.api.py]] — lo importa
- [[mcp_server.auth.py]] — lo importa
- [[mcp_server.oauth.py]] — lo importa
- [[mcp_server.tools.py]] — lo importa
- [[ontology.api.py]] — lo importa
- [[ontology.checkpoints.py]] — lo importa
- [[ontology.company_import.py]] — lo importa
- [[ontology.curation_loop.py]] — lo importa
- [[ontology.import_models.py]] — lo importa
- [[ontology.link_isolated.py]] — lo importa
- [[ontology.reconcile.py]] — lo importa
- [[research.api.py]] — lo importa
- [[research.auto_events.py]] — lo importa
- [[research.committee_api.py]] — lo importa
- [[research.health.py]] — lo importa
- [[research.runner.py]] — lo importa
- [[scripts.audit_graph.py]] — lo importa
- [[scripts.build_graph_review.py]] — lo importa
- [[scripts.calibrate_kernel.py]] — lo importa
- [[scripts.import_companies.py]] — lo importa
- [[scripts.migrate_v0_to_ontology.py]] — lo importa
- [[scripts.reconcile_v0_to_ontology.py]] — lo importa
- [[server.py]] — lo importa
- [[core.ledger_guard.py]] — lo nombra por su ruta
- herramienta MCP `cancel_order` → [[API herramientas MCP]]
- herramienta MCP `get_account` → [[API herramientas MCP]]
- herramienta MCP `get_claim_evidence` → [[API herramientas MCP]]
- herramienta MCP `get_committee_memo` → [[API herramientas MCP]]
- herramienta MCP `get_company` → [[API herramientas MCP]]
- herramienta MCP `get_conclusions_board` → [[API herramientas MCP]]
- herramienta MCP `get_ontology_object` → [[API herramientas MCP]]
- herramienta MCP `get_order_status` → [[API herramientas MCP]]
- herramienta MCP `get_positions` → [[API herramientas MCP]]
- herramienta MCP `get_research` → [[API herramientas MCP]]
- herramienta MCP `get_research_job` → [[API herramientas MCP]]
- herramienta MCP `get_track_record` → [[API herramientas MCP]]
- herramienta MCP `list_orders` → [[API herramientas MCP]]
- herramienta MCP `preview_order` → [[API herramientas MCP]]
- herramienta MCP `run_committee` → [[API herramientas MCP]]
- herramienta MCP `run_research` → [[API herramientas MCP]]
- herramienta MCP `submit_order` → [[API herramientas MCP]]

_Además lo importan 106 pruebas (lista abajo)._

## Variables de entorno que lee (solo nombres)

- [[ENV DATABASE_URL]]
- [[ENV DB_CONNECT_TIMEOUT_S]]
- [[ENV DB_MAX_OVERFLOW]]
- [[ENV DB_POOL_SIZE]]
- [[ENV DB_POOL_TIMEOUT_S]]
- [[ENV DB_STATEMENT_TIMEOUT_MS]]

## Pruebas que lo cubren

- [[tests.test_agent_dudosos.py]]
- [[tests.test_agent_resume_paper.py]]
- [[tests.test_ai_calls.py]]
- [[tests.test_ai_usage.py]]
- [[tests.test_ai_usage_cache.py]]
- [[tests.test_ask_agent.py]]
- [[tests.test_bitemporal.py]]
- [[tests.test_bitemporal_review.py]]
- [[tests.test_brokerage.py]]
- [[tests.test_catalog_api.py]]
- [[tests.test_catalog_api_pg.py]]
- [[tests.test_catalog_fix_symbols.py]]
- [[tests.test_checkpoints.py]]
- [[tests.test_cierre_defectos.py]]
- [[tests.test_cierre_infra.py]]
- [[tests.test_cleanup_server.py]]
- [[tests.test_committee_os_narr.py]]
- [[tests.test_comms.py]]
- [[tests.test_connectors.py]]
- [[tests.test_gates_resulting_state.py]]
- [[tests.test_genui_k_server.py]]
- [[tests.test_genui_ledger.py]]
- [[tests.test_governance.py]]
- [[tests.test_governance_activation.py]]
- [[tests.test_governance_flow.py]]
- [[tests.test_graph_api.py]]
- [[tests.test_hot_contract.py]]
- [[tests.test_hot_invalidation.py]]
- [[tests.test_hot_review_fixes.py]]
- [[tests.test_hot_views_parity.py]]
- [[tests.test_import_adapter.py]]
- [[tests.test_import_fast_path.py]]
- [[tests.test_import_lote2.py]]
- [[tests.test_import_lote2_e2e.py]]
- [[tests.test_import_panel.py]]
- [[tests.test_import_roundtrip.py]]
- [[tests.test_infra.py]]
- [[tests.test_ingest_news.py]]
- [[tests.test_instruments.py]]
- [[tests.test_jev_router.py]]
- [[tests.test_kernel_reference_figures.py]]
- [[tests.test_khipus_os_fixes_server.py]]
- [[tests.test_khipus_os_server.py]]
- [[tests.test_ledger_anchor.py]]
- [[tests.test_ledger_callsites.py]]
- [[tests.test_ledger_callsites_chat.py]]
- [[tests.test_ledger_callsites_committee.py]]
- [[tests.test_ledger_chain.py]]
- [[tests.test_ledger_core.py]]
- [[tests.test_ledger_guard.py]]
- [[tests.test_ledger_privacy.py]]
- [[tests.test_ledger_review_fixes.py]]
- [[tests.test_link_isolated.py]]
- [[tests.test_link_review.py]]
- [[tests.test_live_universe_db.py]]
- [[tests.test_lotej_review_fixes.py]]
- [[tests.test_lotek_fixer.py]]
- [[tests.test_lotel_fixer.py]]
- [[tests.test_maptime_asof.py]]
- [[tests.test_matrix.py]]
- [[tests.test_mcp.py]]
- [[tests.test_news_facts.py]]
- [[tests.test_no_client_engine.py]]
- [[tests.test_ontology.py]]
- [[tests.test_ontology_actions.py]]
- [[tests.test_ontology_agents.py]]
- [[tests.test_ontology_alerts.py]]
- [[tests.test_ops_events_append_only.py]]
- [[tests.test_ops_graph_version.py]]
- [[tests.test_ops_identity.py]]
- [[tests.test_ops_link_status_event.py]]
- [[tests.test_ops_review_steps568.py]]
- [[tests.test_ops_single_source.py]]
- [[tests.test_order_single_path.py]]
- [[tests.test_overnight3_diag_bilingual.py]]
- [[tests.test_overnight_ai_routing.py]]
- [[tests.test_overnight_voice_server.py]]
- [[tests.test_phase3.py]]
- [[tests.test_portfolio_persist.py]]
- [[tests.test_portfolio_reports.py]]
- [[tests.test_prices_eod.py]]
- [[tests.test_provenance.py]]
- [[tests.test_reconcile.py]]
- [[tests.test_repair_committee.py]]
- [[tests.test_repair_graph.py]]
- [[tests.test_repair_ontology.py]]
- [[tests.test_repair_ontology_review.py]]
- [[tests.test_repair_ops.py]]
- [[tests.test_repair_research.py]]
- [[tests.test_repair_review2.py]]
- [[tests.test_replay_determinism.py]]
- [[tests.test_research.py]]
- [[tests.test_resolve_ids.py]]
- [[tests.test_retention_purge.py]]
- [[tests.test_review_batch_g.py]]
- [[tests.test_review_infra_c.py]]
- [[tests.test_review_lists.py]]
- [[tests.test_risk_on_history.py]]
- [[tests.test_rutas_acceso_decision.py]]
- [[tests.test_scale_hot_paging.py]]
- [[tests.test_scale_hot_rebuild.py]]
- [[tests.test_scale_search_d1d2.py]]
- [[tests.test_scale_tensor_5k.py]]
- [[tests.test_scale_tensor_derived.py]]
- [[tests.test_scenario_pnl.py]]
- [[tests.test_scenario_pnl_browser.py]]
- [[tests.test_security.py]]
- [[tests.test_sleeve_agents.py]]
- [[tests.test_tensor_autolink.py]]
- [[tests.test_trading_agent_ledger.py]]
- [[tests.test_voice_agent_split.py]]
