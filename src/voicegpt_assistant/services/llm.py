"""LLM service using the OpenAI Responses API."""

from __future__ import annotations

from openai import OpenAI, OpenAIError

from voicegpt_assistant.exceptions import LLMError


SYSTEM_PROMPT = """You are VoiceGPT, a concise and helpful AI voice assistant.
Answer naturally for spoken output. Keep responses short unless the user asks for detail.
If a request is unclear, ask one brief clarifying question."""


class LLMService:
    def __init__(self, client: OpenAI, model: str, reasoning_effort: str | None):
        self.client = client
        self.model = model
        self.reasoning_effort = reasoning_effort

    def respond(self, user_text: str, history: list[dict[str, str]]) -> str:
        messages = [*history, {"role": "user", "content": user_text}]
        kwargs = {
            "model": self.model,
            "instructions": SYSTEM_PROMPT,
            "input": messages,
        }
        if self.reasoning_effort:
            kwargs["reasoning"] = {"effort": self.reasoning_effort}

        try:
            response = self.client.responses.create(**kwargs)
        except OpenAIError as exc:
            raise LLMError(f"LLM API failed: {exc}") from exc

        text = getattr(response, "output_text", "").strip()
        if not text:
            raise LLMError("LLM returned an empty response.")
        return text

