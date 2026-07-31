# AI — Monorepo de proyectos personales

Este repositorio unifica los proyectos personales de Pedro Jiménez que antes vivían en
repos separados. Es un **monorepo**: cada subcarpeta de primer nivel es un proyecto
independiente y desplegable por su cuenta (cada uno con su propio `requirements.txt`),
pero comparten historial, documentación y convenciones en este `CLAUDE.md` raíz.

Antes de tocar código, lee también `Memory.md` (contexto de negocio, decisiones y
pendientes) — este archivo (`CLAUDE.md`) es sobre *cómo* trabajar en el repo;
`Memory.md` es sobre *qué* se sabe del dominio y del historial de decisiones.

## Estructura del repo

```
AI/
├── CLAUDE.md                        ← este archivo
├── Memory.md                        ← memoria/contexto persistente
├── dashboard-inversiones/           ← proyecto ACTIVO de seguimiento de inversiones
├── seguimiento-colegio/             ← proyecto ACTIVO de resúmenes de correos del colegio
└── _archive/
    └── seguimiento-inversiones/     ← versión anterior/duplicada, mantenida solo de referencia
```

Regla general: **nunca trabajes dentro de `_archive/`** salvo que se pida explícitamente
recuperar algo de ahí. Es código histórico, no mantenido, guardado solo por si hace
falta comparar una decisión pasada.

---

## 1. `dashboard-inversiones/` — Dashboard de inversiones (Streamlit)

App Streamlit de página única que consolida el patrimonio invertido en tres fuentes:
**Fintual** (fondos chilenos), **acciones Falabella** (CLP) e **IBKR** (ETFs UCITS vía
Flex Query), y lo expresa en USD/CLP/EUR con tipo de cambio en vivo.

- **Entry point**: `app.py` (`streamlit run app.py`)
- **`fetchers.py`**: integraciones externas — tipo de cambio (`yfinance`, tickers
  `USDCLP=X` / `EURUSD=X`), Fintual (cookie de sesión), Falabella, IBKR (Flex Query API).
- **`history.py`**: guarda snapshots diarios del patrimonio en `history.json` (se
  mantienen los últimos 365 días). **Ojo**: en Streamlit Cloud el filesystem es
  efímero — `history.json` se resetea en cada redeploy salvo que se commitee a mano
  o se migre a un store externo (ver TODO en `Memory.md`).
- **`.streamlit/config.toml`**: tema claro (usado por Streamlit Cloud).
- **`config.toml`** (raíz del proyecto): tema oscuro alternativo — **no es el que lee
  Streamlit** (Streamlit solo respeta `.streamlit/config.toml`); parece un archivo de
  prueba/backup, confírmalo con el usuario antes de asumir cuál es el tema real en uso.

### Secrets requeridos (`.streamlit/secrets.toml`, nunca commitear)

```toml
[fintual]
session_cookie = "..."       # cookie _fintual_session_cookie

[portfolio]
falabella_shares = 0         # número de acciones Falabella
fintual_stocks_usd = 0       # posición en acciones dentro de Fintual, en USD

[ibkr]
flex_token = "..."           # IBKR Flex Web Service token
flex_query_id = "..."        # ID de la Flex Query configurada en IBKR
```

Si falta un secret, la app degrada con gracia (`st.info`/`st.error` en el tab
correspondiente) en vez de romper — mantén ese comportamiento al modificar `fetchers.py`.

### Comandos

```bash
cd dashboard-inversiones
pip install -r requirements.txt
streamlit run app.py
```

---

## 2. `seguimiento-colegio/` — Resúmenes de correos del colegio con Claude

Herramienta de línea de comandos que lee correos de Gmail (con una etiqueta
configurable, ej. `colegio`), y usa la API de Claude (Anthropic) para generar:
- un **resumen diario** con puntos clave y pendientes,
- un **plan semanal** con eventos y agenda sugerida.

Los reportes se guardan como Markdown en `data/daily/` y `data/weekly/`.

- **Entry point**: `main.py`, con subcomandos `setup`, `daily`, `weekly`.
- **`src/gmail_client.py`**: OAuth con Gmail API (scope `gmail.readonly`), lee
  `credentials.json` / `token.json` desde la raíz del proyecto (no del repo — son
  locales, están en `.gitignore`).
- **`src/summarizer.py`**: llama a la API de Claude para generar los resúmenes.
- **`src/reports.py`**: persiste los reportes en `data/`.

### Configuración (`.env`, ver `.env.example`)

```
ANTHROPIC_API_KEY=...
GMAIL_LABEL=colegio
DAUGHTERS_NAMES=Nombre1,Nombre2
```

### Comandos

```bash
cd seguimiento-colegio
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # y completar valores
python main.py setup   # verifica configuración
python main.py daily   # resumen del día
python main.py weekly  # plan semanal
```

La primera ejecución de `daily`/`weekly` abre el navegador para autenticar con Gmail.

---

## 3. `_archive/seguimiento-inversiones/` — versión anterior (solo referencia)

Predecesor de `dashboard-inversiones/`: mismo propósito (dashboard de inversiones en
Streamlit) pero con implementación distinta — tipo de cambio vía `frankfurter.app` en
vez de `yfinance`, autenticación Fintual por email/password en vez de cookie, layout
`wide` en vez de `centered`. Se archivó porque `dashboard-inversiones/` es la versión
más reciente y la que está en uso. No se desarrolla más sobre esta carpeta; si necesitas
recuperar alguna idea de aquí (p. ej. el fallback con `frankfurter.app`), pórtala
manualmente a `dashboard-inversiones/`.

---

## Convenciones generales del repo

- **Python** en los tres proyectos, sin gestor de dependencias compartido —
  cada proyecto tiene su propio `requirements.txt` y se instala/ejecuta de forma
  independiente (no hay un `pyproject.toml` raíz ni un venv compartido).
- **Nunca commitear secretos**: `.streamlit/secrets.toml`, `.env`, `credentials.json`,
  `token.json`, `history.json` (si contiene datos reales) deben quedar en `.gitignore`
  de cada proyecto. Revisa el `.gitignore` de la subcarpeta correspondiente antes de
  añadir archivos nuevos con datos sensibles.
- **Idioma**: el código, comentarios y UI están en español (excepto nombres de
  variables/funciones, en inglés). Mantén esa mezcla al editar.
- **Sin tests automatizados** en ninguno de los tres proyectos todavía — si agregas
  lógica no trivial (parsers, cálculos de tipo de cambio, formateo de montos),
  considera proponer tests, pero no asumas que existe una suite que correr.
- Al modificar `dashboard-inversiones/` o `seguimiento-colegio/`, prueba localmente
  con `streamlit run app.py` o `python main.py <comando>` respectivamente antes de
  dar el cambio por terminado — no hay CI configurado en este repo.
- Si un cambio aplica a un proyecto archivado en `_archive/`, confirma con el usuario
  si de verdad quiere revivir ese proyecto en vez de trabajar sobre el activo.

## Al agregar un proyecto nuevo

1. Créalo como carpeta de primer nivel (no anidada), con su propio `requirements.txt`.
2. Añade una sección a este `CLAUDE.md` con: propósito, entry point, secrets/config
   requeridos, y comandos para correrlo.
3. Si reemplaza a un proyecto existente, mueve el antiguo a `_archive/` en vez de
   borrarlo, y anota el motivo aquí (como se hizo con `seguimiento-inversiones`).
4. Actualiza `Memory.md` con el contexto de negocio/decisión detrás del proyecto.
