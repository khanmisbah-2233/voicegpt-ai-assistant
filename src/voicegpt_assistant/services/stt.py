"""Speech-to-text service using OpenAI audio transcriptions."""

from __future__ import annotations

from pathlib import Path

from openai import OpenAI, OpenAIError

from voicegpt_assistant.exceptions import STTError
from voicegpt_assistant.text import clean_user_text


class SpeechToTextService:
    def __init__(self, client: OpenAI, model: str, language: str | None = None):
        self.client = client
        self.model = model
        self.language = language

    def transcribe(self, audio_path: Path) -> str:
        try:
            with audio_path.open("rb") as audio_file:
                kwargs = {"model": self.model, "file": audio_file}
                if self.language:
                    kwargs["language"] = self.language
                result = self.client.audio.transcriptions.create(**kwargs)
        except OpenAIError as exc:
            raise STTError(f"Speech-to-text API failed: {exc}") from exc
        except OSError as exc:
            raise STTError(f"Could not read audio file: {exc}") from exc

        text = clean_user_text(getattr(result, "text", "") or str(result))
        if not text:
            raise STTError("Speech-to-text returned no text. Try again with clearer audio.")
        return text

