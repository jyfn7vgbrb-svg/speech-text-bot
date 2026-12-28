import io
import math
import struct
import sys
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def tone() -> bytes:
    """One second of a 440 Hz tone as a 44.1 kHz stereo WAV file."""
    rate = 44_100
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as file:
        file.setnchannels(2)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes(b"".join(
            struct.pack("<hh", *[int(12_000 * math.sin(2 * math.pi * 440 * i / rate))] * 2)
            for i in range(rate)))
    return buffer.getvalue()
