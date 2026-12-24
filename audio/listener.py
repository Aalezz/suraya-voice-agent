"""
Suraya AI — Audio Listener
Records microphone audio and transcribes with faster-whisper.
Falls back to text input for dev/testing environments.
"""

import asyncio
import os
import sys
from utils.logger import get_logger

logger = get_logger(__name__)

RECORD_SECONDS = 6
SAMPLE_RATE = 16000


def has_microphone() -> bool:
    import pyaudio

    audio = pyaudio.PyAudio()
    try:
        audio.get_default_input_device_info()
        return True
    except OSError:
        return False
    finally:
        audio.terminate()


class AudioListener:
    def __init__(self):
        self.model = None
        self.use_whisper = False
        self._try_load_whisper()

    def _try_load_whisper(self):
        try:
            from faster_whisper import WhisperModel

            if not has_microphone():
                logger.warning("No microphone found. Using text input fallback.")
                return
            model_size = os.getenv("WHISPER_MODEL", "base")
            self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
            self.use_whisper = True
            logger.info(f"Whisper model '{model_size}' loaded.")
        except ImportError as e:
            logger.warning(f"{e.name} is not installed. Using text input fallback.")
        except Exception as e:
            logger.warning(f"Whisper load failed: {e}. Using text input fallback.")

    async def listen(self) -> str:
        if self.use_whisper:
            return await self._record_and_transcribe()
        else:
            return await self._text_fallback()

    async def _record_and_transcribe(self) -> str:
        try:
            loop = asyncio.get_event_loop()
            return self.transcribe(await loop.run_in_executor(None, self._record))
        except Exception as e:
            logger.error(f"Recording/transcription error: {e}")
            return ""

    def _record(self) -> bytes:
        """Return a few seconds from the microphone as 16-bit mono samples."""
        import pyaudio

        audio = pyaudio.PyAudio()
        stream = audio.open(format=pyaudio.paInt16, channels=1, rate=SAMPLE_RATE, input=True, frames_per_buffer=1024)
        print(f"  🔴 Recording for up to {RECORD_SECONDS}s... (speak now)", flush=True)
        blocks = [
            stream.read(1024, exception_on_overflow=False) for _ in range(int(SAMPLE_RATE / 1024 * RECORD_SECONDS))
        ]
        stream.stop_stream()
        stream.close()
        audio.terminate()
        return b"".join(blocks)

    def transcribe(self, samples: bytes) -> str:
        # Whisper gets the samples themselves. Given a file, faster-whisper 1.2.1 fails with PyAV 19.
        import numpy as np

        waves = np.frombuffer(samples, dtype=np.int16).astype(np.float32) / 32768
        segments, _ = self.model.transcribe(waves, beam_size=5)
        return " ".join(segment.text.strip() for segment in segments)

    async def _text_fallback(self) -> str:
        loop = asyncio.get_event_loop()
        sys.stdout.write("  >> Type your message: ")
        sys.stdout.flush()
        text = await loop.run_in_executor(None, sys.stdin.readline)
        if not text:
            raise EOFError
        return text.strip()
