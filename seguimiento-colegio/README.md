# Seguimiento Colegio

Herramienta para hacer seguimiento de los correos del colegio, generar resúmenes diarios y planes semanales con IA (Claude).

## Qué hace

- Lee correos de Gmail con una etiqueta específica (ej. `colegio`)
- Genera un **resumen diario** con puntos clave y acciones pendientes
- Genera un **plan semanal** con eventos, fechas y agenda sugerida
- Guarda los reportes como archivos Markdown en `data/`

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración

1. Copia `.env.example` a `.env` y rellena los valores:
   ```
   ANTHROPIC_API_KEY=tu_clave_de_anthropic
   GMAIL_LABEL=colegio
   DAUGHTERS_NAMES=Nombre1,Nombre2
   ```

2. Obtén `credentials.json` de Google Cloud Console:
   - Ve a [console.cloud.google.com](https://console.cloud.google.com)
   - Crea un proyecto y activa la **Gmail API**
   - En "Credenciales" crea un **OAuth 2.0 Client ID** (tipo Desktop)
   - Descarga el JSON y guárdalo como `credentials.json` en la raíz

3. Verifica la configuración:
   ```bash
   python main.py setup
   ```

## Uso

```bash
# Resumen del día (correos de hoy)
python main.py daily

# Plan de la semana (correos de los últimos 7 días)
python main.py weekly
```

La primera vez que ejecutes `daily` o `weekly`, se abrirá el navegador para autenticar con Gmail.

## Estructura

```
seguimiento-colegio/
├── main.py              # Punto de entrada
├── src/
│   ├── gmail_client.py  # Conexión con Gmail API
│   ├── summarizer.py    # Generación de resúmenes con Claude
│   └── reports.py       # Guardado de reportes
├── data/
│   ├── daily/           # Resúmenes diarios (.md)
│   └── weekly/          # Planes semanales (.md)
├── .env.example
└── requirements.txt
```

## Archivos necesarios (no en el repositorio)

| Archivo | Descripción |
|---|---|
| `.env` | Variables de entorno (API keys, nombres) |
| `credentials.json` | Credenciales OAuth de Gmail |
| `token.json` | Token de autenticación (se genera automáticamente) |
