from datetime import date
from pathlib import Path
from security import sanitize_text, security_filter

STATUSES = {"Borrador", "En revisión", "Aprobado", "Rechazado"}

BASE_CATALOG = [
    {"name": "OMNIA — PedidoPro Turnos", "type": "Planilla Excel", "rubro": "turnos", "audience": "Pedidos y turnos por WhatsApp", "price_ars": "$20.000", "price_usd": "USD 15", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
    {"name": "Control de Dinero 365", "type": "Planilla Excel", "rubro": "presupuesto", "audience": "Presupuesto anual y regla 50/30/20", "price_ars": "$20.000", "price_usd": "USD 15", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
    {"name": "OMNIA — Control de Stock", "type": "Planilla Excel", "rubro": "stock", "audience": "Inventario inteligente comercios", "price_ars": "$25.000", "price_usd": "USD 19", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
    {"name": "TURNIA — Salud y Terapias", "type": "Planilla Excel", "rubro": "turnia", "audience": "Médicos, Psicólogos y Psicopedagogos", "price_ars": "$25.000", "price_usd": "USD 19", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
    {"name": "OMNIA — Gestión Total Comercial", "type": "Planilla Excel", "rubro": "caja", "audience": "Caja diaria y control de negocio", "price_ars": "$28.000", "price_usd": "USD 22", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
    {"name": "OMNIA — Kit Belleza", "type": "Planilla + Bonus", "rubro": "belleza", "audience": "Estética + 20 Msj WA + 30 Prompts", "price_ars": "$30.000", "price_usd": "USD 25", "status": "Aprobado", "path": "Drive / Catálogo Base", "langs": "ES / EN / PT"},
]

def safe(value, limit=180):
    value = sanitize_text(value, limit)
    allowed, clean = security_filter(value)
    return clean if allowed else "[BLOQUEADO]"

def generate_catalog(items, output_root="output", today=None):
    day = today or date.today().isoformat()
    folder = Path(output_root) / day / "catalogo"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "catalogo_activos.md"

    all_items = list(BASE_CATALOG)
    existing_rubros = {i["rubro"] for i in all_items}

    for item in items:
        rubro = item.get("rubro", "")
        if rubro and rubro not in existing_rubros:
            all_items.append(item)
            existing_rubros.add(rubro)

    lines = [
        "# Catálogo Maestro — OMNIA Digital",
        f"Actualizado al: {day} | Total productos: {len(all_items)}",
        "",
        "| Producto | Rubro | Idiomas | ARS | USD | Estado |",
        "|---|---|---|---:|---:|---|",
    ]

    for item in all_items:
        status = item.get("status", "En revisión")
        if status not in STATUSES:
            status = "En revisión"
        fields = [
            safe(item.get("name", "Sin nombre")),
            safe(item.get("rubro", "General")),
            safe(item.get("langs", "ES / EN / PT")),
            safe(item.get("price_ars", "$20.000")),
            safe(item.get("price_usd", "USD 15")),
            status,
        ]
        lines.append("| " + " | ".join(fields) + " |")

    text = "\n".join(lines) + "\n"
    path.write_text(text, encoding="utf-8")
    return path, text
