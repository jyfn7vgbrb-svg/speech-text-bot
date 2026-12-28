"""Telegram bot: voice message -> text, text message -> voice."""
import logging
import os

import telebot
from dotenv import load_dotenv
from telebot import types

from voicebot.audio import AudioError, to_telegram_voice
from voicebot.languages import DEFAULT_LANGUAGE, LANGUAGES
from voicebot.stt import ServiceUnavailable, SpeechNotRecognized, speech_to_text
from voicebot.tts import VoiceNotAvailable, text_to_speech

MAX_SECONDS = 60
MAX_CHARS = 500
HELP = (
    "Send me a voice message and I will write it down.\n"
    "Send me text and I will read it aloud.\n\n"
    "/lang - choose the language"
)

log = logging.getLogger(__name__)


def create_bot(token: str) -> telebot.TeleBot:
    bot = telebot.TeleBot(token)
    chosen: dict[int, str] = {}  # chat id -> language, kept until the bot restarts

    def language_of(chat_id: int) -> str:
        return chosen.get(chat_id, DEFAULT_LANGUAGE)

    @bot.message_handler(commands=["start", "help"])
    def send_help(message):
        bot.send_message(message.chat.id, HELP)

    @bot.message_handler(commands=["lang"])
    def ask_language(message):
        keyboard = types.InlineKeyboardMarkup()
        for code, language in LANGUAGES.items():
            keyboard.add(types.InlineKeyboardButton(language.name, callback_data=f"lang:{code}"))
        bot.send_message(message.chat.id, "Choose the language:", reply_markup=keyboard)

    @bot.callback_query_handler(func=lambda call: (call.data or "").startswith("lang:"))
    def set_language(call):
        code = call.data.removeprefix("lang:")
        bot.answer_callback_query(call.id)
        if code in LANGUAGES and call.message:
            chosen[call.message.chat.id] = code
            bot.send_message(call.message.chat.id, f"Language: {LANGUAGES[code].name}")

    @bot.message_handler(content_types=["voice"])
    def transcribe(message):
        if message.voice.duration > MAX_SECONDS:
            bot.reply_to(message, f"Please send up to {MAX_SECONDS} seconds.")
            return
        bot.send_chat_action(message.chat.id, "typing")
        try:
            data = bot.download_file(bot.get_file(message.voice.file_id).file_path)
            answer = speech_to_text(data, language_of(message.chat.id))
        except SpeechNotRecognized:
            answer = "I could not make out any speech. Is the right /lang selected?"
        except AudioError:
            answer = "I could not read this audio."
        except ServiceUnavailable:
            log.exception("Speech recognition failed")
            answer = "The speech service is not available. Please try again later."
        bot.reply_to(message, answer)

    @bot.message_handler(content_types=["text"])
    def speak(message):
        if len(message.text) > MAX_CHARS:
            bot.reply_to(message, f"Please send up to {MAX_CHARS} characters.")
            return
        language = language_of(message.chat.id)
        bot.send_chat_action(message.chat.id, "record_voice")
        try:
            voice = to_telegram_voice(text_to_speech(message.text, language))
        except VoiceNotAvailable:
            bot.reply_to(message, f"I can understand {LANGUAGES[language].name} speech, "
                                  "but I have no voice for it. Choose another /lang.")
        except (AudioError, ServiceUnavailable):
            log.exception("Speech synthesis failed")
            bot.reply_to(message, "The voice service is not available. Please try again later.")
        else:
            bot.send_voice(message.chat.id, voice)

    return bot


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN is missing. Copy .env.example to .env and add your token.")
    log.info("Bot is running. Press Ctrl+C to stop.")
    create_bot(token).infinity_polling()


if __name__ == "__main__":
    main()
