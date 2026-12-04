import os
import json
from pathlib import Path
from openpyxl import load_workbook
from config import RULES_FILE, SEGMENTS, u
from feeds import collect_external_data
from agents import run_agent, get_agent_status
from telegram_notify import send_telegram, send_telegram_file
from spreadsheet_factory import PRODUCTS, generate
from spreadsheet_qa import validate
from catalog import generate_catalog, BASE_CATALOG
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

PRICES = {
    "turnos": ("$20.000", "USD 15"), "presupuesto": ("$20.000", "USD 15"),
    "stock": ("$25.000", "USD 19"), "turnia": ("$25.000", "USD 19"),
    "caja": ("$28.000", "USD 22"), "belleza": ("$30.000", "USD 25"),
    "vencimientos": ("$22.000", "USD 17"), "deudores": ("$22.000", "USD 17"),
    "ingresos": ("$20.000", "USD 15"),
}

LANG_MAP = {
    "EN": {"Instrucciones": "Instructions", "Datos": "Data", "Resumen": "Summary", "Producto": "Product", "Público objetivo": "Target Audience", "Indicador": "Metric", "Resultado": "Result", "Fecha": "Date", "Concepto": "Concept", "Categoría": "Category", "Importe": "Amount", "Observaciones": "Notes", "Estado": "Status", "Cliente": "Client", "Servicio": "Service", "Hora": "Time", "Lote": "Batch", "Fecha de vencimiento": "Expiration Date", "Cantidad": "Quantity", "Días restantes": "Days Left", "Pagado": "Paid", "Saldo": "Balance", "Vencimiento": "Due Date", "Fuente": "Source", "Moneda": "Currency", "Medio de cobro": "Payment Method"},
    "PT": {"Instrucciones": "Instruções", "Datos": "Dados", "Resumen": "Resumo", "Producto": "Produto", "Público objetivo": "Público-alvo", "Indicador": "Indicador", "Resultado": "Resultado", "Fecha": "Data", "Concepto": "Conceito", "Categoría": "Categoria", "Importe": "Valor", "Observaciones": "Observações", "Estado": "Status", "Cliente": "Cliente", "Servicio": "Serviço", "Hora": "Hora", "Lote": "Lote", "Fecha de vencimiento": "Data de validade", "Cantidad": "Quantidade", "Días restantes": "Dias restantes", "Pagado": "Pago", "Saldo": "Saldo", "Vencimiento": "Vencimento", "Fuente": "Fonte", "Moneda": "Moeda", "Medio de cobro": "Forma de pagamento"},
}

def get_already_built():
    used = {i["rubro"] for i in BASE_CATALOG}
    out = Path("output")
    if out.exists():
        for f in out.rglob("*.xlsx"):
            for k, (title, _, _) in PRODUCTS.items():
                slug = title.lower().replace(" ", "_")
                if slug in f.name.lower():
                    used.add(k)
    return used

def translate_workbook(es_path, lang):
    wb = load_workbook(es_path)
    dic = LANG_MAP[lang]
    for ws in wb.worksheets:
        if ws.title in dic:
            ws.title = dic[ws.title]
        for row in ws.iter_rows():
            for cell in row:
                val = str(cell.value or "")
                if val in dic:
                    cell.value = dic[val]
                elif val.startswith("="):
                    cell.value = val.replace("Datos!", f"{dic['Datos']}!")
    new_path = es_path.with_name(es_path.stem + f"_{lang}.xlsx")
    wb.save(new_path)
    return new_path

def build_segment_prompt():
    a, b, c = SEGMENTS["mercosur"], SEGMENTS["freelance_b2b"], SEGMENTS["global_market"]
    return (
        "Analiza oportunidades en tres bloques (precios reales piso USD 15 / $20.000 ARS):\n"
        + "MERCOSUR: " + ", ".join(a["currencies"]) + ". " + ", ".join(a["focus"]) + "\n"
        + "FREELANCE B2B: " + ", ".join(b["include"]) + ". Excluir: " + ", ".join(b["exclude"]) + "\n"
        + "GLOBAL: " + ", ".join(c["platforms"]) + ". " + ", ".join(c["product_types"]) + "\n"
        + "Devolve oportunidades, palabras clave, objeciones y ángulos de venta reales sin prometer ingresos."
    )

def build_asset_prompt(research, pedido=""):
    extra = f"\nPEDIDO MANUAL PRIORITARIO: {pedido}\n" if pedido else ""
    return (
        "MOTOR 1: crea un activo digital útil (precio mínimo USD 15 / $20.000 ARS). Incluye nombre, público, contenido, descripción, 3 Pines y 2 guiones.\n"
        "MOTOR 2: propuesta B2B lista para revisión humana.\n"
        + extra + "Investigación:\n" + research
    )

