from datetime import date
from pathlib import Path
from security import sanitize_text, security_filter

STATUSES = {"Borrador", "En revisión", "Aprobado", "Rechazado"}

def safe(value, limit=180):
    value = sanitize_text(value, limit)
    allowed, clean = security_filter(value)
    return clean if allowed else "[BLOQUEADO]"

def generate_catalog(items, output_root="output", today=None):
    day = today or date.today().isoformat()
    folder = Path(output_root) / day / "catalogo"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "catalogo_activos.md"

    ordered = sorted(
        items,
        key=lambda item: float(item.get("demand_score", 0)),
        reverse=True)

    lines = [
        "# Catálogo de activos digitales",
        "",
        f"Fecha de creación: {day}",
        "",
        "Ordenado por demanda detectada. Precios sujetos a revisión.",
        "",
        "| Nombre | Tipo | Rubro | Público | Precio ARS | Precio USD | Estado | Ruta | Fecha |",
        "|---|---|---|---|---:|---:|---|---|---|",
    ]

    for item in ordered:
        status = item.get("status", "Borrador")
        if status not in STATUSES:
            status = "Borrador"

        fields = [
            safe(item.get("name", "Sin nombre")),
            safe(item.get("type", "Sin tipo")),
            safe(item.get("rubro", "Sin rubro")),
            safe(item.get("audience", "Sin definir")),
            safe(item.get("price_ars", "A definir")),
            safe(item.get("price_usd", "A definir")),
            status,
            safe(item.get("path", "Pendiente"), 300),
            day,
        ]
        lines.append("| " + " | ".join(fields) + " |")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
