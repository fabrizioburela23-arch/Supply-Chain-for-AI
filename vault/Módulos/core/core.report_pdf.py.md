---
tipo: "modulo"
capa: "Infraestructura"
ruta: "core/report_pdf.py"
lenguaje: "python"
lineas: 227
aliases: ["core/report_pdf.py"]
tags: ["capa/infraestructura", "tipo/modulo"]
---

# core/report_pdf.py

> Módulo · capa [[Capa Infraestructura]] · 227 líneas · `core/report_pdf.py`

## Para qué sirve

el INFORME en PDF hecho en el SERVIDOR (2026-11-29, pedido de Fabrizio: «mándame ese informe por correo»). engine/report.js imprime en el navegador; para adjuntarlo a un correo hace falta el archivo, así que se arma aquí con reportlab a partir del MISMO sobre kblocks/1 que vio la persona: textos, cifras clave, tablas, gráficos de línea y barras (los demás bloques van como su texto alternativo con las cifras verificadas) y las fuentes. Sin IA y sin cifras nuevas.

## API pública

- `build_pdf(env, question, lang=…, answer=…)` _(línea 114)_

**Internas** (empiezan con `_`): `_safe`, `_cp1252`, `_esc`, `_md`, `_lab`, `_val`, `_line_chart`, `_bar_chart`

## Depende de

- [[core.__init__.py]] — importa `fmt_unit`

## Lo usan

- [[core.connectors.py]] — lo importa

_Además lo importan 1 pruebas (lista abajo)._

## Pruebas que lo cubren

- [[tests.test_connectors.py]]

## Mencionado en sesiones de trabajo

- [[Sesión 2026-10-16 — PRÓXIMA SESIÓN — EMPEZAR AQUÍ]]
