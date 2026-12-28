"""Speech to text with the Google Web Speech API."""
import speech_recognition as sr

from .audio import SAMPLE_RATE, to_pcm
from .languages import LANGUAGES


class SpeechNotRecognized(Exception):
    """The service found no understandable speech in the audio."""


class ServiceUnavailable(Exception):
    """The speech service could not be reached."""


def speech_to_text(data: bytes, language: str) -> str:
    """Transcribe audio of any format in the given language."""
    audio = sr.AudioData(to_pcm(data), SAMPLE_RATE, 2)
    try:
        return sr.Recognizer().recognize_google(audio, language=LANGUAGES[language].stt_code)
    except sr.UnknownValueError as error:
        raise SpeechNotRecognized from error
    except sr.RequestError as error:
        raise ServiceUnavailable(str(error)) from error
