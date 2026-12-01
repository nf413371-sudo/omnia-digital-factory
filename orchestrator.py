import json
import os
from datetime import datetime
from pathlib import Path

import requests

BASE = Path("output")
BASE.mkdir(exist_ok=True)

RULES = json.loads(Path("rules.json").read_text(encoding="utf-8"))
GEMINI_MODEL = RULES["models"].get("gemini", "gemini-2.5-flash")

H = "https://"
PROVIDERS = [
    {
        "name": "gemini",
        "url": H + "://googleapis.com" + GEMINI_MODEL + ":generateContent",
        "key": "GEMINI_API_KEY"
    },
    {
        "name": "groq",
        "url": H + "://groq.com",
        "key": "GROQ_API_KEY"
    },
    {
        "name": "openrouter",
        "url": H + "openrouter.ai/api/v1/chat/completions",
        "key": "OPENROUTER_API_KEY"
    },
    {
        "name": "mistral",
        "url": H + "api.mistral.ai/v1/chat/completions",
        "key": "MISTRAL_API_KEY"
    }
]


def call_provider(provider, prompt):
    api_key = os.getenv(provider["key"], "").strip()
    if not api_key:
        print(f"[{provider['name']}] Sin API key.")
        return None

    headers = {"Content-Type": "application/json"}

    if provider["name"] == "gemini":
        headers["x-goog-api-key"] = api_key
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": RULES["system_prompt"] + "\n\n" + prompt}
                    ]
                }
            ]
        }
    else:
        headers["Authorization"] = "Bearer " + api_key
        model_name = RULES["models"].get(provider["name"], "openrouter/free")
        if provider["name"] == "openrouter":
            model_name = "openrouter/free"
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": RULES["system_prompt"]},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.4
        }

    try:
        response = requests.post(
            provider["url"],
            headers=headers,
            json=payload,
            timeout=45
        )
        response.raise_for_status()
        data = response.json()

        if provider["name"] == "gemini":
            first_candidate = next(iter(data["candidates"]))
            first_part = next(iter(first_candidate["content"]["parts"]))
            return first_part["text"]

        first_choice = next(iter(data["choices"]))
        return first_choice["message"]["content"]

    except Exception as error:
        print(f"[{provider['name']}] Error: {error}")
        return None


def send_telegram(text):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Telegram omitido: faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID.")
        return False

    if token.lower().startswith("bot"):
        token = token[3:]

    url = H + "api.telegram.org/bot" + token + "/sendMessage"
    chunks = []
    current = ""
    for paragraph in text.split("\n"):
        candidate = (current + "\n" + paragraph).strip()
        if len(candidate) > 3500 and current:
            chunks.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        chunks.append(current)

    for chunk in chunks:
        resp = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": chunk,
                "disable_web_page_preview": True
            },
            timeout=20
        )
        resp.raise_for_status()
        if not resp.json().get("ok"):
            raise RuntimeError("Telegram rechazó el mensaje")
    return True


def run_agent(agent_name, prompt):
    for provider in PROVIDERS:
        result = call_provider(provider, prompt)
        if result:
            date = datetime.now().strftime("%Y-%m-%d")
            folder = BASE / date / agent_name
            folder.mkdir(parents=True, exist_ok=True)

            file_path = folder / "resultado.md"
            file_path.write_text(result, encoding="utf-8")

            print(f"OK: {agent_name} generado con {provider['name']}")
            return result

    print(f"ERROR: ningún proveedor respondió para {agent_name}")
    return None


