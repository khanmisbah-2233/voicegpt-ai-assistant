"""Flask web application for browser-based voice interaction."""

from __future__ import annotations

import base64
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from voicegpt_assistant.config import Settings
from voicegpt_assistant.conversation import VoiceAssistant
from voicegpt_assistant.exceptions import ConfigurationError, VoiceGPTError


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

    try:
        settings = Settings.load()
        assistant = VoiceAssistant.from_settings(settings)
        app.config["VOICEGPT_SETTINGS"] = settings
        app.config["VOICEGPT_ASSISTANT"] = assistant
    except ConfigurationError as exc:
        app.config["VOICEGPT_BOOT_ERROR"] = str(exc)

    @app.get("/")
    def index():
        settings = app.config.get("VOICEGPT_SETTINGS")
        return render_template(
            "index.html",
            boot_error=app.config.get("VOICEGPT_BOOT_ERROR"),
            browser_stt=bool(settings and settings.stt_provider == "browser"),
            browser_tts=bool(settings and settings.tts_provider == "browser"),
            wake_word_enabled=bool(settings and settings.wake_word_enabled),
            wake_words="|".join(settings.wake_words) if settings else "",
        )

    @app.post("/api/chat")
    def chat():
        boot_error = app.config.get("VOICEGPT_BOOT_ERROR")
        if boot_error:
            return jsonify({"error": boot_error}), 500

        assistant: VoiceAssistant = app.config["VOICEGPT_ASSISTANT"]
        text = (request.form.get("text") or "").strip()
        audio = request.files.get("audio")

        try:
            if audio and audio.filename:
                suffix = Path(audio.filename).suffix or ".webm"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                    temp_path = Path(temp_file.name)
                    audio.save(temp_file)
                try:
                    turn = assistant.process_audio(temp_path, synthesize_voice=True)
                finally:
                    temp_path.unlink(missing_ok=True)
            elif text:
                turn = assistant.process_text(text, synthesize_voice=True)
            else:
                return jsonify({"error": "No text or audio input was provided."}), 400

            audio_base64 = None
            if turn.audio_path:
                audio_base64 = base64.b64encode(turn.audio_path.read_bytes()).decode("ascii")

            return jsonify(
                {
                    "user_text": turn.user_text,
                    "assistant_text": turn.assistant_text,
                    "elapsed_seconds": round(turn.elapsed_seconds, 2),
                    "should_stop": turn.should_stop,
                    "audio_base64": audio_base64,
                    "audio_format": assistant.settings.tts_format,
                    "browser_tts": assistant.settings.tts_provider == "browser",
                }
            )
        except VoiceGPTError as exc:
            return jsonify({"error": str(exc)}), 422

    return app


def main() -> int:
    app = create_app()
    settings = app.config.get("VOICEGPT_SETTINGS")
    host = settings.flask_host if settings else "127.0.0.1"
    port = settings.flask_port if settings else 5000
    debug = settings.flask_debug if settings else False
    app.run(host=host, port=port, debug=debug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
