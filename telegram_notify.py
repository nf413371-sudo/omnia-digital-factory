import os
import time
import requests
from config import u
from security import security_filter


def _split_message(text, limit=3800):
    chunks = []
    remaining = text.strip()
    while len(remaining) > limit:
        cut = remaining.rfind("\n\n", 0, limit)
        if cut == -1:
            cut = remaining.rfind("\n", 0, limit)
        if cut == -1:
            cut = limit
        chunks.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    if remaining:
        chunks.append(remaining)
    return chunks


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
    parts = _split_message(clean_message, limit=3800)
    total = len(parts)

    try:
        for idx, part in enumerate(parts, start=1):
            header = f"📄 [Parte {idx}/{total}]\n\n" if total > 1 else ""
            payload = {
                "chat_id": chat_id,
                "text": header + part,
                "disable_web_page_preview": True
            }
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            if idx < total:
                time.sleep(1)

        print(f"Telegram: reporte enviado en {total} parte(s).")
        return True

    except Exception as error:
        print(f"Telegram error: {error}")
        return False
