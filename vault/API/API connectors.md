---
tipo: "api"
capa: "Infraestructura"
rutas: 6
tags: ["capa/infraestructura", "tipo/api"]
---

# API connectors

> 6 rutas · definidas en [[core.connectors_api.py]] · prefijo `/api/connectors`

Cómo seguir el camino: **pantalla (JS) → ruta → módulo que responde**.

| Método | Ruta | Función | Módulo | Lo llaman |
|---|---|---|---|---|
| `POST` | `/api/connectors/confirm` | `confirm` | [[core.connectors_api.py]] | [[engine.connectors.js]], 2 pruebas |
| `POST` | `/api/connectors/discard` | `discard` | [[core.connectors_api.py]] | [[engine.connectors.js]], 1 prueba |
| `POST` | `/api/connectors/link` | `link` | [[core.connectors_api.py]] | [[engine.connectors.js]] |
| `GET` | `/api/connectors/pending` | `pending_list` | [[core.connectors_api.py]] | [[engine.connectors.js]], 1 prueba |
| `POST` | `/api/connectors/report` | `report` | [[core.connectors_api.py]] | [[engine.connectors.js]], 1 prueba |
| `GET` | `/api/connectors/status` | `status` | [[core.connectors_api.py]] | [[engine.connectors.js]] |