def select_kind(text, pedido=""):
    text = text.lower()
    keys = {
        "vencimientos": ["vencimiento", "vencimientos", "lotes"],
        "deudores": ["deudores", "cuentas por cobrar", "cobranza", "fiado"],
        "ingresos": ["ingresos variables", "ingresos", "ventas diarias"],
        "belleza": ["belleza", "estética", "manicura", "peluquería"],
        "turnia": ["turnia", "psicólogo", "psicopedagogo", "salud", "terapias", "médicos"],
        "caja": ["caja diaria", "cierre de caja", "arqueo", "caja"],
        "stock": ["stock", "inventario"],
        "presupuesto": ["presupuesto", "gastos", "obra", "costos"],
        "turnos": ["turnos", "agenda", "citas", "reservas"],
    }
    if pedido:
        for kind, words in keys.items():
            if any(w in text for w in words):
                return kind
    used = get_already_built()
    available = [k for k in PRODUCTS if k not in used]
    for kind in available:
        if any(w in text for w in keys.get(kind, [])):
            return kind
    return available[0] if available else "vencimientos"

def main():
    pedido = os.getenv("PEDIDO_MANUAL", "").strip()
    system = RULES["system_prompt"]

    if pedido:
        research, asset = f"Pedido directo: {pedido}", f"Fabricación directa: {pedido}"
        qa = marketing = closing = growth = "Omitido en modo manual directo."
    else:
        external = collect_external_data()
        research = run_agent("01_investigador_segmentado", PROVIDERS, system, build_segment_prompt() + NL + external)
        asset = run_agent("02_fabrica_activos_y_propuestas", PROVIDERS, system, build_asset_prompt(research, pedido))
        qa = run_agent("03_auditor_qa", PROVIDERS, system, "Revisa utilidad, seguridad y errores:\n" + asset)
        marketing = run_agent("04_publicidad_captacion", PROVIDERS, system, "Crea contenido orgánico:\n" + asset)
        closing = run_agent("05_asistente_cierre", PROVIDERS, system, "Crea respuestas breves de WhatsApp:\n" + asset)
        growth = run_agent("06_director_crecimiento_rentabilidad", PROVIDERS, system, "Analiza oportunidades:\n" + research)

    kind = select_kind(pedido if pedido else (asset + " " + research), pedido)
    es_path = generate(kind)
    status, report_path = validate(es_path, kind)
    en_path = translate_workbook(es_path, "EN")
    pt_path = translate_workbook(es_path, "PT")

    p_ars, p_usd = PRICES.get(kind, ("$20.000", "USD 15"))
    item = {
        "name": PRODUCTS[kind][0], "type": "Planilla Excel", "rubro": kind,
        "audience": PRODUCTS[kind][1], "price_ars": p_ars, "price_usd": p_usd,
        "langs": "ES / EN / PT", "status": "Aprobado" if status == "EN REVISIÓN" else "En revisión",
        "path": str(es_path)
    }
    catalog_path, catalog_text = generate_catalog([item])
    agent_status = {"02_fabrica_activos_y_propuestas": "OK"} if pedido else get_agent_status()
    guardian = run_guardian(agent_status)

    if guardian["status"] != "CONTROLES BÁSICOS OK":
        alert = "OMNIA DIGITAL - ALERTA DEL GUARDIAN\n\nErrores:\n" + json.dumps(guardian["errors"], ensure_ascii=False)
        ok, clean = security_filter(alert)
        if ok:
            send_telegram(clean)
        raise SystemExit(1)

    report = (
        "OMNIA DIGITAL - REPORTE DIARIO\n\n=== INVESTIGACIÓN ===\n" + (research or "") + "\n\n"
        "=== ACTIVO Y PROPUESTA B2B ===\n" + (asset or "") + "\n\n"
        "=== MARKETING ===\n" + (marketing or "") + "\n\n"
        "=== CIERRE ===\n" + (closing or "") + "\n\n"
        "=== CRECIMIENTO ===\n" + (growth or "")
    )
    ok, clean = security_filter(report)
    if ok:
        send_telegram(clean)
        send_telegram(catalog_text)
        for p, tag in [(es_path, "ESPAÑOL"), (en_path, "ENGLISH"), (pt_path, "PORTUGUÊS")]:
            send_telegram_file(p, f"{PRODUCTS[kind][0]} ({tag}) — {p_ars} / {p_usd}")
    else:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
