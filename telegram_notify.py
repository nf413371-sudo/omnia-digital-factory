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

    approved, clean = security_filter(message)
    if not approved:
        print("Mensaje bloqueado por seguridad.")
        return False

    url = u("api.telegram.org", "bot" + token, "sendMessage")
    parts = _split_message(clean, 3800)

    try:
        for idx, part in enumerate(parts, start=1):
            header = f"Parte {idx}/{len(parts)}\n\n" if len(parts) > 1 else ""
            response = requests.post(
                url,
                json={
                    "chat_id": chat_id,
                    "text": header + part,
                    "disable_web_page_preview": True
                },
                timeout=30
            )
            response.raise_for_status()
            if idx < len(parts):
                time.sleep(1)

        print("Telegram: reporte enviado.")
        return True

    except Exception:
        print("Telegram: fallo de envío. Detalle sensible oculto.")
        return False

