from datetime import date
from pathlib import Path
import argparse
import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

PRODUCTS = {
    "caja": ("Caja diaria", "Comercios", [
        "Fecha", "Concepto", "Medio de pago", "Ingreso", "Egreso",
        "Saldo", "Observaciones"]),
    "stock": ("Control de stock", "Comercios", [
        "Producto", "Categoría", "Stock inicial", "Entradas",
        "Salidas", "Stock actual", "Stock mínimo"]),
    "vencimientos": ("Control de vencimientos", "Comercios", [
        "Producto", "Lote", "Fecha de vencimiento", "Cantidad",
        "Días restantes", "Estado"]),
    "presupuesto": ("Presupuesto", "Hogares y comercios", [
        "Concepto", "Categoría", "Presupuestado", "Real",
        "Diferencia", "Observaciones"]),
    "deudores": ("Control de deudores", "Comercios", [
        "Cliente", "Fecha", "Concepto", "Importe", "Pagado",
        "Saldo", "Vencimiento"]),
    "turnos": ("Control de turnos", "Servicios", [
        "Fecha", "Hora", "Cliente", "Servicio", "Estado",
        "Importe", "Observaciones"]),
    "belleza": ("OMNIA Kit Belleza", "Salones y estética", [
        "Fecha", "Hora", "Clienta", "Servicio", "Estado",
        "Seña", "Importe", "Medio de pago"]),
    "turnia": ("TURNIA Salud y Terapias", "Médicos, Psicólogos y Psicopedagogos", [
        "Fecha", "Hora", "Paciente", "Especialidad", "Modalidad",
        "Cobertura", "Estado", "Honorarios", "Medio de pago"]),
    "ingresos": ("Ingresos variables", "Hogares y trabajadores", [
        "Fecha", "Fuente", "Concepto", "Importe", "Moneda",
        "Medio de cobro", "Observaciones"]),
}

INSTRUCTIONS = [
    "Completá únicamente las celdas de entrada.",
    "No borres los encabezados ni las fórmulas.",
    "Las celdas calculadas se actualizan al abrir el archivo.",
    "Verificá los datos antes de tomar decisiones.",
    "Esta planilla es una herramienta de organización.",
    "No garantiza resultados comerciales ni financieros.",
]

