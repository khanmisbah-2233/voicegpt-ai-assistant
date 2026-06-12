"""No-op TTS service for browser or text-only speech output."""

from __future__ import annotations

from pathlib import Path


class NullTextToSpeechService:
    def synthesize(self, text: str) -> Path | None:
        return None
