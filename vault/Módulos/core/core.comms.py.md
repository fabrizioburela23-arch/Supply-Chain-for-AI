---
tipo: "modulo"
capa: "Infraestructura"
ruta: "core/comms.py"
lenguaje: "python"
lineas: 370
aliases: ["core/comms.py"]
tags: ["capa/infraestructura", "tipo/modulo"]
---

# core/comms.py

> Módulo · capa [[Capa Infraestructura]] · 370 líneas · `core/comms.py`

## Para qué sirve

📣 COMUNICADOS: Khipus como medio de comunicación con tus inversionistas (2026-12-04, pedido de Fabrizio: «a cada persona que pone dinero mandarle un email cada que yo diga, o programarle a un agente para mandarles»).

## API pública

- clase `CommList` _(línea 49)_
- clase `CommProgram` _(línea 60)_
- clase `CommsError` _(línea 77)_
- `clean_members(raw)` — Texto («Ana Pérez, ana@x.com» por línea) o lista de {name,email} → [{name,email}] sin repetidos (máx. 200). _(línea 84)_
- `list_view(lst)` _(línea 111)_
- `program_view(p)` _(línea 116)_
- `save_list(session, owner, name, members, consent, list_id=…)` _(línea 128)_
- `delete_list(session, owner, list_id)` _(línea 155)_
- `lists_of(session, owner)` _(línea 168)_
- `find_list(session, owner, name_or_id)` _(línea 174)_
- `next_run(weekday, hour_utc, after=…)` _(línea 186)_
- `save_program(session, owner, data, program_id=…)` _(línea 196)_
- `delete_program(session, owner, program_id)` _(línea 228)_
- `programs_of(session, owner)` _(línea 237)_
- `daily_max()` _(línea 244)_
- `send_report_to_list(session, owner, lst, report, subject=…, note=…, http=…, who=…)` — El informe en PDF, por el Gmail del dueño, a la lista en copia oculta. Deja la decisión ANTES de enviar. _(línea 260)_
- `propose_list_send(owner, lst, report, subject=…, note=…)` _(línea 279)_
- `ask_khipu(question, lang, owner)` _(línea 299)_
- `run_program(session, p, http=…, ask=…)` — Una vuelta de un programa. Nunca lanza: deja el resultado en last_result y programa la siguiente. _(línea 307)_
- `run_due(now=…, ask=…, http=…)` _(línea 332)_
- `enabled()` _(línea 348)_
- `start(app=…)` — Hilo del agente de comunicados (cada 5 min mira qué programas tocan). Idempotente. _(línea 354)_

**Internas** (empiezan con `_`): `_uuid`, `_now`, `_decision`, `_take_quota`

## Depende de

- [[core.connectors.py]] — importa `connectors`
- [[core.decision_sites.py]] — importa `decision_sites`
- [[core.khipu_chat.py]] — importa `khipu_chat`
- [[ontology.db.py]] — importa `ontology_available`, `session_scope`
- [[ontology.models.py]] — importa `Base`

## Lo usan

- [[core.comms_api.py]] — lo importa
- [[core.connectors_api.py]] — lo importa
- [[core.khipu_chat.py]] — lo importa
- [[ontology.db.py]] — lo importa
- [[server.py]] — lo importa

_Además lo importan 1 pruebas (lista abajo)._

## Variables de entorno que lee (solo nombres)

- [[ENV COMMS_AGENT]]
- [[ENV COMMS_DAILY_MAX]]
- [[ENV KHIPU_SCHEDULER]]

## Pruebas que lo cubren

- [[tests.test_comms.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
