# Memory — contexto persistente del repo AI

Este archivo guarda lo que sabemos del dominio, el historial de decisiones y los
pendientes de cada proyecto, para que una nueva sesión de Claude no tenga que
redescubrirlo leyendo todo el código. `CLAUDE.md` explica *cómo* trabajar en el repo;
este archivo explica *qué* sabemos y *por qué* las cosas están como están.

Convención: cada entrada nueva se agrega arriba de su sección con fecha, para que el
archivo funcione como bitácora y no solo como snapshot. Si algo deja de ser cierto,
no lo borres — táchalo o anota que quedó obsoleto y por qué.

---

## 2026-12-01 — Universidad en España para Covadonga (curso 2027/28)

Contexto personal, no es un proyecto de código. Covadonga (hija, nacionalidad española)
egresó de 4º medio en Chile (Colegio Los Alerces); Licencia de Enseñanza Media fechada
el 2026-11-09. Objetivo: estudiar un grado en España desde 2027/28. Interés actual:
Farmacia en la Universidad de Navarra.

- **Vía de acceso**: homologación del título al Bachiller español (Ministerio de
  Educación de España) + PCE de UNEDasiss para las públicas de Madrid. Las privadas
  (Navarra, ICADE, CUNEF, UFV, IE, CEU) admiten con prueba propia y notas del colegio.
- **Link para apostillar** (lo pasó el usuario): en este portal se piden directamente
  el certificado y su apostilla:
  https://portal-certificados.mineduc.cl/certificados-portal/apostilla/busqueda-certificados
  - Documentos a apostillar: Licencia de Enseñanza Media 2026 + certificados anuales
    de 1º a 4º medio (2023–2026). Concentración de Notas: opcional.
  - 2026-12-01: la apostilla digital falló con "Tiempo de espera agotado" (el servicio
    del Ministerio de Relaciones Exteriores no respondió). El usuario reintenta al día
    siguiente. Si sigue fallando: Ayuda Mineduc 600 600 2626 u oficina presencial.
- **Navarra**: primer plazo de admisión hasta el 2026-12-09. Contacto de admisión
  admision@unav.es / +34 948 425 614; Facultad de Farmacia +34 948 425 647.
  La solicitud online se puede enviar con los pasos 1–4 sin adjuntar documentos.
- Documentos escaneados (licencia y notas) guardados localmente en `contexto/`, que
  está en `.gitignore`: nunca commitear documentos personales de Covadonga.

- **2026-12-01 — respuesta de Navarra** (Mª José Calvimontes, delegada de Admisión
  en Chile, chile@unav.es): solicitud en miportal.unav.edu; nota = 60 % notas de
  III medio + 40 % prueba de admisión online; 1–2 cartas de recomendación (pueden
  llegar después); pago de 100 € (coste total); entrevista online con ella tras el
  pago. Todo antes del 9-dic (si no, plazo de marzo). Homologación y apostilla NO
  hacen falta para postular, solo después de la admisión. Sirven las notas del
  colegio o las del Mineduc. Estudio de coste y becas: solo descuentos parciales.

- 2026-12-05: el usuario envió a Mª José (en el hilo "Farmacia UNAV") preguntas
  sobre cómo declarar los ingresos de los padres (residen en España) en el estudio
  de becas, y sobre la fecha y hora de la prueba online y de la entrevista. Según la
  tabla de plazos, la prueba del plazo de diciembre sería el 12-dic (sin confirmar).
  Texto de motivación (~1.970 caracteres) redactado: Universidad primero, después
  la carrera (familia con dos farmacias; tres primas en la UNAV).

Pendientes:
- [ ] Esperar la respuesta de Mª José; si no contesta antes del 9-dic, WhatsApp.
- [ ] Navarra antes del 9-dic: cuenta en miportal.unav.edu, solicitud, notas de
      III medio, pago de 100 €, estudio de coste y becas, pedir cartas de
      recomendación, entrevista online.
- [ ] Apostillar los 5 documentos (reintentar con el link de arriba). Ya no urge
      para Navarra; sí para la homologación.
- [ ] Enviar la solicitud a Navarra (Farmacia, quizá también Farmacia + Nutrición)
      antes del 9-dic y preguntar a admision@unav.es si cuenta sin documentos.
- [ ] Pedir la homologación al Ministerio de España con los documentos apostillados.
- [ ] Elegir las PCE (inscripción en UNEDasiss ~marzo–abril 2027).

---

## 2026-07-31 — Consolidación de proyectos en un monorepo

Hasta esta fecha existían 4 repos separados en GitHub:
`AI` (vacío), `dashboard-inversiones`, `seguimiento-inversiones`, `seguimiento-colegio`.
Se decidió unirlos en un único monorepo (`AI`) para tener un solo `CLAUDE.md`/`Memory.md`
y dejar de mantener contexto duplicado entre proyectos. Detalles de la decisión:

- `dashboard-inversiones` y `seguimiento-inversiones` resultaron ser dos
  implementaciones del mismo dashboard de inversiones. Se comparó:
  - Fecha de último push: `dashboard-inversiones` (2026-04-26) es posterior a
    `seguimiento-inversiones` (2026-03-25).
  - `dashboard-inversiones` usa `yfinance` para el tipo de cambio (cotización en vivo)
    y autenticación Fintual por cookie de sesión (más simple que usuario/password).
    Tiene layout `centered` y tema visual más cuidado (`page_title="Inversiones · Perico"`).
  - Conclusión: `dashboard-inversiones` es la versión vigente. Se movió tal cual a
    `dashboard-inversiones/` en el monorepo. `seguimiento-inversiones` se movió a
    `_archive/seguimiento-inversiones/` como referencia histórica, sin seguir
    desarrollándose.
