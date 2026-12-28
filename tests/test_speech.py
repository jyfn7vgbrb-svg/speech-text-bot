import pytest
import speech_recognition as sr
from gtts import gTTSError
from gtts.lang import tts_langs

from voicebot import stt, tts
from voicebot.audio import SAMPLE_RATE, AudioError, to_pcm, to_telegram_voice
from voicebot.languages import LANGUAGES


def test_audio_becomes_16khz_mono(tone):
    assert len(to_pcm(tone)) == pytest.approx(SAMPLE_RATE * 2, rel=0.01)


def test_telegram_voice_is_opus_and_can_be_read_back(tone):
    voice = to_telegram_voice(tone)
    assert voice.startswith(b"OggS") and b"OpusHead" in voice[:100]
    assert len(to_pcm(voice)) == pytest.approx(SAMPLE_RATE * 2, rel=0.05)


def test_broken_audio_raises():
    with pytest.raises(AudioError):
        to_pcm(b"this is not audio")


def test_recognizer_gets_the_chosen_language(tone, monkeypatch):
    monkeypatch.setattr(sr.Recognizer, "recognize_google",
                        lambda self, audio, language: f"{language} {audio.sample_rate}")
    assert stt.speech_to_text(tone, "hy") == "hy-AM 16000"


@pytest.mark.parametrize("raised, expected", [
    (sr.UnknownValueError(), stt.SpeechNotRecognized),
    (sr.RequestError("offline"), stt.ServiceUnavailable),
])
def test_recognizer_errors(tone, monkeypatch, raised, expected):
    def fail(*args, **kwargs):
        raise raised
    monkeypatch.setattr(sr.Recognizer, "recognize_google", fail)
    with pytest.raises(expected):
        stt.speech_to_text(tone, "en")


def test_every_voice_exists_in_gtts():
    assert all(l.tts_code in tts_langs() for l in LANGUAGES.values() if l.tts_code)


def test_armenian_has_no_voice():
    with pytest.raises(tts.VoiceNotAvailable):
        tts.text_to_speech("Բարև", "hy")


def test_voice_service_error(monkeypatch):
    def fail(self, fp):
        raise gTTSError("offline")
    monkeypatch.setattr(tts.gTTS, "write_to_fp", fail)
    with pytest.raises(stt.ServiceUnavailable):
        tts.text_to_speech("Hello", "en")
