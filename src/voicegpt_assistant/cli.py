"""Command-line interface for the voice assistant."""

from __future__ import annotations

import argparse
import sys

from voicegpt_assistant.audio.playback import play_audio_file
from voicegpt_assistant.audio.recorder import AudioRecorder
from voicegpt_assistant.config import Settings
from voicegpt_assistant.conversation import VoiceAssistant
from voicegpt_assistant.exceptions import ConfigurationError, VoiceGPTError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run VoiceGPT Assistant in CLI mode.")
    parser.add_argument("--text", help="Send typed text instead of recording microphone audio.")
    parser.add_argument("--seconds", type=int, help="Override microphone recording duration.")
    parser.add_argument("--no-playback", action="store_true", help="Do not play synthesized audio.")
    parser.add_argument("--once", action="store_true", help="Run only one turn.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = Settings.load()
        assistant = VoiceAssistant.from_settings(settings)
        recorder = AudioRecorder(
            settings.audio_sample_rate,
            settings.audio_channels,
            settings.min_audio_rms,
            settings.recordings_dir,
        )
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    print(f"{settings.assistant_name} is ready.")
    print("Disclosure: the spoken assistant voice is AI-generated.")
    print(f"Say or type one of {', '.join(settings.exit_commands)} to exit.")

    while True:
        try:
            if args.text:
                turn = assistant.process_text(args.text, synthesize_voice=not args.no_playback)
            else:
                seconds = args.seconds or settings.record_seconds
                input(f"\nPress Enter, then speak for {seconds} seconds...")
                audio_path = recorder.record_to_wav(seconds)
                turn = assistant.process_audio(audio_path, synthesize_voice=not args.no_playback)

            print(f"\nYou: {turn.user_text}")
            print(f"{settings.assistant_name}: {turn.assistant_text}")
            print(f"Response time: {turn.elapsed_seconds:.2f}s")
            if turn.audio_path and not args.no_playback:
                play_audio_file(turn.audio_path)
            if turn.should_stop or args.once or args.text:
                return 0
        except KeyboardInterrupt:
            print("\nStopped.")
            return 0
        except VoiceGPTError as exc:
            print(f"Handled error: {exc}", file=sys.stderr)
            if args.once or args.text:
                return 1


if __name__ == "__main__":
    raise SystemExit(main())

