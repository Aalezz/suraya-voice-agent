"""
Suraya AI — LLM Client
Handles streaming responses from Claude API with emotion detection
"""

import os
import anthropic
from typing import AsyncGenerator
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Suraya, a warm, intelligent, and emotionally aware voice AI assistant.

Key traits:
- You speak naturally and conversationally, like a real person
- You are empathetic and adapt your tone to the user's emotional state
- You keep responses concise (2-4 sentences max) since you'll be spoken aloud
- You remember context from the conversation history provided
- You are part of the Suraya AI platform

Important: Never use markdown, bullet points, or numbered lists — your responses are spoken, not read.
Always respond in plain natural speech."""


class LLMClient:
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment variables.")
        self.client = anthropic.Anthropic(api_key=api_key)

    async def stream_response(
        self, user_input: str, memory_context: str = ""
    ) -> AsyncGenerator[str, None]:
        """Stream response from Claude, yielding text chunks."""

        messages = []

        # Inject memory as context if available
        if memory_context:
            messages.append({
                "role": "user",
                "content": f"[Conversation history for context]\n{memory_context}\n[End of history]\n\nNow the user says: {user_input}"
            })
        else:
            messages.append({"role": "user", "content": user_input})

        try:
            with self.client.messages.stream(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                system=SYSTEM_PROMPT,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except Exception as e:
            logger.error(f"LLM streaming error: {e}")
            yield "Sorry, I had trouble thinking of a response. Please try again."

    def detect_emotion(self, text: str) -> str:
        """
        Simple rule-based emotion detection from response text.
        Returns emotion tag used by TTS for voice modulation.
        """
        text_lower = text.lower()

        if any(w in text_lower for w in ["sorry", "apologize", "unfortunately", "sad", "terrible"]):
            return "sad"
        elif any(w in text_lower for w in ["amazing", "great", "wonderful", "excited", "love", "fantastic"]):
            return "excited"
        elif any(w in text_lower for w in ["careful", "warning", "important", "please note", "danger"]):
            return "serious"
        elif any(w in text_lower for w in ["haha", "funny", "joke", "hilarious", "laugh"]):
            return "cheerful"
        else:
            return "friendly"
