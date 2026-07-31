import anthropic

client = anthropic.Anthropic()


def summarize_daily(emails: list[dict], daughters: list[str]) -> str:
    if not emails:
        return "No se recibieron correos del colegio hoy."

    daughters_str = " y ".join(daughters) if daughters else "tus hijas"
    emails_text = _format_emails(emails)

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": f"""Eres un asistente que ayuda a una madre/padre a llevar el seguimiento
de los correos del colegio de {daughters_str}.

Aquí están los correos recibidos hoy:

{emails_text}

Por favor genera un resumen diario con:
1. **Resumen** — qué ha llegado hoy (2-3 frases)
2. **Puntos clave** — lista con los temas más importantes
3. **Acciones pendientes** — cosas que requieren respuesta o acción inmediata, con fecha límite si se menciona

Responde en español, de forma clara y concisa.""",
            }
        ],
    )
    return message.content[0].text


def generate_weekly_plan(emails: list[dict], daughters: list[str]) -> str:
    if not emails:
        return "No se recibieron correos del colegio esta semana."

    daughters_str = " y ".join(daughters) if daughters else "tus hijas"
    emails_text = _format_emails(emails)

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2000,
        messages=[
            {
                "role": "user",
                "content": f"""Eres un asistente que ayuda a una madre/padre a planificar la semana
basándose en los correos del colegio de {daughters_str}.

Aquí están los correos de esta semana:

{emails_text}

Por favor genera un plan de acción semanal con:
1. **Resumen de la semana** — qué ha llegado (3-4 frases)
2. **Eventos y fechas importantes** — excursiones, reuniones, entregas, exámenes (con fecha exacta)
3. **Plan de acción** — lista priorizada de tareas concretas a hacer
4. **Agenda sugerida** — qué hacer cada día de la próxima semana
5. **Pendientes de respuesta** — correos que requieren contestación

Responde en español. Sé específico con fechas y nombres cuando aparezcan en los correos.""",
            }
        ],
    )
    return message.content[0].text


def _format_emails(emails: list[dict]) -> str:
    parts = []
    for i, email in enumerate(emails, 1):
        parts.append(
            f"--- Correo {i} ---\n"
            f"De: {email['sender']}\n"
            f"Asunto: {email['subject']}\n"
            f"Fecha: {email['date']}\n"
            f"Contenido:\n{email['body']}\n"
        )
    return "\n".join(parts)
