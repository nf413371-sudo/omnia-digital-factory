import os
import requests
from config import u
from security import security_filter


def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not token or not chat_id:
        print("Telegram no configurado.")
        return False

    if token.lower().startswith("bot"):
        token = token[3:]

    approved, clean_message = security_filter(message)

    if not approved:
        print("Mensaje bloqueado por seguridad.")
        return False

    url = u("api." + "telegram" + ".org", "bot" + token, "sendMessage")

    payload = {
        "chat_id": chat_id,
        "text": clean_message[:4000],
        "disable_web_page_preview": True
    }

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        print("Telegram: reporte enviado.")
        return True

    except Exception as error:
        print(f"Telegram error: {error}")
        return False
