import json
from config import RULES_FILE, SEGMENTS, u
from feeds import collect_external_data
from agents import run_agent
from telegram_notify import send_telegram

NL = chr(10)
RULES = json.loads(RULES_FILE.read_text(encoding="utf-8"))

PROVIDERS = [
    {
        "name": "gemini",
        "url": u("generativelanguage." + "googleapis" + ".com", "v1beta", "models", "gemini-2.5-flash:generateContent"),
        "key": "GEMINI_API_KEY",
        "model": ""
    },
    {
        "name": "groq",
        "url": u("api." + "groq" + ".com", "openai", "v1", "chat", "completions"),
        "key": "GROQ_API_KEY",
        "model": RULES["models"]["groq"]
    },
    {
        "name": "mistral",
        "url": u("api." + "mistral" + ".ai", "v1", "chat", "completions"),
        "key": "MISTRAL_API_KEY",
        "model": RULES["models"]["mistral"]
    },
    {
        "name": "openrouter",
        "url": u("openrouter" + ".ai", "api", "v1", "chat", "completions"),
        "key": "OPENROUTER_API_KEY",
        "model": "openrouter/free"
    }
]


def build_segment_prompt():
    mercosur = SEGMENTS["mercosur"]
    freelance = SEGMENTS["freelance_b2b"]
    global_market = SEGMENTS["global_market"]

    return (
        "Analiza oportunidades en tres bloques:" + NL + NL
        + "1. MERCOSUR" + NL
        + "Monedas: " + ", ".join(mercosur["currencies"]) + NL
        + "Enfoque: " + ", ".join(mercosur["focus"]) + NL + NL
        + "2. PORTALES FREELANCE B2B" + NL
        + "Incluir: " + ", ".join(freelance["include"]) + NL
        + "Excluir: " + ", ".join(freelance["exclude"]) + NL + NL
        + "3. MERCADO GLOBAL" + NL
        + "Plataformas: " + ", ".join(global_market["platforms"]) + NL
        + "Productos: " + ", ".join(global_market["product_types"]) + NL + NL
        + "Devolve:" + NL
        + "1. 5 oportunidades por segmento." + NL
        + "2. 5 palabras clave de busqueda." + NL
        + "3. 3 objeciones de compra." + NL
        + "4. 3 angulos de venta." + NL
        + "5. 3 productos digitales con potencial." + NL
        + "6. 3 proyectos freelance B2B compatibles (con enlace real si aparece en datos_externos)." + NL
        + "No inventes datos ni prometas ingresos."
    )


def build_asset_prompt(research):
    return (
        "Con base en la investigacion, crea DOS entregables:" + NL + NL
        + "MOTOR 1 - ACTIVO DIGITAL" + NL
        + "Crea un producto digital especifico y util (pack de prompts, plantilla Canva, Excel, Notion, CV ATS o checklist). "
        + "Inclui: nombre, publico, precio, contenido completo, descripcion para Gumroad y 3 Pines para Pinterest." + NL + NL
        + "MOTOR 2 - PROPUESTA COMERCIAL B2B" + NL
        + "Redacta una propuesta completa lista para copiar y postular hoy en un portal freelance. "
        + "Inclui: titulo, mensaje de postulacion, alcance, entregables, plazo, precio sugerido en USD y ARS, y preguntas para el cliente. "
        + "No incluyas programacion pesada ni promesas de resultados." + NL + NL
        + "Investigacion:" + NL + research
    )
