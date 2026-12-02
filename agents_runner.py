import os
import json
from datetime import date
from config import RULES_FILE, SEGMENTS, u
from feeds import collect_external_data
from agents import run_agent, get_agent_status
from telegram_notify import send_telegram
from spreadsheet_factory import PRODUCTS, generate
from spreadsheet_qa import validate
from catalog import generate_catalog
from guardian_qa import run_guardian
from security import security_filter

NL = chr(10)
RULES = json.loads(RULES_FILE.read_text(encoding="utf-8"))

PROVIDERS = [
    {"name": "gemini", "url": u("generativelanguage." + "googleapis" + ".com", "v1beta", "models", "gemini-2.5-flash:generateContent"), "key": "GEMINI_API_KEY", "model": ""},
    {"name": "groq", "url": u("api." + "groq" + ".com", "openai", "v1", "chat", "completions"), "key": "GROQ_API_KEY", "model": RULES["models"]["groq"]},
    {"name": "mistral", "url": u("api." + "mistral" + ".ai", "v1", "chat", "completions"), "key": "MISTRAL_API_KEY", "model": RULES["models"]["mistral"]},
    {"name": "openrouter", "url": u("openrouter" + ".ai", "api", "v1", "chat", "completions"), "key": "OPENROUTER_API_KEY", "model": "openrouter/free"}
]

def build_segment_prompt():
    a, b, c = SEGMENTS["mercosur"], SEGMENTS["freelance_b2b"], SEGMENTS["global_market"]
    return (
        "Analiza oportunidades en tres bloques:\n"
        + "MERCOSUR: " + ", ".join(a["currencies"]) + ". "
        + ", ".join(a["focus"]) + "\n"
        + "FREELANCE B2B: " + ", ".join(b["include"]) + ". "
        + "Excluir: " + ", ".join(b["exclude"]) + "\n"
        + "GLOBAL: " + ", ".join(c["platforms"]) + ". "
        + ", ".join(c["product_types"]) + "\n"
        + "Devolve oportunidades, palabras clave, objeciones, "
        + "ángulos de venta y proyectos compatibles con enlaces reales. "
        + "No inventes datos ni prometas ingresos."
    )

def build_asset_prompt(research, pedido_manual=""):
    instruccion_extra = ""
    if pedido_manual:
        instruccion_extra = (
            "\nATENCIÓN - PEDIDO MANUAL PRIORITARIO DEL OPERADOR:\n"
            + pedido_manual + "\n"
            + "Centra el MOTOR 1 y el MOTOR 2 exclusivamente en resolver este pedido puntual.\n"
        )
    return (
        "MOTOR 1: crea un activo digital específico y útil. "
        "Incluye nombre, público, contenido completo, precio sugerido, "
        "descripción comercial, 3 Pines y 2 guiones TikTok/Reels.\n"
        "MOTOR 2: prepara propuesta B2B lista para revisión humana: "
        "título, mensaje, alcance, entregables, plazo, precio y preguntas. "
        "Prioriza Excel, Sheets, Canva, data entry y asistencia virtual. "
        "No postules ni prometas resultados.\n"
        + instruccion_extra
        + "Investigación:\n" + research
    )

def select_kind(text):
    text = text.lower()
    keys = {
        "caja": ["caja diaria", "cierre de caja", "arqueo", "caja"],
        "stock": ["stock", "inventario"],
        "vencimientos": ["vencimiento", "vencimientos", "fecha de vencimiento", "lotes"],
        "presupuesto": ["presupuesto", "gastos", "obra", "costos"],
        "deudores": ["deudores", "cuentas por cobrar", "cobranza", "cobros", "fiado"],
        "turnos": ["turnos", "agenda", "citas", "reservas", "pedidos"],
        "ingresos": ["ingresos variables", "ingresos", "ventas diarias", "facturación"],
    }
    for kind, words in keys.items():
        if any(word in text for word in words):
            return kind
    return "presupuesto"

def make_spreadsheet(asset, research, pedido_manual=""):
    fuente = pedido_manual if pedido_manual else (asset + " " + research)
    kind = select_kind(fuente)
    path = generate(kind)
    status, report = validate(path, kind)
    return kind, path, status, report

