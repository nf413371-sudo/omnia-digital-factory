from pathlib import Path
from datetime import date
import argparse
import re
from openpyxl import load_workbook
from spreadsheet_factory import PRODUCTS

SENSITIVE = [
    re.compile(r"\b\d{22}\b"),
    re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b"),
    re.compile(r"(?i)\b(api[_ -]?key|token|password|contraseña|secret)\b"),
    re.compile(r"(?i)drive\.google\.com/.*/edit"),
]

PROMISES = [
    "ingresos garantizados", "ganancias garantizadas",
    "clientes garantizados", "resultados garantizados",
    "éxito asegurado", "dinero fácil",
]

def inspect(path, kind):
    errors = []
    path = Path(path)
    if not path.is_file():
        return ["El archivo no existe."]
    if path.suffix.lower() != ".xlsx":
        return ["El archivo no tiene extensión .xlsx."]

    try:
        wb = load_workbook(path, data_only=False)
        if wb.sheetnames != ["Instrucciones", "Datos", "Resumen"]:
            errors.append("Las hojas esperadas no están presentes.")
        if "Datos" not in wb.sheetnames or "Resumen" not in wb.sheetnames:
            return errors + ["Faltan hojas necesarias."]

        data = wb["Datos"]
        summary = wb["Resumen"]
        expected = PRODUCTS[kind][2]
        if [c.value for c in data[1]] != expected:
            errors.append("Los encabezados no coinciden con el tipo.")
        if not wb["Instrucciones"]["A1"].value:
            errors.append("Faltan instrucciones.")

        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    value = str(cell.value or "")
                    if "#REF!" in value.upper():
                        errors.append(f"Referencia rota: {ws.title}!{cell.coordinate}")
                    if cell.data_type == "f":
                        if not re.match(r"^=", value):
                            errors.append(f"Fórmula inválida: {cell.coordinate}")
                        if re.search(r"\[[^\]]+\]", value):
                            errors.append(f"Referencia externa: {cell.coordinate}")
                    for pattern in SENSITIVE:
                        if pattern.search(value):
                            errors.append(f"Posible dato sensible: {ws.title}!{cell.coordinate}")
                    if any(p in value.lower() for p in PROMISES):
                        errors.append(f"Promesa exagerada: {ws.title}!{cell.coordinate}")

        formulas = [c.value for row in summary.iter_rows()
                    for c in row if c.data_type == "f"]
        if not formulas:
            errors.append("No se encontraron fórmulas en Resumen.")

        wb.close()
        load_workbook(path, read_only=True).close()
    except Exception as exc:
        errors.append(f"No se pudo abrir o leer el archivo: {type(exc).__name__}")

    return sorted(set(errors))

def validate(path, kind, output_root="output"):
    path = Path(path)
    errors = inspect(path, kind)
    day = date.today().isoformat()
    folder = Path(output_root) / day / "qa"
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / "reporte_qa.md"

    if errors:
        if path.exists():
            path.unlink()
        report.write_text(
            "# QA — RECHAZADA\n\n" +
            "\n".join(f"- {e}" for e in errors),
            encoding="utf-8")
        return "RECHAZADA", report

    report.write_text(
        "# QA — EN REVISIÓN\n\n"
        "- Archivo existente y legible.\n"
        "- Estructura y encabezados verificados.\n"
        "- Fórmulas y contenido revisados.\n"
        "- Pendiente de aprobación humana.\n",
        encoding="utf-8")
    return "EN REVISIÓN", report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archivo")
    parser.add_argument("tipo", choices=PRODUCTS)
    args = parser.parse_args()
    status, report = validate(args.archivo, args.tipo)
    print(status, report)
