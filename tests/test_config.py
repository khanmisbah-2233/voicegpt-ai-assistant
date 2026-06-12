from pathlib import Path

from voicegpt_assistant.config import Settings


def test_settings_loads_from_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("STT_PROVIDER", "openai")
    monkeypatch.setenv("TTS_PROVIDER", "openai")
    monkeypatch.setenv("RECORDINGS_DIR", str(tmp_path / "recordings"))
    monkeypatch.setenv("RESPONSES_DIR", str(tmp_path / "responses"))
    monkeypatch.setenv("EXIT_COMMANDS", "exit, stop")

    settings = Settings.load()

    assert settings.openai_api_key == "test-key"
    assert settings.exit_commands == ("exit", "stop")
    assert settings.recordings_dir == Path(tmp_path / "recordings")
