from voicegpt_assistant.text import clean_user_text, should_exit, trim_history


def test_clean_user_text_collapses_whitespace():
    assert clean_user_text("  hello\n   world  ") == "hello world"


def test_should_exit_handles_punctuation_and_case():
    assert should_exit(" Stop! ", ("exit", "stop"))


def test_trim_history_keeps_latest_messages():
    history = [{"role": "user", "content": str(index)} for index in range(5)]
    assert trim_history(history, 2) == history[-2:]