def build_workbook(kind):
    if kind not in PRODUCTS:
        raise ValueError(f"Tipo desconocido: {kind}")

    title, audience, headers = PRODUCTS[kind]
    wb = Workbook()
    instructions = wb.active
    instructions.title = "Instrucciones"
    data = wb.create_sheet("Datos")
    summary = wb.create_sheet("Resumen")

    instructions.append(["Producto", title])
    instructions.append(["Público objetivo", audience])
    instructions.append([])
    for line in INSTRUCTIONS:
        instructions.append([line])

    data.append(headers)
    summary.append(["Indicador", "Resultado"])
    formulas = {
        "caja": [
            ["Total ingresos", "=SUM(Datos!D2:D101)"],
            ["Total egresos", "=SUM(Datos!E2:E101)"],
            ["Saldo", "=B2-B3"]],
        "stock": [
            ["Productos cargados", "=COUNTA(Datos!A2:A101)"],
            ["Unidades actuales", "=SUM(Datos!F2:F101)"],
            ["Bajo mínimo", '=COUNTIF(Datos!F2:F101,"<"&Datos!G2)']],
        "vencimientos": [
            ["Productos cargados", "=COUNTA(Datos!A2:A101)"],
            ["Unidades registradas", "=SUM(Datos!D2:D101)"]],
        "presupuesto": [
            ["Total presupuestado", "=SUM(Datos!C2:C101)"],
            ["Total real", "=SUM(Datos!D2:D101)"],
            ["Diferencia", "=B2-B3"]],
        "deudores": [
            ["Total adeudado", "=SUM(Datos!F2:F101)"],
            ["Total pagado", "=SUM(Datos!E2:E101)"]],
        "turnos": [
            ["Turnos registrados", "=COUNTA(Datos!A2:A101)"],
            ["Importe registrado", "=SUM(Datos!F2:F101)"]],
        "belleza": [
            ["Turnos registrados", "=COUNTA(Datos!A2:A101)"],
            ["Turnos confirmados", '=COUNTIF(Datos!E2:E101,"Confirmado")'],
            ["Señas cobradas", '=COUNTIF(Datos!F2:F101,"Sí")'],
            ["Facturación total", "=SUM(Datos!G2:G101)"]],
        "turnia": [
            ["Sesiones registradas", "=COUNTA(Datos!A2:A101)"],
            ["Sesiones Psicología", '=COUNTIF(Datos!D2:D101,"Psicólogo")'],
            ["Sesiones Psicopedagogía", '=COUNTIF(Datos!D2:D101,"Psicopedagogo")'],
            ["Honorarios totales", "=SUM(Datos!H2:H101)"]],
        "ingresos": [
            ["Total registrado", "=SUM(Datos!D2:D101)"],
            ["Registros", "=COUNTA(Datos!A2:A101)"]],
    }
    for row in formulas[kind]:
        summary.append(row)

    if kind in ("caja", "presupuesto", "deudores", "ingresos"):
        dv = DataValidation(type="decimal", operator="greaterThanOrEqual",
                            formula1=0, allow_blank=True)
        data.add_data_validation(dv)
        columns = {"caja": ["D", "E"], "presupuesto": ["C", "D"],
                   "deudores": ["D", "E"], "ingresos": ["D"]}[kind]
        for col in columns:
            dv.add(f"{col}2:{col}101")

    if kind == "turnos":
        dv = DataValidation(type="list",
            formula1='"Pendiente,Confirmado,Cancelado,Realizado"',
            allow_blank=True)
        data.add_data_validation(dv)
        dv.add("E2:E101")

    if kind == "belleza":
        validations = [
            ("D", '"Belleza,Estética,Manicura,Peluquería,Gabinetes"'),
            ("E", '"Pendiente,Confirmado,Cancelado,Realizado"'),
            ("F", '"Sí,No"'),
            ("H", '"Efectivo,Transferencia,Mercado Pago,Débito,Crédito"'),
        ]
        for col, opts in validations:
            dv = DataValidation(type="list", formula1=opts, allow_blank=True)
            data.add_data_validation(dv)
            dv.add(f"{col}2:{col}101")

    if kind == "turnia":
        validations = [
            ("D", '"Médico General,Pediatra,Psicólogo,Psicopedagogo,Otro"'),
            ("E", '"Presencial,Online,Híbrida"'),
            ("F", '"Obra Social,Particular,Prepaga"'),
            ("G", '"Pendiente,Confirmado,Cancelado,Realizado"'),
            ("I", '"Efectivo,Transferencia,Mercado Pago,Débito,Crédito"'),
        ]
        for col, opts in validations:
            dv = DataValidation(type="list", formula1=opts, allow_blank=True)
            data.add_data_validation(dv)
            dv.add(f"{col}2:{col}101")

    if kind == "stock":
        dv = DataValidation(type="whole", operator="greaterThanOrEqual",
                            formula1=0, allow_blank=True)
        data.add_data_validation(dv)
        for col in ("C", "D", "E", "G"):
            dv.add(f"{col}2:{col}101")

    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.sheet_view.showGridLines = False
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="17365D")
            cell.alignment = Alignment(wrap_text=True)
        for column in ws.columns:
            letter = column[0].column_letter
            width = min(max(
                max(len(str(c.value or "")) for c in column) + 2, 14), 32)
            ws.column_dimensions[letter].width = width

    return wb

def generate(kind, output_root="output", today=None):
    day = today or date.today().isoformat()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise ValueError("Fecha inválida: usar YYYY-MM-DD")
    title = PRODUCTS[kind][0]
    name = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    folder = Path(output_root) / day / "planillas"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}_{day}.xlsx"
    build_workbook(kind).save(path)
    return path

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tipo", choices=PRODUCTS)
    args = parser.parse_args()
    print(generate(args.tipo))
