"""Draw the README images. Pass an audio file to draw how it is prepared for recognition."""
import array
import sys
from pathlib import Path

import cairosvg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voicebot.audio import SAMPLE_RATE, to_pcm  # noqa: E402

ASSETS = ROOT / "assets"
INK, BLUE, ORANGE, PAPER, MUTED = "#14213d", "#2563eb", "#ea580c", "#f8fafc", "#52607a"
FONT = "Inter, DejaVu Sans, Arial, sans-serif"


def text(x, y, value, size, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')


def save(name, width, height, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
           f'<rect width="{width}" height="{height}" fill="{PAPER}"/>{body}</svg>')
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(ASSETS / name), scale=1.5)


def banner():
    heights = [30, 70, 120, 60, 160, 210, 130, 180, 90, 140, 60, 30]
    bars = "".join(f'<rect x="{690 + i * 22}" y="{160 - h / 2}" width="12" height="{h}" rx="6" '
                   f'fill="{BLUE}"/>' for i, h in enumerate(heights))
    lines = "".join(f'<rect x="1000" y="{y}" width="{w}" height="14" rx="7" fill="{ORANGE}"/>'
                    for y, w in ((103, 180), (138, 130), (173, 165), (208, 90)))
    save("banner.png", 1240, 320,
         text(60, 150, "Speech Text Bot", 60, weight=700)
         + text(60, 200, "Voice to text and text to voice, in Telegram", 24, MUTED)
         + bars + lines)


def pipeline():
    rows = [
        (40, BLUE, [("Voice message", "OGG / Opus"), ("ffmpeg", "16 kHz mono PCM"),
                    ("Google Web Speech", "en, ru, hy"), ("Text reply", "")]),
        (190, ORANGE, [("Text message", "up to 500 characters"), ("gTTS", "en, ru, MP3"),
                       ("ffmpeg", "OGG / Opus"), ("Voice reply", "")]),
    ]
    body = ""
    for y, color, steps in rows:
        for i, (title, note) in enumerate(steps):
            x = 40 + i * 295
            body += (f'<rect x="{x}" y="{y}" width="235" height="100" rx="12" fill="white" '
                     f'stroke="{color}" stroke-width="2.5"/>')
            body += text(x + 117, y + (46 if note else 57), title, 21, weight=600, anchor="middle")
            body += text(x + 117, y + 74, note, 16, MUTED, anchor="middle")
            if i < len(steps) - 1:
                body += (f'<path d="M{x + 243} {y + 50} h36 m-10 -8 l10 8 l-10 8" fill="none" '
                         f'stroke="{color}" stroke-width="3"/>')
    save("pipeline.png", 1200, 330, body)


def waveform(path):
    samples = array.array("h", to_pcm(Path(path).read_bytes()))
    seconds = [i / SAMPLE_RATE for i in range(len(samples))]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 5), sharex=True, layout="constrained")
    top.plot(seconds, [s / 32768 for s in samples], color=BLUE, linewidth=0.5)
    top.set(title="Waveform after conversion to 16 kHz mono", ylabel="Amplitude")
    bottom.specgram(samples, NFFT=512, noverlap=384, Fs=SAMPLE_RATE, cmap="magma", vmin=-40)
    bottom.set(title="Spectrogram", ylabel="Frequency, Hz", xlabel="Time, s",
               xlim=(0, seconds[-1]))
    fig.savefig(ASSETS / "audio.png", dpi=150)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    banner()
    pipeline()
    if len(sys.argv) > 1:
        waveform(sys.argv[1])
