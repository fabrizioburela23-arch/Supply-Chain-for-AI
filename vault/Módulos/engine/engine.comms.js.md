---
tipo: "modulo"
capa: "Interfaz (Khipus OS)"
ruta: "engine/comms.js"
lenguaje: "javascript"
lineas: 172
aliases: ["engine/comms.js"]
tags: ["capa/interfaz", "tipo/modulo"]
---

# engine/comms.js

> Módulo · capa [[Capa Interfaz (Khipus OS)]] · 172 líneas · `engine/comms.js`

## Para qué sirve

📣 COMUNICADOS en Khipus OS (2026-12-04, pedido de Fabrizio: «a cada persona que pone dinero le mando un email cada que yo diga, o le programo a un agente para mandarles»). Servidor: core/comms.py + comms_api.py.

## API pública (globales que define)

`window.KhipuComms`

## Depende de

- [[app.html]] — usa `_tradeFetch`
- [[engine.app_main.js]] — usa `BASE`, `LANG`
- [[engine.toast.js]] — usa `KhipuToast`

Se carga en [[app.html]] en la posición **97 de 109** (línea 3251), después de [[engine.connectors.js]] y antes de [[engine.desktop.js]].

## Lo usan

- [[app.html]] — lo carga con `<script>` (posición 97)
- [[engine.cockpit.js]] — usa `KhipuComms`

## Endpoints que llama

- `POST /api/comms/lists/<list_id>/delete` → [[core.comms_api.py]] ([[API comms]])
- `POST /api/comms/lists` → [[core.comms_api.py]] ([[API comms]])
- `POST /api/comms/programs/<program_id>/delete` → [[core.comms_api.py]] ([[API comms]])
- `POST /api/comms/programs/<program_id>/run` → [[core.comms_api.py]] ([[API comms]])
- `POST /api/comms/programs` → [[core.comms_api.py]] ([[API comms]])

## Pruebas que lo cubren

- [[tests.test_comms.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
