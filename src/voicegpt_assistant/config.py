"""Configuration loading from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from voicegpt_assistant.exceptions import ConfigurationError


def _bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer.") from exc


def _float_env(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be a number.") from exc


def _csv_env(name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw = os.getenv(name)
    if not raw:
        return default
    return tuple(item.strip().lower() for item in raw.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    groq_api_key: str
    llm_provider: str
    llm_model: str
    reasoning_effort: str | None
    ollama_base_url: str
    stt_provider: str
    stt_model: str
    stt_language: str | None
    tts_provider: str
    tts_model: str
    tts_voice: str
    tts_format: str
    audio_sample_rate: int
    audio_channels: int
    record_seconds: int
    min_audio_rms: float
    assistant_name: str
    max_history_messages: int
    exit_commands: tuple[str, ...]
    wake_word_enabled: bool
    wake_words: tuple[str, ...]
    recordings_dir: Path
    responses_dir: Path
    flask_host: str
    flask_port: int
    flask_debug: bool

    @classmethod
    def load(cls) -> "Settings":
        load_dotenv()
        llm_provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
        stt_provider = os.getenv("STT_PROVIDER", "openai").strip().lower()
        tts_provider = os.getenv("TTS_PROVIDER", "openai").strip().lower()
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
        needs_openai = "openai" in {llm_provider, stt_provider, tts_provider}
        if needs_openai and not api_key:
            raise ConfigurationError(
                "OPENAI_API_KEY is missing. Add it to .env or set LLM/STT/TTS providers away from openai."
            )
        if llm_provider == "groq" and (
            not groq_api_key or groq_api_key == "your_groq_api_key_here"
        ):
            raise ConfigurationError("GROQ_API_KEY is missing. Add it to .env for Groq Llama mode.")

        base_dir = Path.cwd() / "data"
        recordings_dir = Path(os.getenv("RECORDINGS_DIR", base_dir / "recordings"))
        responses_dir = Path(os.getenv("RESPONSES_DIR", base_dir / "responses"))
        recordings_dir.mkdir(parents=True, exist_ok=True)
        responses_dir.mkdir(parents=True, exist_ok=True)

        reasoning_effort = os.getenv("OPENAI_REASONING_EFFORT", "low").strip() or None
        stt_language = os.getenv("OPENAI_STT_LANGUAGE", "").strip() or None

        return cls(
            openai_api_key=api_key,
            groq_api_key=groq_api_key,
            llm_provider=llm_provider,
            llm_model=os.getenv(
                "LLM_MODEL",
                os.getenv("GROQ_MODEL", os.getenv("OPENAI_LLM_MODEL", "gpt-5.2")),
            ).strip(),
            reasoning_effort=reasoning_effort,
            ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip(),
            stt_provider=stt_provider,
            stt_model=os.getenv("OPENAI_STT_MODEL", "gpt-4o-mini-transcribe").strip(),
            stt_language=stt_language,
            tts_provider=tts_provider,
            tts_model=os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts").strip(),
            tts_voice=os.getenv("OPENAI_TTS_VOICE", "alloy").strip(),
            tts_format=os.getenv("OPENAI_TTS_FORMAT", "wav").strip(),
            audio_sample_rate=_int_env("AUDIO_SAMPLE_RATE", 16000),
            audio_channels=_int_env("AUDIO_CHANNELS", 1),
            record_seconds=_int_env("RECORD_SECONDS", 5),
            min_audio_rms=_float_env("MIN_AUDIO_RMS", 0.003),
            assistant_name=os.getenv("ASSISTANT_NAME", "VoiceGPT").strip(),
            max_history_messages=_int_env("MAX_HISTORY_MESSAGES", 12),
            exit_commands=_csv_env("EXIT_COMMANDS", ("exit", "quit", "stop", "goodbye")),
            wake_word_enabled=_bool_env("WAKE_WORD_ENABLED", True),
            wake_words=_csv_env("WAKE_WORDS", ("hey assistant", "voice gpt", "hey voice gpt")),
            recordings_dir=recordings_dir,
            responses_dir=responses_dir,
            flask_host=os.getenv("FLASK_HOST", "127.0.0.1").strip(),
            flask_port=_int_env("FLASK_PORT", 5000),
            flask_debug=_bool_env("FLASK_DEBUG", False),
        )
