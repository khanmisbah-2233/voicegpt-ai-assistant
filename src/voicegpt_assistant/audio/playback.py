"""Audio playback utilities."""

from __future__ import annotations

from pathlib import Path

import sounddevice as sd
import soundfile as sf


def play_audio_file(path: Path) -> None:
    data, sample_rate = sf.read(path, dtype="float32")
    sd.play(data, sample_rate)
    sd.wait()

