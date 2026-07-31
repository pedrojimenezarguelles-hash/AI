import os
import base64
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_gmail_service():
    creds = None
    token_path = os.path.join(BASE_DIR, "token.json")
    credentials_path = os.path.join(BASE_DIR, "credentials.json")

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def fetch_emails_today(label: str = None) -> list[dict]:
    service = get_gmail_service()
    today = datetime.now().strftime("%Y/%m/%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y/%m/%d")

    query = f"after:{yesterday} before:{today}"
    if label:
        query += f" label:{label}"

    results = service.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    emails = []
    for msg in messages:
        full_msg = service.users().messages().get(
            userId="me", messageId=msg["id"], format="full"
        ).execute()
        emails.append(_parse_email(full_msg))

    return emails


def fetch_emails_this_week(label: str = None) -> list[dict]:
    service = get_gmail_service()
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y/%m/%d")

    query = f"after:{week_ago}"
    if label:
        query += f" label:{label}"

    results = service.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    emails = []
    for msg in messages:
        full_msg = service.users().messages().get(
            userId="me", messageId=msg["id"], format="full"
        ).execute()
        emails.append(_parse_email(full_msg))

    return emails


def _parse_email(msg: dict) -> dict:
    headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
    body = _extract_body(msg["payload"])
    return {
        "id": msg["id"],
        "subject": headers.get("Subject", "(sin asunto)"),
        "sender": headers.get("From", ""),
        "date": headers.get("Date", ""),
        "body": body[:3000],  # limit to avoid huge prompts
    }


def _extract_body(payload: dict) -> str:
    if "parts" in payload:
        for part in payload["parts"]:
            if part["mimeType"] == "text/plain":
                data = part["body"].get("data", "")
                return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        # fallback: recurse into first part
        return _extract_body(payload["parts"][0])
    elif payload["body"].get("data"):
        return base64.urlsafe_b64decode(
            payload["body"]["data"]
        ).decode("utf-8", errors="ignore")
    return ""
