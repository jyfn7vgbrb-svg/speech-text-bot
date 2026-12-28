"""Languages the project supports."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    name: str
    stt_code: str
    tts_code: str | None  # None: gTTS has no voice for this language


LANGUAGES = {
    "en": Language("English", "en-US", "en"),
    "ru": Language("Русский", "ru-RU", "ru"),
    "hy": Language("Հայերեն", "hy-AM", None),
}
DEFAULT_LANGUAGE = "en"