- Los tres repos originales en GitHub se marcaron con un aviso (README/NOTICE)
  apuntando a este monorepo, pero **no se borraron** — el borrado de repos no está
  entre las herramientas disponibles para el agente, y de todas formas no se pidió.
- No se fusionó el historial de git de los 3 repos (habría requerido
  `git subtree`/reescritura de historia); se copió el estado actual de los archivos.
  Si en algún momento se necesita el historial completo de commits de un proyecto,
  está disponible en su repo original de GitHub aunque ya no se desarrolle ahí.

### Cosas que NO se conocen con certeza y conviene confirmar con el usuario

- Quién es "Perico" en `page_title="Inversiones · Perico"` (¿apodo del usuario, de un
  hijo/a, mascota?) — no hay información en el código para confirmarlo, no se asumió nada.
- Por qué `dashboard-inversiones/` tiene dos archivos de tema (`config.toml` en la raíz
  del proyecto, con tema oscuro, y `.streamlit/config.toml`, con tema claro — este
  último es el que Streamlit realmente usa). Podría ser un archivo de prueba olvidado.
- Si sigue siendo necesario mantener `_archive/seguimiento-inversiones/` a largo plazo,
  o si se puede borrar una vez que se confirme que nada de esa versión hace falta.

---

## `dashboard-inversiones/` — dominio

- Objetivo: ver en un solo lugar el patrimonio invertido en 3 fuentes distintas:
  - **Fintual** (plataforma chilena de fondos indexados) — fondos + posición en acciones.
  - **Falabella** — acciones directas, en CLP.
  - **IBKR** (Interactive Brokers) — ETFs UCITS, vía IBKR Flex Query (no la API de
    trading normal — usa reportes "Flex" configurados en la cuenta IBKR).
- Todo se normaliza a USD para comparar, con CLP y EUR como monedas de referencia
  adicionales. El tipo de cambio se obtiene en vivo de Yahoo Finance
  (`USDCLP=X`, `EURUSD=X`), con fallback a valores fijos aproximados si la consulta falla
  (ver `fetchers.py::get_fx_rates`) — si el fallback se activa seguido, probablemente
  yfinance esté teniendo rate-limiting; no es un bug del código en sí.
- `INVEST_INIT_USD = {"Acciones": 5_613.0}` en `app.py` es un valor base/de referencia
  hardcodeado (posiblemente el capital inicial invertido en acciones) — si cambia el
  monto invertido real, hay que actualizar esta constante a mano; no se lee de secrets.
- Historial de patrimonio: se guarda localmente en `history.json` vía `history.py`.
  **Limitación conocida y no resuelta**: en Streamlit Cloud el filesystem es efímero,
  así que el historial se pierde en cada redeploy salvo que se commitee `history.json`
  al repo manualmente o se migre a un store externo (Gist, DB, etc.). Es un TODO
  abierto, no una decisión de diseño definitiva.

## `seguimiento-colegio/` — dominio

- Objetivo: reducir la carga de leer correos del colegio a mano. Lee los correos con
  la etiqueta configurada en `GMAIL_LABEL` (por defecto pensado como `colegio`) y usa
  Claude (Anthropic API) para resumirlos.
- `DAUGHTERS_NAMES` en `.env` sugiere que el usuario tiene hijas en el colegio del que
  se leen los correos — se usa para que los resúmenes/planes generados por Claude las
  mencionen por nombre en vez de en genérico. No se conoce el valor real (no está en
  el repo, solo en `.env.example` como placeholder).
- Requiere credenciales OAuth de Gmail (`credentials.json`, descargado manualmente
  desde Google Cloud Console) y una API key de Anthropic. Ninguna de las dos vive en
  el repo (están en `.gitignore`), hay que volver a configurarlas si se clona en un
  entorno nuevo.
- Sin scheduler propio: `daily`/`weekly` son comandos manuales. Si el usuario quiere
  que corran solos (cron, GitHub Action, etc.) es una mejora futura, no algo que ya
  exista.

## `_archive/seguimiento-inversiones/` — por qué se archivó

Ver la entrada del 2026-07-31 arriba. Se mantiene solo por si hace falta recuperar el
fallback de tipo de cambio vía `frankfurter.app` (API gratuita sin key, alternativa a
yfinance) o la lógica de autenticación Fintual por email/password, en caso de que la
autenticación por cookie deje de funcionar en `dashboard-inversiones/`.

---

## Pendientes / ideas abiertas (no comprometidas, solo registradas)

- [ ] Resolver la persistencia de `history.json` en `dashboard-inversiones/` más allá
      del filesystem efímero de Streamlit Cloud.
- [ ] Confirmar y limpiar el `config.toml` duplicado/no usado en `dashboard-inversiones/`.
- [ ] Evaluar si automatizar `seguimiento-colegio/` (cron o GitHub Action) tiene sentido.
- [ ] Decidir si `_archive/seguimiento-inversiones/` se puede eliminar en el futuro.
- [ ] Si se agregan más proyectos a este monorepo, mantener el mismo patrón: carpeta
      propia + sección en `CLAUDE.md` + entrada aquí con la decisión/contexto detrás.
