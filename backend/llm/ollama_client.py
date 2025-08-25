import requests
import logging
import time
from typing import List
from core.config import OLLAMA_BASE, OLLAMA_MODEL

PROMPT_SYS = (
    "You are a careful assistant. Answer ONLY using the provided context. "
    "When a fact appears, add an inline citation like [D{idx} p.{page}] using the citation order. "
    "If unsure, say you don't know."
)

def format_context(contexts: List[str]) -> str:
    blocks = []
    for i, ctx in enumerate(contexts, start=1):
        blocks.append(f"[D{i}]\n{ctx}")
    return "\n\n".join(blocks)

def generate_answer(question: str, contexts: List[str], citations) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": PROMPT_SYS},
            {"role": "user", "content": f"Question: {question}\n\nContext:\n{format_context(contexts)}"},
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 256,
            "num_ctx": 2048
        }
    }

    max_retries = 5  # wait up to ~25s
    for attempt in range(max_retries):
        try:
            r = requests.post(f"{OLLAMA_BASE}/api/chat", json=payload, timeout=120)
            r.raise_for_status()
            resp_json = r.json()

            if resp_json.get("done_reason") == "load":
                logging.warning(f"Ollama model still loading (attempt {attempt+1}/{max_retries})")
                time.sleep(5)
                continue

            if "message" in resp_json and "content" in resp_json["message"]:
                return resp_json["message"]["content"].strip()
            elif "response" in resp_json:
                return resp_json["response"].strip()
            else:
                logging.error(f"Unexpected Ollama response: {resp_json}")
                return f"Error: Unexpected Ollama response: {resp_json}"

        except requests.Timeout:
            logging.error("Ollama request timed out.")
            return "[Error] LLM request timed out. Please try again later."
        except Exception as e:
            logging.error(f"Ollama request failed: {e}")
            return f"[Error] LLM request failed: {e}"

    return "[Error] Model did not finish loading. Please try again later."
