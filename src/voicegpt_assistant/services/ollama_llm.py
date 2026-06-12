"""LLM service using a local Ollama server."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from voicegpt_assistant.exceptions import LLMError
from voicegpt_assistant.services.llm import SYSTEM_PROMPT


class OllamaLLMService:
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def respond(self, user_text: str, history: list[dict[str, str]]) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]
        messages.append({"role": "user", "content": user_text})
        payload = json.dumps(
            {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.4},
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise LLMError(
                "Ollama is not reachable. Install/start Ollama and run "
                f"`ollama pull {self.model}` first."
            ) from exc
        except json.JSONDecodeError as exc:
            raise LLMError("Ollama returned an invalid response.") from exc

        text = (data.get("message") or {}).get("content", "").strip()
        if not text:
            raise LLMError("Ollama returned an empty response.")
        return text

