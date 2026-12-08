# Khipus Finance Intelligence — guía técnica para ingenieros

Resumen del stack, la arquitectura y las reglas para trabajar en el repo sin romper nada (2026-12-08).
La referencia completa de reglas es `CLAUDE.md` (raíz); la memoria del proyecto es `docs/ESTADO.md` (sección «▶ PRÓXIMA SESIÓN»).

## 1. Stack

| Capa | Tecnología |
|---|---|
| Backend | **Python 3.11** + **Flask 3** (síncrono), servido con **gunicorn** (1 worker + 12 threads) |
| Base de datos | **PostgreSQL 16**, con **SQLAlchemy 2.0** (`<2.1`) + psycopg2 |
| Validación | Pydantic 2 (acciones de la ontología), JSON Schema; reglas SHACL (`.ttl`) compiladas a Python |
| Cálculo | NumPy y SciPy (matrices dispersas del grafo, riesgo, simulación) |
| IA | Anthropic SDK (Claude: Haiku, Sonnet y Opus 5.5) + Gemini y NVIDIA por REST en cascada (`core/ai.py`) |
| PDF | reportlab (informes que se mandan por correo) |
| Frontend | **JavaScript ES5 puro, sin framework ni build**: `app.html` + `engine/*.js` como scripts clásicos |
| Librerías de navegador (CDN) | d3 7.9, Chart.js 4.4, three.js r128, satellite.js 4.1 |
| PWA | Service worker `sw.js` (caché versionada `khipu-finance-vN`) |
| Hosting | **Railway** (Docker `python:3.11-slim`); un push a `main` despliega solo si pasa el CI |
| CI | GitHub Actions: `ci.yml` (pytest con Postgres 16) y `smoke-mcp.yml` |
| Tests | pytest (~3.650 tests; los de base de datos se saltan sin `DATABASE_URL`) + Node para el JS, y Playwright en algunos |

Tamaño aproximado: unas 177.000 líneas de Python (503 archivos), 75.000 de JavaScript (113 archivos) y 290 archivos de tests.

## 2. Mapa del repositorio

```
server.py           App Flask: proxy de APIs externas y registro de blueprints (~5.800 líneas)
core/               Lógica compartida: IA, cotizaciones, chat Khipu (khipu_chat.py), interfaz generativa (genui/),
                    libro de decisiones (decisions.py, ledger.py), gobernanza, PIN, conectores (Composio), comunicados…
ontology/           Ontología en Postgres (eventos bitemporales → objetos y vínculos), acciones auditadas, agentes
matrix/             Motor de matrices del grafo: el ÚNICO kernel de propagación de choques, métricas y tensores
research/           Enjambre de agentes de investigación (claims con evidencia) y comité de inversión
brokerage/          Corretaje con Alpaca (papel y real): el ÚNICO camino de órdenes
mcp_server/         Servidor MCP para IAs externas (/mcp, OAuth)
engine/             JS del navegador: Khipus OS (cockpit.js, desktop.js, oswindows.js), chat, gráficos, mapa…
nodes/              Catálogo de empresas y vínculos (JS); se exporta a data/grafo_v0.json
governance/         Artefactos versionados con hash (parámetros del kernel, políticas, formas SHACL)
tests/              pytest
docs/               Diseño y estado; vault/ = bóveda Obsidian GENERADA (python scripts/build_vault.py)
```

## 3. Arquitectura en 6 ideas

1. **El grafo es la base**: en producción (dic-2026) hay **3.314 empresas y 7.055 conexiones** entre ellas. De esas conexiones, 4.424 son de cadena de suministro (provee, fabrica, nube, licencia, dueño de…) y el resto son alianzas e inversiones. Todas tienen una sola dirección («A le provee a B»). Postgres es la única base: no hay base de grafos ni vectorial aparte.
   - Ojo: `nodes/*.js` y `data/grafo_v0.json` son solo la **semilla** (937 empresas y 2.510 relaciones). El resto entró a la base por el importador (📥) y los agentes.
   - 624 empresas aún no tienen conexiones. El «Lector de hechos» (`ontology/news_facts.py`) las prioriza.
   - Conteo en vivo: `GET /api/ontology/graph`.
