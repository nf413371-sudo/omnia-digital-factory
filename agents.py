from datetime import datetime

from config import OUTPUT_DIR
from security import security_filter
from ai_client import call_provider


def save_result(agent_name, result):
    date = datetime.now().strftime("%Y-%m-%d")
    folder = OUTPUT_DIR / date / agent_name
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / "resultado.md"
    file_path.write_text(result, encoding="utf-8")

    return file_path


def run_agent(agent_name, providers, system_prompt, prompt):
    for provider in providers:
        result = call_provider(provider, system_prompt, prompt)

        if not result:
            continue

        approved, clean_result = security_filter(result)

        if not approved:
            print(f"[{agent_name}] Bloqueado por seguridad: {clean_result}")
            continue

        save_result(agent_name, clean_result)
        print(f"OK: {agent_name} generado con {provider['name']}")

        return clean_result

    print(f"ERROR: ningún proveedor respondió para {agent_name}")
    return ""
