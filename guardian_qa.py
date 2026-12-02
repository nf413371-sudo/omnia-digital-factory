from pathlib import Path
import ast
import json
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
REQUIRED = [
    "config.py", "security.py", "feeds.py", "ai_client.py",
    "agents.py", "agents_runner.py", "telegram_notify.py",
    "spreadsheet_factory.py", "spreadsheet_qa.py", "catalog.py",
    "guardian_qa.py", "rules.json", "requirements.txt"
]

def check_files():
    errors = []
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            errors.append("Falta archivo: " + name)
    return errors

def check_python():
    errors, warnings = [], []
    for path in ROOT.glob("*.py"):
        try:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=path.name)
            if len(source.splitlines()) > 160:
                warnings.append(path.name + ": supera 160 líneas")
        except (SyntaxError, UnicodeError):
            errors.append(path.name + ": error de sintaxis o lectura")
    return errors, warnings

def check_config():
    errors = []
    try:
        json.loads((ROOT / "rules.json").read_text(encoding="utf-8"))
    except Exception:
        errors.append("rules.json no contiene JSON válido")
    try:
        requirements = (ROOT / "requirements.txt").read_text(
            encoding="utf-8").lower()
        for package in ("requests", "feedparser", "openpyxl"):
            if package not in requirements:
                errors.append("Falta dependencia: " + package)
    except OSError:
        errors.append("No se pudo leer requirements.txt")
    return errors

def check_excels():
    errors = []
    if not OUTPUT.exists():
        return errors
    for path in OUTPUT.rglob("*.xlsx"):
        try:
            wb = load_workbook(path, read_only=True, data_only=False)
            if wb.sheetnames != ["Instrucciones", "Datos", "Resumen"]:
                errors.append(str(path.relative_to(ROOT)) +
                              ": estructura de hojas incorrecta")
            wb.close()
        except Exception:
            errors.append(str(path.relative_to(ROOT)) +
                          ": archivo Excel ilegible")
    return errors

def run_guardian(agent_status=None):
    py_errors, warnings = check_python()
    errors = check_files() + py_errors + check_config() + check_excels()
    statuses = agent_status or {}
    failed = [name for name, status in statuses.items() if status != "OK"]
    if failed:
        errors.append("Agentes con problemas: " + ", ".join(failed))
    result = {
        "guardian": "OMNIA Guardian QA",
        "status": "ALERTA" if errors else "CONTROLES BÁSICOS OK",
        "errors": errors,
        "warnings": warnings,
        "agents": statuses
    }
    folder = OUTPUT / "guardian"
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / "reporte_guardian.json"
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    return result

if __name__ == "__main__":
    print(json.dumps(run_guardian(), ensure_ascii=False, indent=2))
