import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests

SENDER = os.environ["SENDER_EMAIL"]
RECIPIENT = os.environ["RECIPIENT_EMAIL"]
APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
THRESHOLD = 20.0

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


def send_email(subject, body):
    message = MIMEMultipart()
    message["From"] = SENDER
    message["To"] = RECIPIENT
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER, APP_PASSWORD)
        server.send_message(message)


def main():
    forecast = fetch_forecast()
    cold_days = [day for day in forecast if day[1] < THRESHOLD]

    if not cold_days:
        return

    body = build_email_body(forecast)
    send_email("⚠️ Alerte gel - Watermael-Boitsfort", body)


if __name__ == "__main__":
    main()
