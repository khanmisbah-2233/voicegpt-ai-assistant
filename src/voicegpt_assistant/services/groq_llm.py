"""LLM service using Groq-hosted Llama models."""

from __future__ import annotations

from openai import OpenAI, OpenAIError

from voicegpt_assistant.exceptions import LLMError
from voicegpt_assistant.services.llm import SYSTEM_PROMPT


class GroqLLMService:
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
        self.model = model

    def respond(self, user_text: str, history: list[dict[str, str]]) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]
        messages.append({"role": "user", "content": user_text})

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.4,
            )
        except OpenAIError as exc:
            raise LLMError(f"Groq LLM API failed: {exc}") from exc

        text = completion.choices[0].message.content if completion.choices else ""
        text = (text or "").strip()
        if not text:
            raise LLMError("Groq returned an empty response.")
        return text
