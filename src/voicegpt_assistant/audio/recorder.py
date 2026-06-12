"""Microphone recording utilities for CLI mode."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

from voicegpt_assistant.exceptions import AudioInputError


class AudioRecorder:
    def __init__(self, sample_rate: int, channels: int, min_rms: float, recordings_dir: Path):
        self.sample_rate = sample_rate
        self.channels = channels
        self.min_rms = min_rms
        self.recordings_dir = recordings_dir

    def record_to_wav(self, duration_seconds: int) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.recordings_dir / f"user_{timestamp}.wav"
        try:
            audio = sd.rec(
                int(duration_seconds * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
            )
            sd.wait()
        except Exception as exc:
            raise AudioInputError(f"Could not capture microphone audio: {exc}") from exc

        rms = float(np.sqrt(np.mean(np.square(audio)))) if audio.size else 0.0
        if rms < self.min_rms:
            raise AudioInputError("No clear speech detected. Please speak closer to the microphone.")

        sf.write(path, audio, self.sample_rate)
        return path

