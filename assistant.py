#!/usr/bin/env python3
import argparse
import io
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import ollama

from piper.voice import PiperVoice

MODEL_PATH = Path(__file__).parent / "piperTTS" / "en_US-amy-medium.onnx"
SAMPLE_RATE = 22050


def load_piper_voice(model_path: Path) -> PiperVoice:
    return PiperVoice.load(str(model_path))


def synthesize_speech(voice: PiperVoice, text: str) -> np.ndarray:
    chunks = list(voice.synthesize(text))
    return np.concatenate([c.audio_float_array for c in chunks])


def play_audio(audio_data: np.ndarray):
    int16_data = (audio_data * 32767).clip(-32768, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name

    wf = wave.open(tmp_path, "wb")
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(int16_data.tobytes())
    wf.close()

    subprocess.run(["aplay", "-q", tmp_path], check=True)
    Path(tmp_path).unlink(missing_ok=True)


def query_gemma(prompt: str) -> str:
    response = ollama.chat(
        model="gemma-no-emoji",
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"]


def speak_response(voice: PiperVoice, text: str):
    print("Emma:", text)
    audio = synthesize_speech(voice, text)
    play_audio(audio)


def main():
    parser = argparse.ArgumentParser(description="Emma AI Assistant")
    parser.add_argument("--text", "-t", type=str, help="One-shot user prompt")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Interactive chat mode")
    args = parser.parse_args()

    print("Loading Piper TTS voice...")
    voice = load_piper_voice(MODEL_PATH)
    print("Ready.\n")

    if args.interactive:
        print("=== Emma AI Assistant (type 'quit' to exit) ===\n")
        while True:
            try:
                user_input = input("You: ").strip()
                if user_input.lower() in ("quit", "exit", "q"):
                    break
                if not user_input:
                    continue

                print("Emma:", end=" ", flush=True)
                response_text = query_gemma(user_input)
                print(response_text)

                audio = synthesize_speech(voice, response_text)
                play_audio(audio)

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
    elif args.text:
        response_text = query_gemma(args.text)
        speak_response(voice, response_text)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
