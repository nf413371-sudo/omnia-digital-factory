import os
import time
import requests
from pathlib import Path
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


def _get_creds():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if token.lower().startswith("bot"):
        token = token[3:]
    return token, chat_id


def send_telegram(message):
    token, chat_id = _get_creds()
    if not token or not chat_id:
        print("Telegram no configurado.")
        return False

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
                json={"chat_id": chat_id, "text": header + part, "disable_web_page_preview": True},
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


def send_telegram_file(file_path, caption=""):
    token, chat_id = _get_creds()
    p = Path(file_path)
    if not token or not chat_id or not p.exists():
        return False

    approved, clean_caption = security_filter(caption)
    if not approved:
        clean_caption = "Nuevo activo OMNIA Digital"

    url = u("api.telegram.org", "bot" + token, "sendDocument")
    try:
        with p.open("rb") as f:
            response = requests.post(
                url,
                data={"chat_id": chat_id, "caption": clean_caption[:900]},
                files={"document": (p.name, f)},
                timeout=45
            )
            response.raise_for_status()
        print(f"Telegram: archivo {p.name} enviado.")
        return True
    except Exception:
        print("Telegram: fallo al enviar archivo.")
        return False
