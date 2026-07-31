import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY_DIR = os.path.join(BASE_DIR, "data", "daily")
WEEKLY_DIR = os.path.join(BASE_DIR, "data", "weekly")


def save_daily_report(content: str) -> str:
    os.makedirs(DAILY_DIR, exist_ok=True)
    filename = datetime.now().strftime("%Y-%m-%d") + ".md"
    path = os.path.join(DAILY_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Resumen diario — {datetime.now().strftime('%d/%m/%Y')}\n\n")
        f.write(content)
    print(f"Resumen diario guardado: {path}")
    return path


def save_weekly_plan(content: str) -> str:
    os.makedirs(WEEKLY_DIR, exist_ok=True)
    week_number = datetime.now().isocalendar()[1]
    year = datetime.now().year
    filename = f"{year}-semana-{week_number:02d}.md"
    path = os.path.join(WEEKLY_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Plan semanal — Semana {week_number} de {year}\n\n")
        f.write(content)
    print(f"Plan semanal guardado: {path}")
    return path
