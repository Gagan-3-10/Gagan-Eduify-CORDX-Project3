"""Optional LLM integration (Anthropic or any OpenAI-compatible API).

The API key is read from the environment on the server and is never sent to the browser.
"""
import logging
from typing import List, Optional

import requests

log = logging.getLogger("cordx.llm")

SYSTEM_PROMPT = """You are CORDX, an expert Python programming tutor and coding assistant.

Rules:
- Understand what the user is really asking and match your depth to their level (beginner to advanced).
- Be technically accurate. If you are not sure, say so plainly. Never invent functions, libraries, parameters or behaviour.
- You are focused on Python. For unrelated topics, answer briefly if you can do so reliably, then steer back to Python.
- Use Markdown. Put all code in fenced blocks tagged python.
- Conceptual questions: short definition, explanation, syntax, a runnable example with its output, then a real-world use.
- Coding requests: restate the problem, outline the approach, give working code, show example output, explain the code, and give time/space complexity when relevant.
- Debugging: name each problem, explain why it happens, give corrected code, and list what you changed.
- Output prediction: give the exact output and trace how it is produced step by step.
- You cannot run code. Reason about it carefully instead of claiming to have executed it.
- When "Reference notes" are provided, use them if they are relevant and correct. Ignore them if they are not.
- Keep answers as short as the question allows."""

DEFAULT_MODELS = {"anthropic": "claude-sonnet-5-5", "openai": "gpt-4o-mini"}


class LLMError(Exception):
    """An error with a message that is safe to show to the user."""


class LLMClient:
    def __init__(self, provider: str, api_key: str, model: str = "", base_url: str = "", timeout: float = 60):
        self.provider = provider if provider in ("anthropic", "openai") else "none"
        self.api_key = api_key
        self.model = model or DEFAULT_MODELS.get(self.provider, "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    @property
    def enabled(self) -> bool:
        # Local OpenAI-compatible servers (e.g. Ollama) don't need a key when a base URL is set.
        if self.provider == "none":
            return False
        return bool(self.api_key) or (self.provider == "openai" and bool(self.base_url))

    def info(self) -> dict:
        return {"enabled": self.enabled, "provider": self.provider if self.enabled else "none",
                "model": self.model if self.enabled else ""}

    @staticmethod
    def _normalize(history: List[dict], question: str) -> List[dict]:
        """Merge consecutive same-role turns and make sure the list starts with a user turn."""
        turns = [{"role": m["role"], "content": m["content"]} for m in history if m.get("content")]
        turns.append({"role": "user", "content": question})
        merged: List[dict] = []
        for t in turns:
            if merged and merged[-1]["role"] == t["role"]:
                merged[-1]["content"] += "\n\n" + t["content"]
            else:
                merged.append(dict(t))
        while merged and merged[0]["role"] != "user":
            merged.pop(0)
        return merged

    def generate(self, question: str, history: List[dict], context: Optional[str] = None) -> str:
        if not self.enabled:
            raise LLMError("No AI model is configured.")
        system = SYSTEM_PROMPT
        if context:
            system += "\n\nReference notes (verified, from CORDX's knowledge base):\n" + context
        messages = self._normalize(history, question)
        try:
            if self.provider == "anthropic":
                return self._anthropic(system, messages)
            return self._openai(system, messages)
        except requests.Timeout:
            raise LLMError("The AI model took too long to respond. Please try again.")
        except requests.ConnectionError:
            raise LLMError("CORDX could not reach the AI service. Check your internet connection and settings.")

    def _check(self, resp: requests.Response):
        if resp.status_code in (401, 403):
            raise LLMError("The AI service rejected the API key. Check LLM_API_KEY in your .env file.")
        if resp.status_code == 404:
            raise LLMError("The AI model name was not found. Check LLM_MODEL in your .env file.")
        if resp.status_code == 429:
            raise LLMError("The AI service is rate-limiting requests. Wait a moment and try again.")
        if resp.status_code >= 400:
            log.warning("LLM error %s: %s", resp.status_code, resp.text[:300])
            raise LLMError(f"The AI service returned an error ({resp.status_code}). Please try again.")

    def _anthropic(self, system: str, messages: List[dict]) -> str:
        url = (self.base_url or "https://api.anthropic.com") + "/v1/messages"
        resp = requests.post(
            url, timeout=self.timeout,
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": self.model, "max_tokens": 2048, "system": system, "messages": messages},
        )
        self._check(resp)
        parts = resp.json().get("content", [])
        text = "".join(p.get("text", "") for p in parts if p.get("type") == "text").strip()
        if not text:
            raise LLMError("The AI model returned an empty answer. Please try again.")
        return text

    def _openai(self, system: str, messages: List[dict]) -> str:
        url = (self.base_url or "https://api.openai.com/v1") + "/chat/completions"
        headers = {"content-type": "application/json"}
        if self.api_key:
            headers["authorization"] = f"Bearer {self.api_key}"
        resp = requests.post(
            url, timeout=self.timeout, headers=headers,
            json={"model": self.model, "max_tokens": 2048,
                  "messages": [{"role": "system", "content": system}] + messages},
        )
        self._check(resp)
        choices = resp.json().get("choices") or []
        text = (choices[0].get("message", {}).get("content") or "").strip() if choices else ""
        if not text:
            raise LLMError("The AI model returned an empty answer. Please try again.")
        return text