def main():
    date = datetime.now().strftime("%Y-%m-%d")
    day_folder = BASE / date
    day_folder.mkdir(parents=True, exist_ok=True)

    research = run_agent(
        "01_investigador",
        "Analizá señales de demanda, palabras clave buscadas en YouTube/Pinterest/Google y objeciones de compra para: "
        + ", ".join(RULES["business_focus"])
        + ". Priorizá 1 oportunidad principal del día puntuada de 0 a 100 (con recomendación APROBAR o INVESTIGAR MÁS) y 2 secundarias. "
        "Separá claramente evidencia de hipótesis y escribí 'dato no verificado' cuando no haya respaldo."
    )

    products = run_agent(
        "02_fabrica_productos",
        "Con base en esta investigación:\n"
        + (research or "Sin datos previos.")
        + "\n\nDiseñá mejoras de alto valor percibido para el producto priorizado hoy y prepará: "
        "1) 3 plantillas de mensajes de WhatsApp listas para copiar, "
        "2) 1 propuesta de servicio 'Llave en Mano / Setup Express' de alto ticket para ofrecer en la postventa, "
        "3) verificá que Turnia incluya siempre aviso de alcance 100% administrativo sin datos clínicos."
    )

    qa = run_agent(
        "03_auditor_qa",
        "Actuá como Auditor QA y Legal (Argentina: Ley 25.326 y Ley 24.240). "
        "Revisá el siguiente material y emití un veredicto explícito al inicio: [APROBADO] o [BLOQUEADO - CORREGIR]. "
        "Bloqueá si hay consejos médicos, recolección de datos clínicos en Turnia, promesas de dinero garantizado o spam en frío. Material:\n"
        + (products or "No hay material disponible.")
    )

    marketing = run_agent(
        "04_publicidad_captacion",
        "Creá piezas de tráfico orgánico (pull, cero spam en frío) basadas en:\n"
        + (products or "")
        + "\n\nEntregá: 2 guiones verticales de 25 segundos para Reels/TikTok/Shorts, "
        "1 descripción optimizada para Pin de Pinterest Business y 1 secuencia de 3 Estados de WhatsApp (Problema -> Demo -> CTA)."
    )

    closing = run_agent(
        "05_asistente_cierre",
        "Creá respuestas rápidas breves de WhatsApp Business para: precio, qué incluye, cómo hacer copia en Drive (/copy), "
        "formas de pago y oferta adicional de Configuración Express (alto ticket). "
        "Recordá derivar consultas clínicas a un profesional."
    )

    growth = run_agent(
        "06_director_crecimiento_rentabilidad",
        "Actuá como CFO y Director de Crecimiento de OMNIA Digital. "
        "Con base en lo generado hoy:\n"
        + (research or "")
        + "\n\nDefiní: 1) La acción comercial número 1 para ejecutar hoy en menos de 45 minutos desde el celular, "
        "2) Cómo empaquetar un servicio freelance B2B repetible usando estos agentes para cobrar entre AR$45.000 y AR$80.000/mes, "
        "3) Control estricto para mantener intactos los AR$100.000 de reserva hasta lograr 3 ventas reales aprobadas."
    )

    summary = {
        "fecha": date,
        "investigador": bool(research),
        "fabrica": bool(products),
        "qa": bool(qa),
        "marketing": bool(marketing),
        "cierre": bool(closing),
        "crecimiento_rentabilidad": bool(growth)
    }

    output_file = day_folder / "resumen.json"
    output_file.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    estado_agentes = "\n".join([f"- {k}: {'OK' if v else 'FALLO'}" for k, v in summary.items() if k != "fecha"])
    mensaje_telegram = (
        f"OMNIA DIGITAL — REPORTE DIARIO ({date})\n\n"
        f"ESTADO DE AGENTES:\n{estado_agentes}\n\n"
        f"=== 1. AUDITORÍA QA ===\n{(qa or 'Sin salida')[:1800]}\n\n"
        f"=== 2. ACCIÓN DEL DÍA (CFO) ===\n{(growth or 'Sin salida')[:2500]}\n\n"
        f"=== 3. GUIONES Y ESTADOS LISTOS ===\n{(marketing or 'Sin salida')[:3500]}\n\n"
        "Revisar antes de publicar. Cero spam en frío."
    )

    try:
        sent = send_telegram(mensaje_telegram)
        print("Telegram enviado:", sent)
    except Exception as exc:
        print("ERROR TELEGRAM:", type(exc).__name__, str(exc)[:300])


if __name__ == "__main__":
    main()
