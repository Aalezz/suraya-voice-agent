"""
Suraya AI — Audio Listener
Records microphone audio and transcribes with faster-whisper.
Falls back to text input for dev/testing environments.
"""

import asyncio
import os
import sys
import tempfile
from utils.logger import get_logger

logger = get_logger(__name__)

RECORD_SECONDS = 6
SAMPLE_RATE = 16000


class AudioListener:
    def __init__(self):
        self.model = None
        self.use_whisper = False
        self._try_load_whisper()

    def _try_load_whisper(self):
        try:
            from faster_whisper import WhisperModel
            model_size = os.getenv("WHISPER_MODEL", "base")
            self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
            self.use_whisper = True
            logger.info(f"Whisper model '{model_size}' loaded.")
        except ImportError:
            logger.warning("faster-whisper not installed. Using text input fallback.")
        except Exception as e:
            logger.warning(f"Whisper load failed: {e}. Using text input fallback.")

    async def listen(self) -> str:
        if self.use_whisper:
            return await self._record_and_transcribe()
        else:
            return await self._text_fallback()

    async def _record_and_transcribe(self) -> str:
        try:
            import pyaudio
            import wave as wv

            loop = asyncio.get_event_loop()

            def _record():
                pa = pyaudio.PyAudio()
                stream = pa.open(
                    format=pyaudio.paInt16,
                    channels=1,
                    rate=SAMPLE_RATE,
                    input=True,
                    frames_per_buffer=1024,
                )
                print(f"  🔴 Recording for up to {RECORD_SECONDS}s... (speak now)", flush=True)
                frames = []
                for _ in range(0, int(SAMPLE_RATE / 1024 * RECORD_SECONDS)):
                    data = stream.read(1024, exception_on_overflow=False)
                    frames.append(data)
                stream.stop_stream()
                stream.close()
                pa.terminate()
                return frames

            frames = await loop.run_in_executor(None, _record)

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                tmp_path = f.name
                wf = wv.open(tmp_path, "wb")
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(b"".join(frames))
                wf.close()

            segments, _ = self.model.transcribe(tmp_path, beam_size=5)
            text = " ".join([seg.text for seg in segments]).strip()
            os.unlink(tmp_path)
            return text

        except Exception as e:
            logger.error(f"Recording/transcription error: {e}")
            return ""

    async def _text_fallback(self) -> str:
        loop = asyncio.get_event_loop()
        sys.stdout.write("  >> Type your message: ")
        sys.stdout.flush()
        text = await loop.run_in_executor(None, sys.stdin.readline)
        return text.strip()
