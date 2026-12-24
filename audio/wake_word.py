"""
Suraya AI — Wake Word Detector
Falls back to keyboard input for dev/testing.
"""

import os
import asyncio
import sys
from utils.logger import get_logger

logger = get_logger(__name__)


class WakeWordDetector:
    def __init__(self):
        self.use_porcupine = False
        self.porcupine = None
        self._try_init_porcupine()

    def _try_init_porcupine(self):
        try:
            import pvporcupine
            access_key = os.getenv("PORCUPINE_ACCESS_KEY")
            if not access_key:
                logger.warning("PORCUPINE_ACCESS_KEY not set. Using keyboard fallback.")
                return
            custom = os.getenv("WAKE_WORD_FILE")  # a "Hey Suraya" .ppn file trained at console.picovoice.ai
            options = {"keyword_paths": [custom]} if custom else {"keywords": [os.getenv("WAKE_WORD", "jarvis")]}
            self.porcupine = pvporcupine.create(access_key=access_key, **options)
            self.use_porcupine = True
            logger.info("Porcupine wake word engine initialized.")
        except ImportError:
            logger.warning("pvporcupine not installed. Using keyboard fallback.")
        except Exception as e:
            logger.warning(f"Porcupine init failed: {e}. Using keyboard fallback.")

    async def wait_for_wake_word(self) -> bool:
        if self.use_porcupine:
            return await self._porcupine_listen()
        else:
            return await self._keyboard_fallback()

    async def _keyboard_fallback(self) -> bool:
        loop = asyncio.get_event_loop()
        sys.stdout.write("\n  >> Press ENTER to wake Suraya...\n")
        sys.stdout.flush()
        if not await loop.run_in_executor(None, sys.stdin.readline):
            raise EOFError
        return True

    async def _porcupine_listen(self) -> bool:
        try:
            import pyaudio, struct
            pa = pyaudio.PyAudio()
            stream = pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.porcupine.frame_length,
            )
            loop = asyncio.get_event_loop()
            def _listen_blocking():
                while True:
                    pcm = stream.read(self.porcupine.frame_length, exception_on_overflow=False)
                    pcm = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
                    if self.porcupine.process(pcm) >= 0:
                        break
            await loop.run_in_executor(None, _listen_blocking)
            stream.stop_stream()
            stream.close()
            pa.terminate()
            return True
        except Exception as e:
            logger.error(f"Porcupine listening error: {e}. Using keyboard fallback.")
            self.use_porcupine = False
            return await self._keyboard_fallback()

    def __del__(self):
        if self.porcupine:
            self.porcupine.delete()