2. **Todo cambio deja una decisión**: el libro de decisiones (`core/decisions.py`) es append-only y encadenado por hashes. Si el libro no está disponible, la escritura responde 503.
3. **Un solo kernel** (`matrix/engine.py`) para choques y riesgo. El navegador no calcula: lee `/api/hot/*`.
4. **El chat** (`core/khipu_chat.py`) es un agente con herramientas y un router de modelos (pequeño, mediano o frontera). Las cifras pasan por el «guardián de cifras» (`core/numbers.py`), que marca cualquier número que no salga de los datos.
5. **Interfaz generativa**: el servidor arma bloques visuales (`kblocks/1`, en `core/genui/`) cuyas cifras tienen procedencia verificada. Se pueden traducir a **A2UI v1.0** (`core/genui/a2ui.py`).
6. **El dinero tiene un solo camino**: `brokerage.service` y luego `brokerage/alpaca.py`. Toda orden pide PIN y confirmación, y el chat nunca opera.

## 4. Correr en local

```bash
pip install -r requirements.txt -c constraints.txt && pip install -r requirements-dev.txt
# Postgres 16 local (opcional; sin él la app arranca con la ontología apagada)
export DATABASE_URL=postgresql://postgres:devpass@localhost:5432/khipus_test
python server.py            # o: gunicorn server:app
DATABASE_URL=... KHIPU_SCHEDULER=off pytest tests/ -q
```

Las claves (IA, Finnhub, Alpaca, Composio…) van como variables de entorno. La lista completa está en la sección «Variables de entorno» de `CLAUDE.md`. Nunca se suben al repo.

## 5. Reglas que rompen producción si se olvidan

- Cada cambio de JS/HTML exige **subir la versión `CACHE` de `sw.js`**. Un archivo JS nuevo también va al array `SHELL` de `sw.js` y a su `<script>` en `app.html`.
- Si se edita `engine/app_*.js`, hay que añadir además una entrada en `tests/app_js_fingerprint.json` (el test imprime las huellas).
- Antes de cada commit hay que regenerar la bóveda con `python scripts/build_vault.py`: `tests/test_vault.py` falla si está vieja.
- Cada ruta nueva de escritura se clasifica en `tests/test_cierre_infra.py` (con o sin decisión, y el motivo).
- Hay topes de tamaño en `engine/khipu_chat.js` (~98 KB) y en `genui*.js` (168 KB): el código nuevo de cliente va en archivos nuevos y pequeños.
- **1 solo worker** de gunicorn: el estado vive en memoria. No subir `--workers`.
- No tocar `/v1/*`: es la API pública de pago. No reintroducir Neo4j. Nunca correr `REMIGRATE_ON_BOOT` contra la base de producción.
- Todo texto de interfaz tiene que estar en **español e inglés**.
- El reloj `core/scheduler.py` nunca llama a la IA. Las tareas con IA usan hilos propios: ontología, comunicados, agentes de cartera.

## 6. Flujo de trabajo

Se desarrolla en una rama, se hace commit, se pasa a `main` con fast-forward y se hace push. El CI de GitHub corre pytest con Postgres y, si sale verde, Railway despliega en unos 2 minutos. Railway no despliega si el CI está en rojo.

## 7. Integraciones externas

- **IA**: Anthropic (Claude), Google Gemini, NVIDIA, y Jev/TypeSafe como router.
- **Mercado**: Finnhub, Yahoo Finance, FMP, Alpha Vantage, Marketstack, CoinGecko y SEC EDGAR.
- **Noticias y mundo**: GDELT, Tavily (web) y fuentes del World Monitor.
- **Bróker**: Alpaca, en papel y real.
- **Apps del usuario**: Composio (Gmail y otras).
- **Voz**: ElevenLabs.
