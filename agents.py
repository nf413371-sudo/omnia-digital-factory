from datetime import datetime
from config import OUTPUT_DIR
from security import security_filter
from ai_client import call_provider

AGENT_STATUS = {}

def save_result(agent_name, result):
    date = datetime.now().strftime("%Y-%m-%d")
    folder = OUTPUT_DIR / date / agent_name
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "resultado.md"
    path.write_text(result, encoding="utf-8")
    return path

def run_agent(agent_name, providers, system_prompt, prompt):
    AGENT_STATUS[agent_name] = "FALLÓ"
    for provider in providers:
        result = call_provider(provider, system_prompt, prompt)
        if not result:
            continue
        approved, clean = security_filter(result)
        if not approved:
            AGENT_STATUS[agent_name] = "BLOQUEADO"
            print(f"[{agent_name}] Bloqueado por seguridad.")
            continue
        save_result(agent_name, clean)
        AGENT_STATUS[agent_name] = "OK"
        print(f"OK: {agent_name} con {provider['name']}")
        return clean
    print(f"ERROR: ningún proveedor respondió para {agent_name}")
    return ""

def get_agent_status():
    return dict(AGENT_STATUS)