def main():
    pedido_manual = os.getenv("PEDIDO_MANUAL", "").strip()
    external = collect_external_data()
    system = RULES["system_prompt"]
    research = run_agent("01_investigador_segmentado", PROVIDERS,
                         system, build_segment_prompt() + NL + external)
    asset = run_agent("02_fabrica_activos_y_propuestas", PROVIDERS,
                      system, build_asset_prompt(research, pedido_manual))
    qa = run_agent("03_auditor_qa", PROVIDERS, system,
                   "Revisa utilidad, seguridad, errores y promesas falsas:\n" + asset)
    marketing = run_agent("04_publicidad_captacion", PROVIDERS, system,
                          "Crea contenido orgánico sin publicar automáticamente:\n" + asset)
    closing = run_agent("05_asistente_cierre", PROVIDERS, system,
                        "Crea respuestas breves de WhatsApp para el activo:\n" + asset)
    growth = run_agent("06_director_crecimiento_rentabilidad", PROVIDERS, system,
                       "Analiza oportunidades sin prometer resultados ni usar la reserva:\n" + research)

    kind, path, status, report_path = "", "", "NO GENERADA", ""
    if asset:
        try:
            kind, path, status, report_path = make_spreadsheet(asset, research, pedido_manual)
        except Exception:
            status = "RECHAZADA"
            report_path = "Error de generación o validación."

    item = {
        "name": PRODUCTS.get(kind, ("Activo digital",))[0],
        "type": "Planilla Excel",
        "rubro": kind or "Pendiente",
        "audience": "Comercios y servicios",
        "price_ars": "A definir",
        "price_usd": "A definir",
        "status": "En revisión" if status == "EN REVISIÓN" else "Rechazado",
        "path": str(path) if path else "No generado",
        "demand_score": 0
    }
    catalog_path = generate_catalog([item])
    guardian = run_guardian(get_agent_status())

    encabezado = "OMNIA DIGITAL - REPORTE DIARIO"
    if pedido_manual:
        encabezado += f" [PEDIDO MANUAL: {pedido_manual}]"

    report = (
        encabezado + "\n\n"
        "=== INVESTIGACIÓN ===\n" + (research or "Sin resultado") + "\n\n"
        "=== ACTIVO DIGITAL Y PROPUESTA B2B ===\n" + (asset or "Sin resultado") + "\n\n"
        "=== QA DE CONTENIDO ===\n" + (qa or "Sin resultado") + "\n\n"
        "=== PLANILLA EXCEL ===\n"
        + f"Tipo: {kind}\nEstado: {status}\nArchivo: {path}\nQA: {report_path}\n"
        + f"Catálogo: {catalog_path}\n\n"
        "=== MARKETING ===\n" + (marketing or "Sin resultado") + "\n\n"
        "=== CIERRE ===\n" + (closing or "Sin resultado") + "\n\n"
        "=== CRECIMIENTO ===\n" + (growth or "Sin resultado") + "\n\n"
        "=== OMNIA GUARDIAN QA ===\n"
        + "Estado: " + guardian["status"] + "\n"
        + "Errores: " + json.dumps(guardian["errors"], ensure_ascii=False) + "\n"
        + "Advertencias: " + json.dumps(guardian["warnings"], ensure_ascii=False) + "\n\n"
        "=== ESTADO DE AGENTES ===\n"
        + json.dumps(get_agent_status(), ensure_ascii=False)
    )

    if guardian["status"] != "CONTROLES BÁSICOS OK":
        alert = (
            "OMNIA DIGITAL - ALERTA DEL GUARDIAN\n\n"
            "EJECUCIÓN DETENIDA POR CONTROLES DE CALIDAD.\n\n"
            "Errores:\n"
            + json.dumps(guardian["errors"], ensure_ascii=False)
            + "\n\nAdvertencias:\n"
            + json.dumps(guardian["warnings"], ensure_ascii=False)
        )
        approved, clean = security_filter(alert)
        if approved:
            send_telegram(clean)
        print("OMNIA DETENIDA: el Guardian detectó errores.")
        raise SystemExit(1)

    approved, clean = security_filter(report)
    if approved:
        send_telegram(clean)
    else:
        print("Reporte bloqueado por seguridad.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
