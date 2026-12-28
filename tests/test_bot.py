"""Send fake updates through the real handlers; nothing goes to Telegram."""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from telebot import types

import bot as app

CHAT = {"id": 7, "type": "private"}
USER = {"id": 7, "is_bot": False, "first_name": "Test"}


@pytest.fixture
def bot():
    bot = app.create_bot("123:TEST")
    bot.threaded = False
    for name in ("send_message", "reply_to", "send_voice", "send_chat_action",
                 "answer_callback_query"):
        setattr(bot, name, MagicMock())
    bot.get_file = MagicMock(return_value=SimpleNamespace(file_path="voice.ogg"))
    bot.download_file = MagicMock(return_value=b"audio")
    return bot


def message(**content):
    data = {"message_id": 1, "date": 0, "chat": CHAT, "from": USER, **content}
    return types.Message.de_json(data)


def voice(seconds):
    return message(voice={"file_id": "f", "file_unique_id": "u", "duration": seconds})


def command(text):
    return message(text=text, entities=[{"type": "bot_command", "offset": 0, "length": len(text)}])


def choose(bot, code):
    bot.process_new_callback_query([types.CallbackQuery.de_json({
        "id": "1", "from": USER, "chat_instance": "1", "data": f"lang:{code}",
        "message": {"message_id": 1, "date": 1, "chat": CHAT, "text": "Choose"}})])


def test_start_sends_help(bot):
    bot.process_new_messages([command("/start")])
    bot.send_message.assert_called_once_with(7, app.HELP)


def test_voice_becomes_text_in_the_chosen_language(bot, monkeypatch):
    monkeypatch.setattr(app, "speech_to_text", lambda data, language: f"{language}: hello")
    choose(bot, "ru")
    bot.process_new_messages([voice(3)])
    assert bot.reply_to.call_args.args[1] == "ru: hello"


def test_long_voice_is_refused(bot):
    bot.process_new_messages([voice(app.MAX_SECONDS + 1)])
    bot.download_file.assert_not_called()
    assert "60 seconds" in bot.reply_to.call_args.args[1]


def test_text_becomes_voice(bot, tone, monkeypatch):
    monkeypatch.setattr(app, "text_to_speech", lambda text, language: tone)
    bot.process_new_messages([message(text="Hello")])
    assert bot.send_voice.call_args.args[1].startswith(b"OggS")


def test_armenian_text_gets_an_explanation(bot):
    choose(bot, "hy")
    bot.process_new_messages([message(text="Բարև")])
    bot.send_voice.assert_not_called()
    assert "no voice" in bot.reply_to.call_args.args[1]
