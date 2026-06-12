"""Project-specific exceptions."""


class VoiceGPTError(Exception):
    """Base exception for expected application failures."""


class ConfigurationError(VoiceGPTError):
    """Raised when required settings are missing or invalid."""


class AudioInputError(VoiceGPTError):
    """Raised when audio capture or validation fails."""


class STTError(VoiceGPTError):
    """Raised when speech-to-text fails."""


class LLMError(VoiceGPTError):
    """Raised when the language model request fails."""


class TTSError(VoiceGPTError):
    """Raised when text-to-speech fails."""

