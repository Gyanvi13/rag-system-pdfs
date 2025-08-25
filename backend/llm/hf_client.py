import requests
import os
from backend.core.config import HF_SERVER_BASE

def query_hf_model(prompt, max_new_tokens=128):
    url = f"{HF_SERVER_BASE}/generate"
    payload = {
        "inputs": prompt,
        "parameters": {"max_new_tokens": max_new_tokens}
    }
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        # The output key may vary depending on the server version
        return result.get("generated_text") or result.get("text") or result
    except Exception as e:
        return f"[HF ERROR] {str(e)}"
