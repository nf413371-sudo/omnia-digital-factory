from openpyxl import load_workbook

DICT = {
    "EN": {
        "Instrucciones": "Instructions", "Datos": "Data", "Resumen": "Summary",
        "Producto": "Product", "Público objetivo": "Target Audience",
        "Indicador": "Metric", "Resultado": "Result", "Fecha": "Date",
        "Concepto": "Concept", "Categoría": "Category", "Importe": "Amount",
        "Observaciones": "Notes", "Estado": "Status", "Cliente": "Client",
        "Servicio": "Service", "Hora": "Time", "Lote": "Batch",
        "Fecha de vencimiento": "Expiration Date", "Cantidad": "Quantity",
        "Días restantes": "Days Left", "Pagado": "Paid", "Saldo": "Balance",
        "Vencimiento": "Due Date", "Fuente": "Source", "Moneda": "Currency",
        "Medio de cobro": "Payment Method", "Comercios": "Retail & Small Businesses",
        "Productos cargados": "Products logged", "Unidades registradas": "Registered units",
        "Control de deudores": "Accounts Receivable Tracker",
        "Ingresos variables": "Variable Income Tracker",
        "Control de vencimientos": "Expiration Date Tracker",
        "Completá únicamente las celdas de entrada.": "Fill in input cells only.",
        "No borres los encabezados ni las fórmulas.": "Do not delete headers or formulas.",
        "Las celdas calculadas se actualizan al abrir el archivo.": "Calculated cells update when opening the file.",
        "Verificá los datos antes de tomar decisiones.": "Verify your data before making decisions.",
        "Esta planilla es una ferramenta de organización.": "This spreadsheet is an organizational tool.",
        "Esta planilla es una herramienta de organización.": "This spreadsheet is an organizational tool.",
        "No garantiza resultados comerciales ni financieros.": "Does not guarantee commercial or financial results.",
        "Total cobrado": "Total collected", "Total pendiente": "Total pending",
        "Registros cargados": "Logged records", "Total registrado": "Total recorded",
    },
    "PT": {
        "Instrucciones": "Instruções", "Datos": "Dados", "Resumen": "Resumo",
        "Producto": "Produto", "Público objetivo": "Público-alvo",
        "Indicador": "Indicador", "Resultado": "Resultado", "Fecha": "Data",
        "Concepto": "Conceito", "Categoría": "Categoria", "Importe": "Valor",
        "Observaciones": "Observações", "Estado": "Status", "Cliente": "Cliente",
        "Servicio": "Serviço", "Hora": "Hora", "Lote": "Lote",
        "Fecha de vencimiento": "Data de validade", "Cantidad": "Quantidade",
        "Días restantes": "Dias restantes", "Pagado": "Pago", "Saldo": "Saldo",
        "Vencimiento": "Vencimento", "Fuente": "Fonte", "Moneda": "Moeda",
        "Medio de cobro": "Forma de pagamento", "Comercios": "Comércios",
        "Productos cargados": "Produtos cadastrados", "Unidades registradas": "Unidades registradas",
        "Control de deudores": "Controle de Devedores",
        "Ingresos variables": "Controle de Receitas Variáveis",
        "Control de vencimientos": "Controle de Validade",
        "Completá únicamente las celdas de entrada.": "Preencha apenas as células de entrada.",
        "No borres los encabezados ni las fórmulas.": "Não apague os cabeçalhos nem as fórmulas.",
        "Las celdas calculadas se actualizan al abrir el archivo.": "As células calculadas são atualizadas ao abrir o arquivo.",
        "Verificá los datos antes de tomar decisiones.": "Verifique os dados antes de tomar decisões.",
        "Esta planilla es una herramienta de organización.": "Esta planilha é uma ferramenta de organização.",
        "No garantiza resultados comerciales ni financieros.": "Não garante resultados comerciais nem financeiros.",
        "Total cobrado": "Total recebido", "Total pendiente": "Total pendente",
        "Registros cargados": "Registros cadastrados", "Total registrado": "Total registrado",
    },
}


def translate_workbook(es_path, lang):
    wb = load_workbook(es_path)
    dic = DICT[lang]
    for ws in wb.worksheets:
        if ws.title in dic:
            ws.title = dic[ws.title]
        for row in ws.iter_rows():
            for cell in row:
                val = str(cell.value or "").strip()
                if val in dic:
                    cell.value = dic[val]
                elif val.startswith("="):
                    cell.value = val.replace("Datos!", f"{dic['Datos']}!")
    new_path = es_path.with_name(es_path.stem + f"_{lang}.xlsx")
    wb.save(new_path)
    return new_path
