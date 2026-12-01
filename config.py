from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
INPUT_DIR = BASE_DIR / "inputs"
RULES_FILE = BASE_DIR / "rules.json"

OUTPUT_DIR.mkdir(exist_ok=True)
INPUT_DIR.mkdir(exist_ok=True)


def u(*parts):
    return "https:" + "//" + "/".join(parts)


FEEDS = {
    "freelancer_excel": u("www." + "freelancer" + ".com", "rss", "projects", "excel.xml"),
    "freelancer_sheets": u("www." + "freelancer" + ".com", "rss", "projects", "google-sheets.xml"),
    "freelancer_admin": u("www." + "freelancer" + ".com", "rss", "projects", "data-entry.xml"),
    "remotive_admin": u("remotive" + ".com", "api", "remote-jobs?category=business"),
    "google_trends_ar": u("trends." + "google" + ".com", "trending", "rss?geo=AR")
}

SEGMENTS = {
    "mercosur": {
        "currencies": ["ARS", "USD", "BRL", "UYU", "CLP"],
        "focus": ["comercios", "estetica", "stock", "caja", "turnos", "Excel", "Google Sheets", "WhatsApp Business"]
    },
    "freelance_b2b": {
        "include": ["Google Sheets", "Excel", "Canva", "WhatsApp Business", "data entry", "virtual assistant", "inventario", "presupuestos"],
        "exclude": ["Python developer", "React", "Node.js", "mobile app", "blockchain", "machine learning"]
    },
    "global_market": {
        "markets": ["United States", "Spain", "LATAM"],
        "platforms": ["Gumroad", "Etsy", "Pinterest"],
        "product_types": ["Excel templates", "Google Sheets templates", "Canva templates", "AI prompts"]
    }
}
