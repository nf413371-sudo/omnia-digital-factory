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
    "freelancer_ar": u("www." + "freelancer" + ".com.ar", "jobs", "rss"),
    "freelancer_com": u("www." + "freelancer" + ".com", "jobs", "rss"),
    "weworkremotely": u("weworkremotely" + ".com", "categories", "remote-programming-jobs.rss"),
    "remotive": u("remotive" + ".com", "api", "remote-jobs?category=design"),
    "google_trends_ar": u("trends." + "google" + ".com", "trending", "rss?geo=AR"),
    "google_trends_us": u("trends." + "google" + ".com", "trending", "rss?geo=US")
}

SEGMENTS = {
    "mercosur": {
        "currencies": ["ARS", "BRL", "UYU", "CLP", "USD"],
        "focus": [
            "negocios locales",
            "comercios",
            "servicios",
            "plantillas de Excel",
            "planillas de control",
            "WhatsApp Business",
            "Canva"
        ]
    },
    "freelance_b2b": {
        "include": [
            "Google Sheets",
            "Excel",
            "Canva",
            "WhatsApp Business",
            "data entry",
            "data cleaning",
            "PDF to Excel",
            "virtual assistant",
            "social media",
            "lead generation"
        ],
        "exclude": [
            "Python developer",
            "React developer",
            "Node.js developer",
            "mobile app developer",
            "blockchain",
            "machine learning engineer"
        ]
    },
    "global_market": {
        "markets": ["United States", "Spain", "LATAM"],
        "platforms": ["Gumroad", "Etsy", "Pinterest"],
        "product_types": [
            "Canva templates",
            "Excel templates",
            "Notion templates",
            "AI prompts",
            "digital planners",
            "CV templates",
            "business checklists"
        ]
    }
}
