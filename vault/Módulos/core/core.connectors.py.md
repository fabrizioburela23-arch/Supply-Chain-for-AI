---
tipo: "modulo"
capa: "Infraestructura"
ruta: "core/connectors.py"
lenguaje: "python"
lineas: 425
aliases: ["core/connectors.py"]
tags: ["capa/infraestructura", "tipo/modulo"]
---

# core/connectors.py

> Módulo · capa [[Capa Infraestructura]] · 425 líneas · `core/connectors.py`

## Para qué sirve

🧩 CONECTORES: Khipus usa tus apps (Gmail, Sheets, Slack, Notion, Calendar…) por UNA sola puerta, Composio (2026-11-26, pedido de Fabrizio: «algo que se conecte a todo, sin un MCP por cada cosa»).

## API pública

- `api_key()` _(línea 47)_
- `enabled()` _(línea 51)_
- `base()` _(línea 55)_
- `user_id(owner_key_or_hash)` — La persona en Composio: huella estable y opaca de la llave del navegador (nunca la llave). _(línea 59)_
- clase `ConnectorError` _(línea 67)_
- `is_write(slug, description=…)` — ¿La acción CAMBIA algo fuera de Khipus? Ante la duda, sí (pedir confirmación nunca hace daño). _(línea 94)_
- `to_english(q)` _(línea 137)_
- `search_tools(query, app=…, limit=…, http=…, apps=…)` — Acciones para la tarea. 1) búsqueda de Composio con la consulta en inglés; 2) si no hay nada, la lista de la app (o de las apps conectadas) … _(línea 159)_
- `compact(v, depth=…)` _(línea 202)_
- `connections(uid, http=…)` — {app: status} de las apps que esta persona conectó. _(línea 214)_
- `connect_link(uid, app, callback_url=…, http=…)` _(línea 246)_
- `execute(uid, slug, arguments, http=…)` _(línea 260)_
- `propose(uid, slug, app, arguments, summary)` _(línea 280)_
- `pending(uid)` _(línea 292)_
- `take(uid, pid)` — Saca la pendiente (una sola vez) si es de esta persona. _(línea 300)_
- `drop(uid, pid)` _(línea 310)_
- `status()` _(línea 314)_
- `remember_report(uid, env, question, lang=…, answer=…)` _(línea 329)_
- `last_report(uid)` _(línea 340)_
- `valid_email(s)` _(línea 348)_
- `propose_report(uid, report, to=…, subject=…, note=…)` — Pendiente de «enviar este informe por correo». `report` = {env, question, lang, answer}. _(línea 353)_
- `account_id(uid, app, http=…)` _(línea 370)_
- `proxy(uid, app, endpoint, method=…, body=…, http=…)` _(línea 379)_
- `build_mime(to, subject, text, pdf_bytes, filename)` _(línea 389)_
- `send_report(uid, pending_item, http=…)` — Arma el PDF y lo manda por el Gmail de la persona. → {'ok', 'to', 'message_id'} _(línea 404)_

**Internas** (empiezan con `_`): `_req`, `_clip`, `_params_summary`, `_item`, `_score`, `_auth_config`, `_gc`

## Depende de

- [[core.report_pdf.py]] — importa `build_pdf`

## Lo usan

- [[core.connectors_api.py]] — lo importa
- [[core.khipu_chat.py]] — lo importa

_Además lo importan 1 pruebas (lista abajo)._

## Variables de entorno que lee (solo nombres)

- [[ENV COMPOSIO_API_KEY]]
- [[ENV COMPOSIO_BASE]]
- [[ENV COMPOSIO_ENABLED]]
- [[ENV COMPOSIO_KEY]]

## Pruebas que lo cubren

- [[tests.test_connectors.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
