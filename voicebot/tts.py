"""Text to speech with Google Translate voices (gTTS)."""
import io

import requests
from gtts import gTTS, gTTSError

from .languages import LANGUAGES
from .stt import ServiceUnavailable


class VoiceNotAvailable(Exception):
    """There is no voice for the requested language."""


def text_to_speech(text: str, language: str) -> bytes:
    """Read the text aloud and return MP3 data."""
    code = LANGUAGES[language].tts_code
    if code is None:
        raise VoiceNotAvailable(language)
    if not text.strip():
        raise ValueError("text is empty")
    buffer = io.BytesIO()
    try:
        gTTS(text=text, lang=code).write_to_fp(buffer)
    except (gTTSError, requests.RequestException) as error:
        raise ServiceUnavailable(str(error)) from error
    return buffer.getvalue()
