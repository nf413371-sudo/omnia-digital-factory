import json
import os
import re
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


def security_filter(text):
    if not text:
        return ""
    patterns = [
        (r"AIza[0-9A-Za-z\-_]{35}", "[CLAVE_BLOQUEADA]"),
        (r"gsk_[0-9A-Za-z]{40,}", "[CLAVE_BLOQUEADA]"),
        (r"sk-[0-9A-Za-z\-_]{20,}", "[CLAVE_BLOQUEADA]"),
        (r"\d{8,10}:[A-Za-z0-9_-]{30,}", "[TOKEN_BLOQUEADO]"),
        (r"\b\d{22}\b", "[CBU_BLOQUEADO]"),
        (r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", "[EMAIL_BLOQUEADO]"),
        (r"docs\.google\.com/[^\s)]+/edit[^\s)]*", "[LINK_EDIT_BLOQUEADO_USAR_COPY]")
    ]
    cleaned = text
    for pat, replacement in patterns:
        cleaned = re.sub(pat, replacement, cleaned)
    return cleaned


def call_provider(provider, prompt):
    api_key = os.getenv(provider["key"], "").strip()
    if not api_key:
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
        model_name = "openrouter/free" if provider["name"] == "openrouter" else RULES["models"].get(provider["name"], "")
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": RULES["system_prompt"]},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.4
        }

    try:
        response = requests.post(provider["url"], headers=headers, json=payload, timeout=50)
        response.raise_for_status()
        data = response.json()

        if provider["name"] == "gemini":
            return next(iter(data["candidates"]))["content"]["parts"][0]["text"]

        return next(iter(data["choices"]))["message"]["content"]
    except Exception as error:
        print(f"[{provider['name']}] Error: {error}")
        return None


def send_telegram(text):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return False

    if token.lower().startswith("bot"):
        token = token[3:]

    safe_text = security_filter(text)
    url = H + "api.telegram.org/bot" + token + "/sendMessage"

    chunks = []
    current = ""
    for paragraph in safe_text.split("\n"):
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
            json={"chat_id": chat_id, "text": chunk, "disable_web_page_preview": True},
            timeout=20
        )
        resp.raise_for_status()
    return True


def run_agent(agent_name, prompt):
    for provider in PROVIDERS:
        result = call_provider(provider, prompt)
        if result:
            safe_result = security_filter(result)
            date = datetime.now().strftime("%Y-%m-%d")
            folder = BASE / date / agent_name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "resultado.md").write_text(safe_result, encoding="utf-8")
            print(f"OK: {agent_name} con {provider['name']}")
            return safe_result
    return None


