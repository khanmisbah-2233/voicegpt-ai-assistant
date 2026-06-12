# VoiceGPT Assistant

Professional AI voice assistant using Speech-to-Text, an LLM API, and Text-to-Speech.

The system captures speech, transcribes it, sends the text to an OpenAI LLM, converts the answer back to speech, and shows the full conversation in either a CLI or Flask web interface.

## Features

- Microphone audio capture in WAV for CLI mode.
- Browser microphone recording for web mode.
- Speech-to-text with browser speech recognition or OpenAI audio transcriptions.
- LLM response generation with Groq-hosted Llama, local Ollama/Llama, or OpenAI Responses API.
- Text-to-speech with browser speech synthesis or OpenAI speech generation.
- Continuous conversation flow with bounded memory.
- Exit commands such as `exit`, `stop`, `quit`, and `goodbye`.
- Secure API key loading from environment variables.
- Clear error handling for missing input, unclear audio, and API failures.
- Modular source structure for STT, LLM, TTS, audio, UI, config, and tests.

## Project Structure

```text
src/voicegpt_assistant/
  audio/              Microphone recording and playback
  services/           STT, LLM, and TTS API adapters
  web/                Flask app, templates, CSS, and JavaScript
  cli.py              Command-line user interface
  config.py           Environment-based settings
  conversation.py     End-to-end conversation orchestration
  text.py             Text cleaning and exit handling
tests/                Focused unit tests
data/recordings/      Captured user audio
data/responses/       Generated assistant audio
```

## Setup

1. Create and activate a virtual environment.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .[dev]
```

3. Create your environment file.

```powershell
Copy-Item .env.example .env
```

4. Choose local Llama mode or OpenAI mode.

For Groq-hosted Llama mode, create a Groq API key and use:

```env
LLM_PROVIDER=groq
STT_PROVIDER=browser
TTS_PROVIDER=browser
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
LLM_MODEL=llama-3.3-70b-versatile
```

For local Llama mode, install Ollama from `https://ollama.com`, then run:

```powershell
ollama pull llama3.1
ollama serve
```

For OpenAI mode, add your OpenAI API key to `.env`.

```text
OPENAI_API_KEY=your_api_key_here
```

## Run CLI Mode

Record one microphone turn:

```powershell
voicegpt --once
```

Continuous voice conversation:

```powershell
voicegpt
```

Typed test without microphone:

```powershell
voicegpt --text "Explain speech-to-text in one sentence."
```

## Run Web Mode

```powershell
voicegpt-web
```

Open:

```text
http://127.0.0.1:5000
```

Use the record button for browser speech input or type into the input field.

## Workflow Coverage

1. Capture voice input from microphone or browser.
2. Store or upload audio in WAV/WebM format.
3. Convert speech to text through STT.
4. Clean and normalize text.
5. Send user text and recent history to the LLM API.
6. Receive an intelligent response.
7. Convert response text to speech.
8. Play audio and display text.
9. Continue until an exit command is detected.

## Configuration

Settings are controlled by `.env`:

- `OPENAI_API_KEY`: required only when a provider is set to `openai`.
- `GROQ_API_KEY`: required when `LLM_PROVIDER=groq`.
- `GROQ_MODEL`: Groq model name, for example `llama-3.3-70b-versatile`.
- `LLM_PROVIDER`: `groq`, `ollama`, or `openai`.
- `LLM_MODEL`: model for response generation. For Groq, use `llama-3.3-70b-versatile`.
- `OLLAMA_BASE_URL`: local Ollama API URL.
- `STT_PROVIDER`: `browser`, `openai`, or `none`.
- `TTS_PROVIDER`: `browser`, `openai`, or `none`.
- `OPENAI_LLM_MODEL`: optional OpenAI model fallback.
- `OPENAI_STT_MODEL`: model for speech-to-text.
- `OPENAI_TTS_MODEL`: model for text-to-speech.
- `OPENAI_TTS_VOICE`: generated voice name.
- `OPENAI_TTS_FORMAT`: generated audio format. `wav` is the default for reliable CLI playback.
- `RECORD_SECONDS`: CLI recording duration.
- `MIN_AUDIO_RMS`: minimum loudness threshold for unclear/no-input detection.
- `MAX_HISTORY_MESSAGES`: memory size for recent conversation context.
- `EXIT_COMMANDS`: comma-separated commands that stop the assistant.

## Evaluation Criteria

- Speech recognition accuracy: test with short, clear phrases and light background noise.
- Response quality: verify the assistant gives concise, relevant answers.
- Speech output: confirm generated audio is clear and understandable.
- Response time: check the displayed elapsed time after each turn.
- Code quality: modules are isolated and testable.
- UI usability: both typed and voice workflows are available.

## Testing

```powershell
python -m pytest
```

## Notes

- OpenAI's TTS policy requires clear disclosure that the voice is AI-generated. The CLI and web UI include this disclosure.
- Audio files generated during use are stored under `data/recordings` and `data/responses`, and are ignored by git.
- If microphone access fails on Windows, check OS privacy settings and ensure your terminal or browser has microphone permission.

## Bonus Enhancement Ideas

- Add wake-word detection before recording.
- Stream partial LLM responses to reduce perceived latency.
- Add persistent memory using SQLite.
- Integrate external APIs such as weather, calendars, or messaging services.
