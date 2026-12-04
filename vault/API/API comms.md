---
tipo: "api"
capa: "Infraestructura"
rutas: 6
tags: ["capa/infraestructura", "tipo/api"]
---

# API comms

> 6 rutas · definidas en [[core.comms_api.py]] · prefijo `/api/comms`

Cómo seguir el camino: **pantalla (JS) → ruta → módulo que responde**.

| Método | Ruta | Función | Módulo | Lo llaman |
|---|---|---|---|---|
| `POST` | `/api/comms/lists` | `save_list` | [[core.comms_api.py]] | [[engine.comms.js]], 1 prueba |
| `POST` | `/api/comms/lists/<list_id>/delete` | `delete_list` | [[core.comms_api.py]] | [[engine.comms.js]] |
| `POST` | `/api/comms/programs` | `save_program` | [[core.comms_api.py]] | [[engine.comms.js]] |
| `POST` | `/api/comms/programs/<program_id>/delete` | `delete_program` | [[core.comms_api.py]] | [[engine.comms.js]] |
| `POST` | `/api/comms/programs/<program_id>/run` | `run_program` | [[core.comms_api.py]] | [[engine.comms.js]] |
| `POST` | `/api/comms/send` | `send` | [[core.comms_api.py]] | — |
