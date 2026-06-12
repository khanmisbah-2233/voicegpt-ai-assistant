"""Text-to-speech service using OpenAI speech generation."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openai import OpenAI, OpenAIError

from voicegpt_assistant.exceptions import TTSError


class TextToSpeechService:
    def __init__(self, client: OpenAI, model: str, voice: str, audio_format: str, responses_dir: Path):
        self.client = client
        self.model = model
        self.voice = voice
        self.audio_format = audio_format
        self.responses_dir = responses_dir

    def synthesize(self, text: str) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.responses_dir / f"assistant_{timestamp}.{self.audio_format}"
        try:
            with self.client.audio.speech.with_streaming_response.create(
                model=self.model,
                voice=self.voice,
                input=text,
                response_format=self.audio_format,
            ) as response:
                response.stream_to_file(path)
        except OpenAIError as exc:
            raise TTSError(f"Text-to-speech API failed: {exc}") from exc
        return path

