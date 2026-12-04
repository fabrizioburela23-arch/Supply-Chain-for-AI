---
tipo: "modulo"
capa: "Chat y agentes"
ruta: "core/khipu_chat.py"
lenguaje: "python"
lineas: 4299
aliases: ["core/khipu_chat.py"]
tags: ["capa/chat-agentes", "tipo/modulo"]
---

# core/khipu_chat.py

> Módulo · capa [[Capa Chat y agentes]] · 4.299 líneas · `core/khipu_chat.py`

## Para qué sirve

EL cerebro conversacional de Khipu (texto).

## API pública

- `tool_agent(name, args=…)` — Herramienta (+ sus argumentos) → id de la mascota que la "hace". _(línea 116)_
- `valid_req_id(x)` _(línea 140)_
- `progress_begin(req_id, ui=…, owner=…)` — `ui` = {'send': bool, 'lang'} (de _prog_ui_cfg) si esta respuesta arma bloques PROVISIONALES (F3). `owner`: huella del navegador … _(línea 176)_
- `progress_phase(req_id, phase)` _(línea 198)_
- `progress_add(req_id, tool, args=…, state=…)` — Registra una consulta → índice (para actualizar su estado) o None. _(línea 208)_
- `progress_set(req_id, idx, state)` _(línea 221)_
- `progress_ui(req_id, blocks, as_of=…)` — Publica bloques provisionales YA validados (mismos constructores, procedencia y esquema que el sobre final). Solo lo que cambió recibe un … _(línea 253)_
- `progress_end(req_id)` _(línea 296)_
- `progress_get(req_id, since=…, owner=…)` — Estado del progreso. Con bloques provisionales (GENUI=on + context.genui=1) añade `seq` y `ui`: un sobre kblocks/1 `state: partial` SOLO … _(línea 322)_
- clase `ChatValidationError` _(línea 365)_
- clase `ToolFailure` — Error de una herramienta propia (se le devuelve al modelo como texto). _(línea 371)_
- `tool_catalog()` — [(nombre, firma, descripción)] de las herramientas DISPONIBLES ahora. _(línea 502)_
- `x_get_news(company, limit=…)` _(línea 535)_
- `x_ask_agent(seat, question, company, lang=…)` _(línea 585)_
- `x_scenario_exposure(scenario, positions=…)` _(línea 625)_
- `x_plan_portfolio(positions=…, risk=…, lang=…)` _(línea 722)_
- `x_market_movers(direction=…, limit=…, sector=…)` _(línea 743)_
- `x_rank_companies(by=…, sector=…, country=…, listed_only=…, limit=…)` _(línea 782)_
- `x_screen_stocks(by=…, sector=…, country=…, limit=…)` _(línea 842)_
- `x_get_space_summary()` _(línea 930)_
- `x_web_search(query)` _(línea 973)_
- `x_read_url(url)` _(línea 1004)_
- `tool_names()` _(línea 1022)_
- `x_apps_search(query, app=…, apps_user=…)` _(línea 1071)_
- `x_apps_run(tool, arguments=…, summary=…, apps_user=…)` _(línea 1108)_
- `x_email_report(to=…, subject=…, note=…, apps_user=…)` _(línea 1134)_
- `x_send_to_list(list, subject=…, note=…, apps_user=…)` _(línea 1154)_
- `execute_tool(name, args, app=…, lang=…)` — → (ok, result_dict). Nunca lanza. `lang` = idioma de la petición: se pasa a las herramientas que redactan en un idioma (ask_agent), por … _(línea 1178)_
- `resolve_node(x)` — id/ticker/nombre → id canónico del grafo, o None. _(línea 1245)_
- `validate_actions(raw)` _(línea 1262)_
- `validate_request(body)` _(línea 1355)_
- `build_system(lang, mode=…, agents_enabled=…)` — mode: 'simple' | 'pro' | None (llamadas internas: sin regla de modo). agents_enabled: ids de mascotas activas (None = todas). Ambos vienen … _(línea 1553)_
- `is_ready_marker(ans)` — True si el modelo rápido solo avisó que juntó los datos (ruta de análisis, L4-07) en vez de redactar. _(línea 1741)_
- `build_prompt(message, history, lang, context, scratch, rounds_left, force_final, feedback=…, live=…)` — Orden (2026-10-04): contexto → historial → resultados → PREGUNTA ACTUAL al FINAL → formato. Los modelos pesan el final del prompt: antes la … _(línea 1845)_
- clase `StepParseError` _(línea 1938)_
- `parse_step(text)` — → ('final', {'answer','actions'}) | ('tools', [{'tool','args'}]). Lanza StepParseError. _(línea 1979)_
- `truncated(text)` — ¿La respuesta quedó cortada? (negritas sin cerrar, paréntesis abiertos o termina a mitad de palabra sin puntuación). _(línea 2028)_
- `leaked(text)` — ¿El texto trae restos del protocolo o del "pensamiento en voz alta" del modelo? _(línea 2043)_
- `synthesize(message, history, lang, context, scratch, timeout, tier=…)` — El AGENTE redacta la respuesta final en prosa a partir de lo consultado (cuando el paso con protocolo JSON falló o se acabó el tiempo de … _(línea 2068)_
- `company_summary(c, lang)` _(línea 2130)_
- `fallback_answer(message, lang, reason, results, deadline, app=…, req_id=…)` — Respuesta SIN IA con datos reales. → (answer, actions, extra_results). _(línea 2193)_
- `strip_tool_names(text, facts=…, lang=…)` — Quita de la respuesta todo nombre interno de herramienta y pone en su lugar la fuente humana: la del hecho [F#] que esa herramienta aportó … _(línea 2381)_
- `chat_entities(message, calls, context=…, limit=…)` — [{id, label}] — empresas DETECTADAS en la pregunta (primero, en orden) y las que consultaron las herramientas. Ids canónicos del grafo … _(línea 3095)_
- `chat_cards(calls, entities)` — {company?, committee?} de la empresa PRINCIPAL (la 1.ª detectada) con los resultados ya obtenidos. _(línea 3177)_
- `agents_used(calls, message, context=…, entities=…)` — [{agent, tools, ok, note_es, note_en, source, as_of}] en el orden de las mascotas. La nota se arma SOLO con valores de los resultados (sin … _(línea 3193)_
- `enrich_answer(message, calls, context=…, req_id=…)` — Campos que Khipus OS SUMA a la respuesta (nunca reemplaza ninguno). _(línea 3270)_
- `client_deadline(v)` — `deadline_s` del cuerpo → segundos acotados [15, 120] o None (sin plazo propio = el de siempre). _(línea 3328)_
- `run_chat(message, history=…, lang=…, context=…, app=…, budget_s=…, max_steps=…, req_id=…, deadline_s=…)` — PORTERO (Jev, core/decide.py): decide en paralelo qué necesita la pregunta. En SOMBRA solo se compara con lo que el chat hizo; con … _(línea 3339)_
- `ledger_answer(dec_id, principal, message, lang, out, ai_ids, ui=…)` — Ficha `chat.answer` (async, §2.5): hechos [F#] con fuente y as_of, fuentes con su as_of, agentes, herramientas (nombre, ok, ms y la HUELLA … _(línea 3715)_
- `chat_endpoint()` _(línea 4245)_
- `a2ui_catalog_endpoint()` — El catálogo A2UI v1.0 de Khipus (básico + KhipusBlock): lo leen las apps socias para saber qué pintamos. _(línea 4268)_
- `chat_progress_endpoint(req_id)` — Qué agentes están trabajando en la pregunta `req_id` → {req_id, done, elapsed_ms, phase, seq, agents:[{agent, tool, state: … _(línea 4276)_
- `tools_endpoint()` _(línea 4294)_

**Internas** (empiezan con `_`): `_ai_interactive`, `_submit_ai`, `_prog_purge_locked`, `_owner_tag`, `_prog_bump`, `_ui_key`, `_ui_sig`, `_progress_from_future`, `_since`, `_now_iso`, `_extra`, `_mcp`, `_principal`, `_pf_name`, `_server_args`, `_ref_block`, `_schema_sig`, `_clip`, `_snapshot`, `_node_label`, `_research_session`, `_scenario_portfolio`, `_tavily_on`, `_web_available`, `_web_read_available`, `_board_memo_flags`, `_apps_available`, `_guess_lang`, `_agents_rule`, `_balance_edges`, `_compact_for_chat`, `_fmt_result`, `_cache_key`, `_facts_book`, `_trim_scratch`, `_fact_prefix`, `_args_summary`, `_json_objects`, `_prose_answer`, `_num`, `_entities_in`, `_friendly_source`, `_collect_sources`, `_src_name`, `_human_source`, `_tool_name_rx`, `_dedupe_parens`, `_fmt_num`, `_pct`, `_usd_b`, `_price`, `_quote`, `_decision_labels`, `_risk_sources`, `_iso_time`, `_session_live`, `_chg_label`, `_price_time`, `_note_company`, `_note_structure` y 45 más

## Depende de

- [[core.__init__.py]] — importa `KHIPUS_CATALOG`, `_ticker_map`, `a2ui`, `card`, `clean_prefs`, `genui`, `hot`, `i18n` …
- [[core.agents_registry.py]] — importa `AGENT_IDS`, `AGENT_LABEL`, `SEAT_AGENT`, `TOOL_AGENT`
- [[core.ai.py]] — importa `ai`, `claude_web`, `claude_web_available`
- [[core.ai_calls.py]] — importa `ai_calls`
- [[core.ai_usage.py]] — importa `ai_usage`
- [[core.comms.py]] — importa `comms`
- [[core.config.py]] — importa `FINNHUB`, `TAVILY_KEY`
- [[core.connectors.py]] — importa `connectors`, `user_id`
- [[core.context_engine.py]] — importa `FactBook`, `canon`, `detect`, `pack_supply_chain`, `result_source`
- [[core.decide.py]] — importa `decide`
- [[core.decisions.py]] — importa `decisions`
- [[core.entities.py]] — importa `resolve`
- [[core.http.py]] — importa `_safe_get`, `_safe_ticker`, `rate_limit`
- [[core.identity.py]] — importa `identity`
- [[core.live_caps.py]] — importa `get_caps`
- [[core.live_facts.py]] — importa `live_facts_block`
- [[core.live_fundamentals.py]] — importa `live_fundamentals`
- [[core.model_router.py]] — importa `model_router`
- [[core.portfolio_advisor.py]] — importa `portfolio_advisor`
- [[core.scenario_engine.py]] — importa `scenario_engine`
- [[core.semantic.py]] — importa `semantic`
- [[core.space.py]] — importa `space`
- [[core.websearch.py]] — importa `_web_search_available`, `web_search`
- [[core.world.py]] — importa `client_nrs`
- [[mcp_server.auth.py]] — importa `Principal`
- [[mcp_server.contract.py]] — importa `contract`
- [[mcp_server.tools.py]] — importa `(dinámico: mcp_server.tools)`, `tools`
- [[ontology.db.py]] — importa `ontology_available`, `session_scope`
- [[research.ask_agent.py]] — importa `ask_agent`, `seat_from_words`
- [[research.committee.py]] — importa `DECISION_LABEL`, `_ttl_hours`, `committee`
- [[research.errors.py]] — importa `friendly`
- [[server.py]] — importa `(dinámico: server)`

## Lo usan

- [[core.agents_api.py]] — lo importa
- [[core.comms.py]] — lo importa
- [[core.portfolio_reports_api.py]] — lo importa
- [[research.committee_api.py]] — lo importa
- [[server.py]] — lo importa

_Además lo importan 48 pruebas (lista abajo)._

## Endpoints que define

| Método | Ruta | Función | Lo llaman |
|---|---|---|---|
| `GET` | `/api/khipu/a2ui/catalog.json` | `a2ui_catalog_endpoint` | 1 prueba |
| `POST` | `/api/khipu/chat` | `chat_endpoint` | [[core.ai_usage.py]], [[engine.khipu_chat.js]], [[scripts.eval_chat.py]], 7 pruebas |
| `GET` | `/api/khipu/chat/progress/<req_id>` | `chat_progress_endpoint` | [[engine.khipu_chat.js]], 3 pruebas |
| `GET` | `/api/khipu/tools` | `tools_endpoint` | 1 prueba |

Grupos: [[API khipu]]

## Variables de entorno que lee (solo nombres)

- [[ENV KHIPU_RECO_NET]]

## Pruebas que lo cubren

- [[tests.test_a2ui.py]]
- [[tests.test_agents_registry.py]]
- [[tests.test_ai_gemini_fast.py]]
- [[tests.test_ask_agent.py]]
- [[tests.test_chat_portfolio_agent.py]]
- [[tests.test_chat_portfolio_source_news.py]]
- [[tests.test_chat_recommendation.py]]
- [[tests.test_cleanup_server.py]]
- [[tests.test_committee_os_narr.py]]
- [[tests.test_comms.py]]
- [[tests.test_connectors.py]]
- [[tests.test_context_engine.py]]
- [[tests.test_decide.py]]
- [[tests.test_docs_facts.py]]
- [[tests.test_eval_chat.py]]
- [[tests.test_genui_contract.py]]
- [[tests.test_genui_f3_browser.py]]
- [[tests.test_genui_f3_client_static.py]]
- [[tests.test_genui_f3_server.py]]
- [[tests.test_genui_k_server.py]]
- [[tests.test_genui_ledger.py]]
- [[tests.test_genui_plan.py]]
- [[tests.test_genui_review_fixes.py]]
- [[tests.test_hot_views_parity.py]]
- [[tests.test_ia_concreta_plan.py]]
- [[tests.test_jev_router.py]]
- [[tests.test_khipu_chat.py]]
- [[tests.test_khipus_os_chat.py]]
- [[tests.test_khipus_os_fixes_server.py]]
- [[tests.test_khipus_os_server.py]]
- [[tests.test_ledger_callsites_chat.py]]
- [[tests.test_ledger_privacy.py]]
- [[tests.test_lotej_review_fixes.py]]
- [[tests.test_lotek_fixer.py]]
- [[tests.test_mcp_contract.py]]
- [[tests.test_model_router.py]]
- [[tests.test_one_portfolio_store.py]]
- [[tests.test_ops_review_steps568.py]]
- [[tests.test_overnight_ai_routing.py]]
- [[tests.test_overnight_fixes_review.py]]
- [[tests.test_price_sim.py]]
- [[tests.test_repair_graph.py]]
- [[tests.test_repair_research.py]]
- [[tests.test_repair_review2.py]]
- [[tests.test_scenario_capital.py]]
- [[tests.test_screen_stocks.py]]
- [[tests.test_ui_prefs.py]]
- [[tests.test_voice_os_client.py]]
- [[tests.test_web_read.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
- [[Sesión 2026-10-14 (c) — LOTE K - IMPORTADOR DE EMPRESAS, PAÍSES ISO-2, CATEGORÍAS, CHAT]]
- [[Sesión 2026-10-11 (b) — LIMPIEZA QUE NO QUEDEN COSAS SUELTAS (sw v254)]]
- [[Sesión 2026-10-06 (iii) — HABILIDADES PROPIAS DE CADA AGENTE (sw v247)]]
- [[Sesión 2026-10-04 (g) — KHIPU COMO ASISTENTE - ANALISTAS EN EL CHAT, PROMPT, MEMORIA]]
- [[Sesión 2026-10-03 (e) — RESPUESTAS CORTADAS + HERRAMIENTA DE ESCENARIOS EN EL CHAT]]
- [[Sesión 2026-10-03 (d) — KHIPU YA NO FILTRA SU BORRADOR EL AGENTE REDACTA SIEMPRE]]
- [[Sesión 2026-09-30 al 10-02 — MONITORES, RIESGO FÁCIL, ASISTENTE, CEREBRO DE KHIPU]]
