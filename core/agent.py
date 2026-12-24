"""
Suraya AI — Core Agent
Orchestrates wake word, STT, LLM, TTS pipeline
"""

from audio.listener import AudioListener
from audio.speaker import AudioSpeaker
from audio.wake_word import WakeWordDetector
from core.llm import LLMClient
from memory.memory_manager import MemoryManager
from utils.logger import get_logger

logger = get_logger(__name__)


class SurayaAgent:
    def __init__(self):
        self.listener = AudioListener()
        self.speaker = AudioSpeaker()
        self.wake_word = WakeWordDetector()
        self.llm = LLMClient()
        self.memory = MemoryManager()
        self.is_listening = False

    async def start(self):
        """Main loop: detect wake word → listen → think → speak"""
        logger.info("Suraya agent started.")

        while True:
            # 1. Wait for wake word
            print("\n😴 Waiting for the wake word...")
            detected = await self.wake_word.wait_for_wake_word()

            if not detected:
                continue

            print("✅ Wake word detected!")
            await self.speaker.speak("Yes, I'm here.", emotion="friendly")

            # 2. Listen to user speech
            print("🎤 Listening...")
            user_text = await self.listener.listen()

            if not user_text or len(user_text.strip()) < 2:
                await self.speaker.speak("I didn't catch that. Try again.", emotion="neutral")
                continue

            print(f"👤 You said: {user_text}")

            # 3. Retrieve memory context
            history = self.memory.get_messages()

            # 4. Get LLM response (streaming)
            print("🤖 Suraya is thinking...")
            full_response = ""
            try:
                async for chunk in self.llm.stream_response(user_text, history):
                    full_response += chunk
                    print(chunk, end="", flush=True)
            except Exception as e:
                # Do not save the failed turn: it would be sent back as part of the conversation.
                logger.error(f"LLM error: {e}")
                await self.speaker.speak("Sorry, I had trouble thinking of a response. Please try again.", emotion="sad")
                continue

            print()  # newline after streamed response

            # 5. Detect emotion and speak
            emotion = self.llm.detect_emotion(full_response)
            await self.speaker.speak(full_response, emotion=emotion)

            # 6. Save to memory
            self.memory.save_turn(user_text, full_response)

            logger.info(f"Turn complete. Emotion: {emotion}")
