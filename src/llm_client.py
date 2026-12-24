"""
Module: llm_client.py
Purpose:
    Config-driven HTTP client for OpenAI-compatible reasoning models (`openai/gpt-oss-20b` & `120b`).
    Uses persistent TCP/TLS connection pooling (`requests.Session`) and Exponential Backoff with
    Jitter to handle HTTP 429 rate limits gracefully.
"""

import os
import time
import random
import requests
from dotenv import load_dotenv

load_dotenv()

class ResilientLLMClient:
    """Vendor-agnostic HTTP client supporting Groq, OpenAI, Azure, and self-hosted vLLM/Ollama."""

    def __init__(self, llm_cfg: dict, max_retries: int = 4):
        self.base_url = llm_cfg.get("base_url", "https://groq.com")
        self.api_key = os.environ.get(llm_cfg.get("api_key_env", "GROQ_API_KEY"), "local-no-key")
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })

    def chat(self, messages: list[dict], model: str, json_mode: bool = False, max_tokens: int = 1500) -> str:
        """Executes a deterministic (`temperature=0`) chat completion request with retry protection."""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": max_tokens,
            "reasoning_effort": "low"
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        for attempt in range(self.max_retries):
            try:
                resp = self.session.post(self.base_url, json=payload, timeout=(5, 35))
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"]["content"].strip()
                if resp.status_code in {429, 500, 502, 503}:
                    time.sleep((2 ** attempt) + random.uniform(0.1, 0.8))
                    continue
                raise RuntimeError(f"LLM API Error {resp.status_code}: {resp.text}")
            except requests.RequestException:
                if attempt == self.max_retries - 1:
                    raise
                time.sleep((2 ** attempt) + random.uniform(0.1, 0.8))

        raise RuntimeError("Exceeded max_retries on LLM API call.")
