# Emma AI Assistant

A voice-and-text AI assistant designed to run on a **Raspberry Pi 4 Model B (4GB RAM)**. Emma takes text input, queries a local Ollama LLM (Gemma 2B), converts the response to speech using Piper TTS, and plays it through the speaker.

## Architecture

```
User (Keyboard Input)
    │
    ▼
assistant.py  ──►  Ollama (gemma2:2b, via ollama Python lib)
    │
    ▼
PiperVoice (en_US-amy-medium.onnx model)
    │
    ▼
Raw audio (float32 numpy array) → int16 → temporary WAV file
    │
    ▼
aplay (ALSA Linux audio playback)
```

## Prerequisites

- **Python 3** with a virtual environment
- **Ollama** installed and running locally with `gemma2:2b` pulled
- **ALSA** (`aplay`) for audio output — available by default on Raspberry Pi OS
- Speaker/audio output connected and configured

### Python Dependencies

| Package | Purpose |
|---------|---------|
| `ollama` | Python client for Ollama API |
| `piper-tts` | Neural TTS engine (`piper.voice.PiperVoice`) |
| `numpy` | Audio data array manipulation |
| `wave` (stdlib) | WAV file writing |
| `argparse` (stdlib) | CLI argument parsing |
| `subprocess` (stdlib) | Calls `aplay` for audio playback |
| `tempfile` (stdlib) | Temporary WAV file creation |

## Setup

1. **Clone the repository and set up the virtual environment:**

   ```bash
   git clone <repo-url>
   cd emma_assist
   python3 -m venv .venv
   source .venv/bin/activate
   pip install ollama piper-tts numpy
   ```

2. **Install Ollama and pull the model:**

   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama pull gemma2:2b
   ```

3. **Build the custom Emma model (optional — removes emojis, sets personality):**

   ```bash
   ollama create gemma-no-emoji -f Modelfile
   ```

   This applies a system prompt that:
   - Names the AI "Emma"
   - Prohibits emojis in responses
   - Enforces plain text only
   - Limits responses to ~30 words

4. **Verify the TTS model is in place:**

   ```bash
   ls piperTTS/en_US-amy-medium.onnx
   ```

## Usage

### One-shot question

Ask a single question and hear the spoken response:

```bash
python assistant.py --text "What is the capital of France?"
```

Output is printed to the terminal and spoken through the speaker.

### Interactive chat mode

Start a continuous conversation loop:

```bash
python assistant.py --interactive
```

Type your messages at the `You:` prompt. Each response is printed and spoken aloud. Press Ctrl+C to exit.

## Files

| File | Purpose |
|------|---------|
| `assistant.py` | Main application — CLI, LLM queries, TTS synthesis, audio playback |
| `Modelfile` | Ollama custom model definition for Emma's personality |
| `piperTTS/` | Piper TTS voice model files (ONNX model, config, model card) |
| `plan.txt` | Original project requirements document |

### TTS Model Details

- **Voice**: Amy (American English, female)
- **Quality**: Medium
- **Sample rate**: 22,050 Hz
- **Format**: ONNX neural voice model
- **Source**: Finetuned from Lessac voice using MycroftAI/mimic3-voices dataset

## Future Work

- **Speech-to-text input**: Allow users to speak questions instead of typing, creating a fully voice-driven assistant. This would integrate a local STT engine (such as Vosk or Whisper) to enable hands-free interaction.
- **Wake word detection**: Add a hotword like "Hey Emma" for always-on listening.
- **Home automation integration**: Connect to smart home devices for voice-controlled automation.
- **Web interface**: Optional browser-based UI for remote access.
- **Conversation history**: Persist chat logs between sessions for context continuity.
