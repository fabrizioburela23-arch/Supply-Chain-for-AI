---
tipo: "modulo"
capa: "Infraestructura"
ruta: "core/comms_api.py"
lenguaje: "python"
lineas: 157
aliases: ["core/comms_api.py"]
tags: ["capa/infraestructura", "tipo/modulo"]
---

# core/comms_api.py

> Módulo · capa [[Capa Infraestructura]] · 157 líneas · `core/comms_api.py`

## Para qué sirve

/api/comms/\* : la ventana 📣 Comunicados (engine/comms.js). Lógica en core/comms.py.

## API pública

- `overview()` _(línea 70)_
- `save_list()` _(línea 80)_
- `delete_list(list_id)` _(línea 90)_
- `save_program()` _(línea 99)_
- `delete_program(program_id)` _(línea 109)_
- `run_program(program_id)` _(línea 118)_
- `send()` _(línea 137)_

**Internas** (empiezan con `_`): `_owner`, `_body`, `_db`, `_guard`, `_run`

## Depende de

- [[core.comms.py]] — importa `comms`
- [[core.connectors.py]] — importa `connectors`
- [[core.http.py]] — importa `rate_limit`
- [[core.pin.py]] — importa `pin_error`
- [[ontology.db.py]] — importa `ontology_available`, `session_scope`

## Lo usan

- [[server.py]] — lo importa

_Además lo importan 1 pruebas (lista abajo)._

## Endpoints que define

| Método | Ruta | Función | Lo llaman |
|---|---|---|---|
| `POST` | `/api/comms/lists` | `save_list` | [[engine.comms.js]], 1 prueba |
| `POST` | `/api/comms/lists/<list_id>/delete` | `delete_list` | [[engine.comms.js]] |
| `POST` | `/api/comms/programs` | `save_program` | [[engine.comms.js]] |
| `POST` | `/api/comms/programs/<program_id>/delete` | `delete_program` | [[engine.comms.js]] |
| `POST` | `/api/comms/programs/<program_id>/run` | `run_program` | [[engine.comms.js]] |
| `POST` | `/api/comms/send` | `send` | — |

Grupos: [[API comms]]

## Pruebas que lo cubren

- [[tests.test_comms.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
