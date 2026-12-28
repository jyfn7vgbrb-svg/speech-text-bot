![Speech Text Bot](assets/banner.png)

# Speech Text Bot

A Telegram bot that writes down voice messages and reads text messages aloud. The same functions
also work from the terminal, including with a microphone.

## How it works

![Pipeline](assets/pipeline.png)

Every recording is converted to 16 kHz mono before recognition. This sample is a synthetic voice
saying "Hello! This is a test of the speech to text bot":

![Waveform and spectrogram](assets/audio.png)

## Languages

| Language | Voice to text | Text to voice |
|---|---|---|
| English | yes | yes |
| Russian | yes | yes |
| Armenian | yes | no, gTTS has no Armenian voice |

## Install

Python 3.10 or newer. ffmpeg is installed together with the requirements.

```bash
git clone https://github.com/jyfn7vgbrb-svg/speech-text-bot.git
cd speech-text-bot
pip install -r requirements.txt
```

## Run the bot

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy its token.
2. Copy `.env.example` to `.env` and paste the token after `BOT_TOKEN=`.
3. Run `python bot.py`.

Use `/lang` in the chat to change the language.

## Use it from the terminal

```bash
python cli.py listen --seconds 5 --lang hy     # microphone to text
python cli.py transcribe voice.ogg --lang ru   # audio file to text
python cli.py say "Hello" --out hello.mp3      # text to voice
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests replace Google and Telegram with fakes, so they need no token or internet connection.

## Limits

- Recognition and voices are Google services: audio and text are sent to Google, and an internet
  connection is required.
- Voice messages can be up to 60 seconds and text up to 500 characters.
- The chosen language is reset when the bot restarts.

## Author

**Erik Hovhannisyan** · [GitHub](https://github.com/jyfn7vgbrb-svg) · [MIT License](LICENSE)
