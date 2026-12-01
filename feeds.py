import feedparser

from config import FEEDS, INPUT_DIR
from security import sanitize_text, detect_prompt_injection, wrap_external_data


def read_observations():
    file = INPUT_DIR / "observaciones.md"

    if not file.exists():
        return ""

    content = file.read_text(encoding="utf-8", errors="ignore")

    if detect_prompt_injection(content):
        return ""

    return sanitize_text(content, 6000)


def read_feed(name, url, limit=8):
    try:
        feed = feedparser.parse(url)
        entries = feed.entries[:limit]
        lines = []

        for entry in entries:
            title = sanitize_text(entry.get("title", ""), 180)
            link = entry.get("link", "")
            summary = sanitize_text(entry.get("summary", ""), 500)

            if detect_prompt_injection(title + " " + summary):
                continue

            lines.append(f"- {title}\n  Link: {link}\n  Resumen: {summary}")

        return "\n".join(lines)

    except Exception as error:
        return f"- Error al leer {name}: {error}"


def collect_external_data():
    blocks = []

    for name, url in FEEDS.items():
        content = read_feed(name, url)

        if content:
            blocks.append(wrap_external_data(name, content))

    observations = read_observations()

    if observations:
        blocks.append(wrap_external_data("Observaciones del propietario", observations))

    return "\n\n".join(blocks)
