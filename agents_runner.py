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
        + "Investigacion:" + NL + research)

def build_qa_prompt(asset):
    return (
        "Revisa el siguiente material como auditor de calidad y seguridad (Ley 25.326 y 24.240). "
        "Busca errores ortograficos, contenido generico, enlaces con /edit, consejos medicos, promesas falsas y formulas incorrectas. "
        "Si el contenido no es util, especifico o seguro, indicalo al inicio con [BLOQUEADO - CORREGIR]; si pasa, pone [APROBADO]:" + NL
        + asset
    )


def build_marketing_prompt(asset):
    return (
        "Crea contenido de captacion organica para el siguiente activo digital:" + NL
        + "1. 3 Pines SEO para Pinterest." + NL
        + "2. 2 guiones de TikTok/Reels." + NL
        + "3. 1 post para LinkedIn." + NL
        + "4. 1 estado de WhatsApp." + NL
        + "No publiques automaticamente ni prometas resultados garantizados." + NL + NL
        + "Activo:" + NL + asset
    )


def build_closing_prompt(asset):
    return (
        "Crea respuestas breves de WhatsApp Business para: precio, entrega (/copy o archivo), compatibilidad, "
        "reembolso, actualizaciones y formas de pago (Mercado Pago / Gumroad). No prometas ingresos garantizados." + NL + NL
        + "Activo:" + NL + asset
    )


def build_growth_prompt(research, asset):
    return (
        "Hace un reporte de rentabilidad (CFO) para OMNIA Digital." + NL
        + "Analiza que activos y servicios tienen mas potencial hoy en menos de 45 min desde el celular." + NL
        + "Propone: 3 nuevos productos, 2 para eliminar, 1 ajuste de precios y 1 estrategia de crecimiento." + NL
        + "Protege intacta la reserva de AR$100.000 hasta validar 3 ventas reales." + NL + NL
        + "Investigacion:" + NL + research + NL + NL
        + "Activo:" + NL + asset
    )


def main():
    external_data = collect_external_data()
    research_prompt = build_segment_prompt() + NL + NL + external_data
    system_prompt = RULES["system_prompt"]

    research = run_agent("01_investigador_segmentado", PROVIDERS, system_prompt, research_prompt)
    asset = run_agent("02_fabrica_activos_y_propuestas", PROVIDERS, system_prompt, build_asset_prompt(research))
    qa = run_agent("03_auditor_qa", PROVIDERS, system_prompt, build_qa_prompt(asset))
    marketing = run_agent("04_publicidad_captacion", PROVIDERS, system_prompt, build_marketing_prompt(asset))
    closing = run_agent("05_asistente_cierre", PROVIDERS, system_prompt, build_closing_prompt(asset))
    growth = run_agent("06_director_crecimiento_rentabilidad", PROVIDERS, system_prompt, build_growth_prompt(research, asset))

    report = (
        "OMNIA DIGITAL - REPORTE DIARIO (DOBLE MOTOR + INTERNET REAL)" + NL + NL
        + f"Investigador: {'OK' if research else 'FALLO'} | Fabrica/B2B: {'OK' if asset else 'FALLO'} | QA: {'OK' if qa else 'FALLO'}" + NL
        + f"Publicidad: {'OK' if marketing else 'FALLO'} | Cierre: {'OK' if closing else 'FALLO'} | CFO: {'OK' if growth else 'FALLO'}" + NL + NL
        + "=== AUDITORIA QA ===" + NL + (qa or "")[:600] + NL + NL
        + "=== ACTIVO Y PROPUESTA FREELANCE B2B LISTA ===" + NL + (asset or "")[:1600] + NL + NL
        + "=== GUIONES Y PINES PARA PUBLICAR HOY ===" + NL + (marketing or "Sin guiones hoy.")[:1300]
    )

    send_telegram(report)


if __name__ == "__main__":
    main()
