"""Audio conversion with the ffmpeg binary bundled in imageio-ffmpeg."""
import subprocess

import imageio_ffmpeg

SAMPLE_RATE = 16_000


class AudioError(Exception):
    """The audio could not be decoded or converted."""


def _ffmpeg(data: bytes, *output_args: str) -> bytes:
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error",
               "-i", "pipe:0", *output_args, "pipe:1"]
    result = subprocess.run(command, input=data, capture_output=True)
    if result.returncode != 0 or not result.stdout:
        raise AudioError(result.stderr.decode(errors="replace").strip() or "empty audio")
    return result.stdout


def to_pcm(data: bytes) -> bytes:
    """Decode any audio format to raw 16 kHz mono 16-bit PCM."""
    return _ffmpeg(data, "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "s16le")


def to_telegram_voice(data: bytes) -> bytes:
    """Encode audio as OGG/Opus, the format of Telegram voice messages."""
    return _ffmpeg(data, "-ac", "1", "-c:a", "libopus", "-b:a", "32k", "-f", "ogg")
