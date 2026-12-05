import os
import requests
from config import u
from security import sanitize_text

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]


def call_gemini(api_key, system_prompt, prompt):
    last_err = None
    for model in GEMINI_MODELS:
        try:
            url = u("generativelanguage." + "googleapis" + ".com",
                    "v1beta", "models", model + ":generateContent")
            payload = {
                "contents": [{"parts": [{
                    "text": system_prompt + "\n\n" + prompt
                }]}]
            }
            response = requests.post(
                url,
                headers={"Content-Type": "application/json",
                         "x-goog-api-key": api_key},
                json=payload, timeout=20)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            last_err = e
    raise last_err


def call_openai_compatible(name, url, api_key, model,
                           system_prompt, prompt):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4
    }
    response = requests.post(
        url,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + api_key},
        json=payload, timeout=20)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def call_provider(provider, system_prompt, prompt):
    api_key = os.getenv(provider["key"])
    if not api_key:
        return None
    try:
        if provider["name"] == "gemini":
            result = call_gemini(api_key, system_prompt, prompt)
        else:
            result = call_openai_compatible(
                provider["name"], provider["url"], api_key,
                provider["model"], system_prompt, prompt)
        return sanitize_text(result, 20000)
    except requests.HTTPError as e:
        code = e.response.status_code if e.response is not None else "HTTP"
        print(f"[{provider['name']}] Error {code}.")
        return None
    except Exception:
        print(f"[{provider['name']}] Timeout o error de red.")
        return None
