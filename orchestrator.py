import json
import os
from datetime import datetime
from pathlib import Path

import requests

BASE = Path("output")
BASE.mkdir(exist_ok=True)

RULES = json.loads(Path("rules.json").read_text(encoding="utf-8"))

PROVIDERS = [
    {
        "name": "gemini",
        "url": "https://" + "://googleapis.com",
        "key": "GEMINI_API_KEY"
    },
    {
        "name": "groq",
        "url": "https://" + "://groq.com",
        "key": "GROQ_API_KEY"
    },
    {
        "name": "mistral",
        "url": "https://" + "api.mistral.ai/v1/chat/completions",
        "key": "MISTRAL_API_KEY"
    },
    {
        "name": "openrouter",
        "url": "https://" + "openrouter.ai/api/v1/chat/completions",
        "key": "OPENROUTER_API_KEY"
    }
]


def call_provider(provider, prompt):
    api_key = os.getenv(provider["key"])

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
        model_name = RULES["models"].get(provider["name"], "")
        if provider["name"] == "openrouter" and not model_name:
            model_name = "meta-llama/llama-3.3-70b-instruct:free"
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
        "Analizá dolores, tendencias y objeciones de compra para: "
        + ", ".join(RULES["business_focus"])
        + ". Devolvé: 3 dolores reales, 3 objeciones, 3 ángulos de venta y 3 ideas de contenido. No inventes datos."
    )

    products = run_agent(
        "02_fabrica_productos",
        "Mejorá los productos de OMNIA Digital. Proponé 3 mejoras concretas, "
        "5 mensajes de WhatsApp y 1 estructura de PDF para cada producto. "
        "No incluyas consejos médicos, diagnósticos ni promesas de resultados."
    )

    qa = run_agent(
        "03_auditor_qa",
        "Revisá el siguiente material como auditor de calidad. "
        "Buscá errores ortográficos, frases confusas, enlaces rotos, promesas falsas, "
        "riesgos legales y fórmulas incorrectas. Material:\n"
        + (products or "No hay material disponible.")
    )

    marketing = run_agent(
        "04_publicidad_captacion",
        "Creá 3 guiones de TikTok/Reels de máximo 25 segundos, "
        "1 post para LinkedIn, 1 post para grupos y 1 estado de WhatsApp. "
        "No publiques automáticamente. Incluí llamada a la acción y link de pago."
    )

    closing = run_agent(
        "05_asistente_cierre",
        "Creá respuestas breves para: precio, entrega, garantía, reembolso, "
        "formas de pago y compatibilidad. No prometas resultados, no inventes disponibilidad "
        "y derivá consultas clínicas a un profesional."
    )

    growth = run_agent(
        "06_director_crecimiento_rentabilidad",
        "Actuá como Director de Crecimiento y Asesor de Rentabilidad de OMNIA Digital. "
        "Evaluá qué producto tiene mayor potencial de caja rápida y proponé: "
        "1) 3 mejoras de oferta o bonos irresistibles para cerrar ventas hoy, "
        "2) 2 rubros vecinos rentables para replicar los kits si algo no tracciona, "
        "3) ajuste sugerido de precios en pesos según inflación argentina, "
        "4) auditoría estricta para cuidar los AR$100.000 de reserva hasta confirmar al menos 3 ventas reales. "
        "Contexto:\n"
        + (research or "Sin investigación disponible.")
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


if __name__ == "__main__":
    main()