def main():
    date = datetime.now().strftime("%Y-%m-%d")
    day_folder = BASE / date
    day_folder.mkdir(parents=True, exist_ok=True)

    research = run_agent(
        "01_investigador",
        "Actuás como Investigador de Demanda de OMNIA Digital con DOBLE MOTOR DE INGRESOS. "
        "No inventes volúmenes de búsqueda ni ventas; escribí 'dato no verificado' si no hay respaldo. "
        "Separá siempre Evidencia observada, Hipótesis y Recomendación.\n\n"
        "Segmentá el reporte diario en exactamente estos 3 BLOQUES:\n"
        "BLOQUE 1 — MERCOSUR (Argentina, Brasil, Uruguay, Paraguay, Chile — monedas ARS, BRL, UYU, CLP, USD): "
        "Necesidades urgentes en comercios, estética, salud administrativa (sin datos clínicos) y pymes sobre turnos, caja, stock, vencimientos y WhatsApp.\n"
        "BLOQUE 2 — PORTALES FREELANCE B2B (Upwork, Fiverr, Workana, Freelancer, Malt, LinkedIn): "
        "Detectá tipos de proyectos publicados con presupuesto en español, portugués o inglés que pidan Google Sheets, Excel, plantillas Canva, flujos de WhatsApp Business o sistemas administrativos simples. "
        "DESCARTÁ automáticamente proyectos que exijan programación pesada o software de escritorio.\n"
        "BLOQUE 3 — MERCADO GLOBAL (Gumroad / Etsy / Pinterest — EE.UU. y España): "
        "Búsquedas recurrentes de plantillas editables y sistemas administrativos en inglés y español.\n\n"
        "Puntuá cada oportunidad de 0 a 100 (Demanda 30, Urgencia 20, Diferenciación 15, Facilidad 15, Internacional 10, Margen 10) "
        "y marcá al final la ÚNICA oportunidad ganadora de hoy (APROBAR)."
    )

    products_and_freelance = run_agent(
        "02_fabrica_productos",
        "Con base en esta investigación:\n"
        + (research or "Sin investigación.")
        + "\n\nEntregá dos activos listos para usar desde el celular:\n"
        "1) MOTOR 1 (Producto Digital 24/7): Estructura exacta del activo o mejora aprobada (pestañas de Sheets/Excel o páginas Canva) + ficha lista en Español e Inglés.\n"
        "2) MOTOR 2 (Proyecto Freelance B2B): Redactá una PROPUESTA COMERCIAL COMPLETA lista para copiar y postular en Workana/Upwork/Freelancer/LinkedIn "
        "para el proyecto B2B detectado hoy (mostrando entregable claro, plazo de 48-72h y precio sugerido en USD y ARS, sin prometer resultados falsos)."
    )

    qa = run_agent(
        "03_auditor_qa",
        "Actuá como Auditor QA y Seguridad de OMNIA Digital (Argentina Ley 25.326 y Ley 24.240). "
        "Emití veredicto explícito al inicio: [APROBADO] o [BLOQUEADO - CORREGIR]. "
        "Verificá que no haya consejos médicos ni datos clínicos, que no se prometan ganancias garantizadas, que los enlaces de Google usen /copy y nunca /edit, y que las propuestas freelance sean realistas y éticas:\n"
        + (products_and_freelance or "Sin material.")
    )

    marketing = run_agent(
        "04_publicidad_captacion",
        "Creá piezas de captación orgánica (tráfico pull, cero spam en frío) para:\n"
        + (products_and_freelance or "")
        + "\n\nEntregá: 1) 2 Pines SEO para Pinterest Business (título, descripción y texto en imagen), "
        "2) 1 guion vertical de 25 segundos para Reels/Shorts/TikTok, "
        "3) 1 secuencia de 3 Estados de WhatsApp."
    )

    closing = run_agent(
        "05_asistente_cierre",
        "Prepará respuestas rápidas de WhatsApp Business para vender tanto el producto digital como el servicio freelance a medida: "
        "1) Qué incluye, 2) Cómo se entrega (/copy o archivo descargable), 3) Alcance del servicio personalizado y tiempos de entrega."
    )

    growth = run_agent(
        "06_director_crecimiento_rentabilidad",
        "Actuá como CFO y Director de Crecimiento de OMNIA Digital.\n"
        "Con base en lo generado hoy:\n"
        + (research or "")
        + "\n\nDefiní: 1) La acción número 1 para ejecutar hoy en menos de 45 minutos desde el Z Flip 4 (eligiendo entre publicar un producto o enviar la propuesta freelance), "
        "2) Cálculo neto de margen en ARS y USD, "
        "3) Control estricto de que los AR$100.000 de reserva siguen intactos hasta lograr 3 ventas reales aprobadas."
    )

    summary = {
        "fecha": date,
        "investigador": bool(research),
        "fabrica_y_freelance": bool(products_and_freelance),
        "qa_seguridad": bool(qa),
        "marketing": bool(marketing),
        "cierre": bool(closing),
        "cfo": bool(growth)
    }
    (day_folder / "resumen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    mensaje_telegram = (
        f"OMNIA DIGITAL — DOBLE MOTOR ({date})\n\n"
        f"=== 1. INVESTIGADOR (MERCOSUR / FREELANCE / GLOBAL) ===\n{(research or '')[:3000]}\n\n"
        f"=== 2. AUDITORÍA QA Y SEGURIDAD ===\n{(qa or '')[:1200]}\n\n"
        f"=== 3. PRODUCTO Y PROPUESTA FREELANCE LISTA ===\n{(products_and_freelance or '')[:3200]}\n\n"
        f"=== 4. ACCIÓN DEL DÍA (CFO) ===\n{(growth or '')[:2000]}\n\n"
        f"=== 5. PINTEREST Y GUIONES ===\n{(marketing or '')[:2000]}"
    )

    try:
        send_telegram(mensaje_telegram)
    except Exception as exc:
        print("ERROR TELEGRAM:", exc)


if __name__ == "__main__":
    main()
