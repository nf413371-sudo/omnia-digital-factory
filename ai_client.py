import os
import requests
from config import u
from security import sanitize_text


def call_gemini(api_key, system_prompt, prompt):
    url = u("generativelanguage." + "googleapis" + ".com", "v1beta", "models", "gemini-2.5-flash:generateContent")

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key
    }

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": system_prompt + "\n\n" + prompt}
                ]
            }
        ]
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"]


def call_openai_compatible(name, url, api_key, model, system_prompt, prompt):
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + api_key
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]


def call_provider(provider, system_prompt, prompt):
    api_key = os.getenv(provider["key"])

    if not api_key:
        return None

    try:
        if provider["name"] == "gemini":
            result = call_gemini(api_key, system_prompt, prompt)
        else:
            result = call_openai_compatible(
                provider["name"],
                provider["url"],
                api_key,
                provider["model"],
                system_prompt,
                prompt
            )

        return sanitize_text(result, 20000)

    except Exception as error:
        print(f"[{provider['name']}] Error: {error}")
        return None
