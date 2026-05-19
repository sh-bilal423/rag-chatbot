"""
LLM Client — unified interface for OpenRouter (free cloud) and Ollama (local).
"""

import requests
import json
from typing import Optional


class LLMClient:
    """
    Supports two backends:
        provider='openrouter'  — free-tier cloud via https://openrouter.ai
        provider='ollama'      — local Ollama server
    """

    OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        provider: str = "openrouter",
        model: str = "mistralai/mistral-7b-instruct:free",
        api_key: str = "",
        base_url: str = "http://localhost:11434",
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ):
        self.provider    = provider.lower()
        self.model       = model
        self.api_key     = api_key
        self.base_url    = base_url.rstrip("/")
        self.temperature = temperature
        self.max_tokens  = max_tokens

    # ──────────────────────────────────────────────────────────────────────────
    # Public
    # ──────────────────────────────────────────────────────────────────────────

    def generate(self, prompt: str) -> str:
        """Generate a response for the given prompt string."""
        if self.provider == "openrouter":
            return self._call_openrouter(prompt)
        elif self.provider == "ollama":
            return self._call_ollama(prompt)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    # ──────────────────────────────────────────────────────────────────────────
    # OpenRouter
    # ──────────────────────────────────────────────────────────────────────────

    def _call_openrouter(self, prompt: str) -> str:
        if not self.api_key:
            raise ValueError(
                "OpenRouter API key is required. Get a free key at https://openrouter.ai"
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://teyzix-core.internal",
            "X-Title": "TEYZIX CORE Knowledge Bot",
        }

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

        resp = requests.post(self.OPENROUTER_URL, headers=headers, json=payload, timeout=60)

        if resp.status_code != 200:
            raise RuntimeError(
                f"OpenRouter API error {resp.status_code}: {resp.text[:500]}"
            )

        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()

    # ──────────────────────────────────────────────────────────────────────────
    # Ollama
    # ──────────────────────────────────────────────────────────────────────────

    def _call_ollama(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        resp = requests.post(url, json=payload, timeout=120)

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ollama error {resp.status_code}: {resp.text[:500]}\n"
                f"Make sure Ollama is running: 'ollama serve'"
            )

        data = resp.json()
        return data.get("response", "").strip()
