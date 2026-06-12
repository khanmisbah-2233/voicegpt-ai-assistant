"""Conversation orchestration for CLI and web interfaces."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from openai import OpenAI

from voicegpt_assistant.config import Settings
from voicegpt_assistant.exceptions import AudioInputError, ConfigurationError
from voicegpt_assistant.services.groq_llm import GroqLLMService
from voicegpt_assistant.services.llm import LLMService
from voicegpt_assistant.services.null_tts import NullTextToSpeechService
from voicegpt_assistant.services.ollama_llm import OllamaLLMService
from voicegpt_assistant.services.stt import SpeechToTextService
from voicegpt_assistant.services.tts import TextToSpeechService
from voicegpt_assistant.text import should_exit, trim_history


@dataclass(frozen=True)
class ConversationTurn:
    user_text: str
    assistant_text: str
    audio_path: Path | None
    elapsed_seconds: float
    should_stop: bool = False


class VoiceAssistant:
    def __init__(
        self,
        settings: Settings,
        stt: SpeechToTextService | None,
        llm: LLMService | OllamaLLMService | GroqLLMService,
        tts: TextToSpeechService | NullTextToSpeechService,
    ):
        self.settings = settings
        self.stt = stt
        self.llm = llm
        self.tts = tts
        self.history: list[dict[str, str]] = []

    @classmethod
    def from_settings(cls, settings: Settings) -> "VoiceAssistant":
        client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        if settings.llm_provider == "ollama":
            llm = OllamaLLMService(settings.ollama_base_url, settings.llm_model)
        elif settings.llm_provider == "groq":
            llm = GroqLLMService(settings.groq_api_key, settings.llm_model)
        elif settings.llm_provider == "openai" and client:
            llm = LLMService(client, settings.llm_model, settings.reasoning_effort)
        else:
            raise ConfigurationError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")

        stt = None
        if settings.stt_provider == "openai" and client:
            stt = SpeechToTextService(client, settings.stt_model, settings.stt_language)
        elif settings.stt_provider not in {"browser", "none"}:
            raise ConfigurationError(f"Unsupported STT_PROVIDER: {settings.stt_provider}")

        if settings.tts_provider == "openai" and client:
            tts = TextToSpeechService(
                client,
                settings.tts_model,
                settings.tts_voice,
                settings.tts_format,
                settings.responses_dir,
            )
        elif settings.tts_provider in {"browser", "none"}:
            tts = NullTextToSpeechService()
        else:
            raise ConfigurationError(f"Unsupported TTS_PROVIDER: {settings.tts_provider}")

        return cls(
            settings=settings,
            stt=stt,
            llm=llm,
            tts=tts,
        )

    def process_audio(self, audio_path: Path, synthesize_voice: bool = True) -> ConversationTurn:
        started = perf_counter()
        if self.stt is None:
            raise AudioInputError("Server-side speech-to-text is disabled. Use browser speech input or text.")
        user_text = self.stt.transcribe(audio_path)
        return self.process_text(user_text, synthesize_voice=synthesize_voice, started=started)

    def process_text(
        self,
        user_text: str,
        synthesize_voice: bool = True,
        started: float | None = None,
    ) -> ConversationTurn:
        started = perf_counter() if started is None else started
        if should_exit(user_text, self.settings.exit_commands):
            assistant_text = "Goodbye. It was nice talking with you."
            audio_path = self.tts.synthesize(assistant_text) if synthesize_voice else None
            return ConversationTurn(
                user_text=user_text,
                assistant_text=assistant_text,
                audio_path=audio_path,
                elapsed_seconds=perf_counter() - started,
                should_stop=True,
            )

        assistant_text = self.llm.respond(user_text, self.history)
        self.history.extend(
            [
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": assistant_text},
            ]
        )
        self.history = trim_history(self.history, self.settings.max_history_messages)
        audio_path = self.tts.synthesize(assistant_text) if synthesize_voice else None
        return ConversationTurn(
            user_text=user_text,
            assistant_text=assistant_text,
            audio_path=audio_path,
            elapsed_seconds=perf_counter() - started,
        )
