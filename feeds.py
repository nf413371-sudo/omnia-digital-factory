from urllib.parse import urlparse
import feedparser

from config import FEEDS, INPUT_DIR
from security import (
    sanitize_text, detect_prompt_injection,
    security_filter, wrap_external_data
)

def read_observations():
    path = INPUT_DIR / "observaciones.md"
    if not path.is_file():
        return ""
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
        allowed, clean = security_filter(content)
        return clean if allowed else ""
    except OSError:
        return ""

def safe_link(value):
    link = sanitize_text(value, 500)
    parsed = urlparse(link)
    if parsed.scheme not in ("https", "http"):
        return ""
    if not parsed.netloc or parsed.username or parsed.password:
        return ""
    return link

def read_feed(name, url, limit=8):
    try:
        feed = feedparser.parse(url)
        lines = []
        for entry in feed.entries[:limit]:
            title = sanitize_text(entry.get("title", ""), 180)
            summary = sanitize_text(entry.get("summary", ""), 500)
            if not title or detect_prompt_injection(title + " " + summary):
                continue
            link = safe_link(entry.get("link", ""))
            allowed, _ = security_filter(title + " " + summary)
            if not allowed:
                continue
            line = f"- {title}\n  Resumen: {summary}"
            if link:
                line += f"\n  Enlace: {link}"
            lines.append(line)
        return "\n".join(lines)
    except Exception:
        return f"- Fuente {sanitize_text(name, 80)}: error de lectura."

def collect_external_data():
    blocks = []
    for name, url in FEEDS.items():
        content = read_feed(name, url)
        if not content:
            continue
        try:
            blocks.append(wrap_external_data(name, content))
        except ValueError:
            continue
    observations = read_observations()
    if observations:
        try:
            blocks.append(wrap_external_data(
                "Observaciones del propietario", observations))
        except ValueError:
            pass
    return "\n\n".join(blocks)
