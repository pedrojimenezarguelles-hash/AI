#!/usr/bin/env python3
"""
Seguimiento de correos del colegio.

Uso:
  python main.py daily     — resumen del día
  python main.py weekly    — plan de la semana
  python main.py setup     — verificar configuración
"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()

GMAIL_LABEL = os.getenv("GMAIL_LABEL", "colegio")
DAUGHTERS = [d.strip() for d in os.getenv("DAUGHTERS_NAMES", "").split(",") if d.strip()]


def cmd_daily():
    from src.gmail_client import fetch_emails_today
    from src.summarizer import summarize_daily
    from src.reports import save_daily_report

    print("Obteniendo correos de hoy...")
    emails = fetch_emails_today(label=GMAIL_LABEL)
    print(f"  → {len(emails)} correo(s) encontrado(s)")

    print("Generando resumen...")
    summary = summarize_daily(emails, DAUGHTERS)

    path = save_daily_report(summary)
    print(f"\n{'='*50}")
    print(summary)
    print(f"{'='*50}")
    print(f"\nGuardado en: {path}")


def cmd_weekly():
    from src.gmail_client import fetch_emails_this_week
    from src.summarizer import generate_weekly_plan
    from src.reports import save_weekly_plan

    print("Obteniendo correos de la semana...")
    emails = fetch_emails_this_week(label=GMAIL_LABEL)
    print(f"  → {len(emails)} correo(s) encontrado(s)")

    print("Generando plan semanal...")
    plan = generate_weekly_plan(emails, DAUGHTERS)

    path = save_weekly_plan(plan)
    print(f"\n{'='*50}")
    print(plan)
    print(f"{'='*50}")
    print(f"\nGuardado en: {path}")


def cmd_setup():
    print("Verificando configuración...\n")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    print(f"  ANTHROPIC_API_KEY: {'✓ configurada' if api_key else '✗ falta en .env'}")

    label = os.getenv("GMAIL_LABEL")
    print(f"  GMAIL_LABEL: {'✓ ' + label if label else '✗ falta en .env'}")

    daughters = os.getenv("DAUGHTERS_NAMES")
    print(f"  DAUGHTERS_NAMES: {'✓ ' + daughters if daughters else '✗ falta en .env'}")

    creds = os.path.exists("credentials.json")
    print(f"  credentials.json (Gmail): {'✓ presente' if creds else '✗ falta — sigue el README'}")

    token = os.path.exists("token.json")
    print(f"  token.json (Gmail auth): {'✓ autenticado' if token else '⚠ aún no autenticado — ejecuta daily o weekly para autenticar'}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "daily"

    if command == "daily":
        cmd_daily()
    elif command == "weekly":
        cmd_weekly()
    elif command == "setup":
        cmd_setup()
    else:
        print(__doc__)
        sys.exit(1)
