"""
Suraya AI — Audio Speaker
Text-to-speech with emotional tone using ElevenLabs.
Falls back to pyttsx3 (offline) or print if unavailable.
"""

import asyncio
import os
import sys
import threading
from utils.logger import get_logger

logger = get_logger(__name__)

EMOTION_SETTINGS = {
    "friendly":  {"stability": 0.6, "similarity_boost": 0.8, "style": 0.3},
    "excited":   {"stability": 0.4, "similarity_boost": 0.9, "style": 0.7},
    "sad":       {"stability": 0.8, "similarity_boost": 0.7, "style": 0.2},
    "serious":   {"stability": 0.9, "similarity_boost": 0.8, "style": 0.1},
    "cheerful":  {"stability": 0.4, "similarity_boost": 0.85, "style": 0.8},
    "neutral":   {"stability": 0.75, "similarity_boost": 0.75, "style": 0.0},
}


class AudioSpeaker:
    def __init__(self):
        self.elevenlabs_client = None
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
        self.use_elevenlabs = False
        self.use_pyttsx3 = False
        self._try_init_elevenlabs()
        if not self.use_elevenlabs:
            self._try_init_pyttsx3()

    def _try_init_elevenlabs(self):
        try:
            from elevenlabs.client import ElevenLabs
            api_key = os.getenv("ELEVENLABS_API_KEY")
            if not api_key:
                logger.warning("ELEVENLABS_API_KEY not set.")
                return
            self.elevenlabs_client = ElevenLabs(api_key=api_key)
            self.use_elevenlabs = True
            logger.info("ElevenLabs TTS initialized.")
        except ImportError:
            logger.warning("elevenlabs not installed.")
        except Exception as e:
            logger.warning(f"ElevenLabs init failed: {e}")

    def _try_init_pyttsx3(self):
        try:
            import pyttsx3
            self.use_pyttsx3 = True
            logger.info("pyttsx3 TTS fallback initialized.")
        except ImportError:
            logger.warning("pyttsx3 not installed. Using print fallback.")
        except Exception as e:
            logger.warning(f"pyttsx3 init failed: {e}")

    async def speak(self, text: str, emotion: str = "friendly"):
        """Print response and speak in background thread."""
        sys.stdout.write(f"\n🔊 Suraya [{emotion}]: {text}\n\n")
        sys.stdout.flush()

        if self.use_elevenlabs:
            t = threading.Thread(target=self._speak_elevenlabs_sync, args=(text, emotion), daemon=True)
            t.start()
            t.join()
        elif self.use_pyttsx3:
            t = threading.Thread(target=self._speak_pyttsx3_sync, args=(text, emotion), daemon=True)
            t.start()
            t.join()

    def _speak_pyttsx3_sync(self, text: str, emotion: str):
        """Each call creates a fresh engine to avoid Windows COM loop conflicts."""
        try:
            import pyttsx3
            rate_map = {"excited": 200, "cheerful": 195, "sad": 150, "serious": 165, "friendly": 175, "neutral": 170}
            vol_map  = {"excited": 1.0, "cheerful": 1.0, "sad": 0.7, "serious": 0.9, "friendly": 0.9, "neutral": 0.85}
            engine = pyttsx3.init()
            engine.setProperty("rate", rate_map.get(emotion, 175))
            engine.setProperty("volume", vol_map.get(emotion, 0.9))
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            logger.error(f"pyttsx3 error: {e}")

    def _speak_elevenlabs_sync(self, text: str, emotion: str):
        try:
            from elevenlabs import VoiceSettings
            from elevenlabs.play import play
            settings = EMOTION_SETTINGS.get(emotion, EMOTION_SETTINGS["neutral"])
            audio = self.elevenlabs_client.text_to_speech.convert(
                voice_id=self.voice_id,
                text=text,
                model_id="eleven_multilingual_v2",
                voice_settings=VoiceSettings(
                    stability=settings["stability"],
                    similarity_boost=settings["similarity_boost"],
                    style=settings["style"],
                    use_speaker_boost=True,
                ),
            )
            play(audio)
        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {e}")
