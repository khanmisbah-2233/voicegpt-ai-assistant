"""Text cleaning and conversation helpers."""

from __future__ import annotations

import re


_WHITESPACE_RE = re.compile(r"\s+")


def clean_user_text(text: str) -> str:
    """Normalize transcribed user text before intent handling or LLM calls."""
    return _WHITESPACE_RE.sub(" ", text or "").strip()


def should_exit(text: str, exit_commands: tuple[str, ...]) -> bool:
    normalized = clean_user_text(text).lower().strip(" .!?")
    return normalized in exit_commands


def trim_history(
    history: list[dict[str, str]], max_messages: int
) -> list[dict[str, str]]:
    """Keep conversation context bounded for predictable latency and cost."""
    if max_messages <= 0:
        return []
    return history[-max_messages:]

