"""
llm_client.py
Thin wrapper around the Anthropic Claude API.

Designed so the whole project still runs and demos correctly with ZERO
API key configured — it falls back to a rule-based responder. This means
anyone (including an interviewer) can clone the repo and try it
immediately, then plug in a real key to see the AI-powered version.
"""

from __future__ import annotations
import os
import json
import urllib.request
import urllib.error


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-4-6"


class LLMClient:
    def __init__(self, api_key: str | None = None, model: str = DEFAULT_MODEL):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model
        self.live = bool(self.api_key)

    def ask(self, system_prompt: str, user_prompt: str, max_tokens: int = 600) -> str:
        """Sends a prompt to Claude. Falls back to a canned response if no API key is set."""
        if not self.live:
            return self._fallback(user_prompt)

        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        req = urllib.request.Request(
            ANTHROPIC_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
                parts = [b["text"] for b in data.get("content", []) if b.get("type") == "text"]
                return "\n".join(parts).strip() or self._fallback(user_prompt)
        except urllib.error.URLError as e:
            return f"[LLM call failed: {e}]\n\n" + self._fallback(user_prompt)

    @staticmethod
    def _fallback(user_prompt: str) -> str:
        """
        No API key configured — return a clearly-labeled, rule-based
        placeholder so the app still runs offline for demo purposes.
        """
        return (
            "[OFFLINE MODE — no ANTHROPIC_API_KEY set, showing a placeholder response]\n"
            "This is where Claude's real analysis would appear. Set your API key in a "
            "`.env` file or as an environment variable to enable live AI responses.\n\n"
            f"Your prompt was:\n{user_prompt[:300]}"
        )
