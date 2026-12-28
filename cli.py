"""Use speech-to-text and text-to-speech from the terminal."""
import argparse
import io
import sys
import wave
from pathlib import Path

from voicebot.audio import SAMPLE_RATE, AudioError
from voicebot.languages import DEFAULT_LANGUAGE, LANGUAGES
from voicebot.stt import ServiceUnavailable, SpeechNotRecognized, speech_to_text
from voicebot.tts import VoiceNotAvailable, text_to_speech


def record(seconds: float) -> bytes:
    """Record from the microphone and return WAV data."""
    import sounddevice  # imported here: only this command needs a sound card

    print(f"Recording for {seconds:g} s...")
    samples = sounddevice.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                              channels=1, dtype="int16")
    sounddevice.wait()
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(SAMPLE_RATE)
        file.writeframes(samples.tobytes())
    return buffer.getvalue()


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--lang", choices=LANGUAGES, default=DEFAULT_LANGUAGE)

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listen = commands.add_parser("listen", parents=[common], help="microphone to text")
    listen.add_argument("--seconds", type=float, default=5)
    transcribe = commands.add_parser("transcribe", parents=[common], help="audio file to text")
    transcribe.add_argument("file", type=Path)
    say = commands.add_parser("say", parents=[common], help="text to an MP3 file")
    say.add_argument("text")
    say.add_argument("--out", type=Path, default=Path("speech.mp3"))
    args = parser.parse_args()

    try:
        if args.command == "listen":
            print(speech_to_text(record(args.seconds), args.lang))
        elif args.command == "transcribe":
            print(speech_to_text(args.file.read_bytes(), args.lang))
        else:
            args.out.write_bytes(text_to_speech(args.text, args.lang))
            print(f"Saved to {args.out}")
    except SpeechNotRecognized:
        sys.exit("No speech was recognized. Try again closer to the microphone.")
    except VoiceNotAvailable:
        sys.exit(f"There is no voice for {LANGUAGES[args.lang].name}.")
    except (AudioError, ServiceUnavailable, OSError, ValueError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
