import os
import base64
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
SENDER = os.getenv("SENDER_EMAIL")
RECIPIENT = os.getenv("RECIPIENT_EMAIL")
THRESHOLD = 5.0

FORECAST_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=50.8145&longitude=4.4197"
    "&daily=temperature_2m_min"
    "&timezone=Europe/Brussels"
    "&forecast_days=5"
)


def fetch_forecast():
    response = requests.get(FORECAST_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    dates = data["daily"]["time"]
    temps = data["daily"]["temperature_2m_min"]
    return list(zip(dates, temps))


def get_gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token_file:
            token_file.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def build_email_body(forecast):
    lines = []
    for date, temp in forecast:
        flag = " ⚠️" if temp < THRESHOLD else ""
        lines.append(f"  {date} : {temp:.1f}°C{flag}")

    return (
        "Bonjour,\n\n"
        "Une alerte gel a été détectée pour Watermael-Boitsfort.\n"
        "Voici les températures minimales prévues sur les 5 prochains jours :\n\n"
        + "\n".join(lines)
        + f"\n\n⚠️ = température en dessous du seuil de {THRESHOLD}°C\n\n"
        "Cordialement,\nVotre système d'alerte météo"
    )


def send_email(service, subject, body):
    message = MIMEMultipart()
    message["From"] = SENDER
    message["To"] = RECIPIENT
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain", "utf-8"))
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()


def main():
    forecast = fetch_forecast()
    cold_days = [day for day in forecast if day[1] < THRESHOLD]

    if not cold_days:
        return

    service = get_gmail_service()
    body = build_email_body(forecast)
    send_email(service, "⚠️ Alerte gel - Watermael-Boitsfort", body)


if __name__ == "__main__":
    main()
