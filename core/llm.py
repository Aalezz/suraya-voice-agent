"""Streams Claude's replies and picks the tone they are spoken in."""

import os
import re
from typing import AsyncGenerator

from anthropic import AsyncAnthropic

from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Suraya, a warm, intelligent, and emotionally aware voice AI assistant.

Key traits:
- You speak naturally and conversationally, like a real person
- You reply in the language the user speaks, including Arabic dialects
- You are empathetic and adapt your tone to the user's emotional state
- You keep responses concise (2-4 sentences max) since you'll be spoken aloud
- You remember earlier turns of the conversation

Important: Never use markdown, bullet points, or numbered lists — your responses are spoken, not read.
Always respond in plain natural speech."""

EMOTION_WORDS = {
    "sad": ["sorry", "apologize", "unfortunately", "sad", "terrible", "آسف", "للأسف", "محزن"],
    "excited": ["amazing", "great", "wonderful", "excited", "love", "fantastic", "رائع", "ممتاز", "مذهل"],
    "serious": ["careful", "warning", "important", "please note", "danger", "انتبه", "تحذير", "مهم", "خطر"],
    "cheerful": ["haha", "funny", "joke", "hilarious", "laugh", "ههه", "نكتة", "مضحك"],
}


class LLMClient:
    def __init__(self, client: AsyncAnthropic | None = None):
        if client is None and not os.getenv("ANTHROPIC_API_KEY"):
            raise ValueError("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        self.client = client or AsyncAnthropic()
        self.model = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-6")

    async def stream_response(self, user_input: str, history: list[dict] | None = None) -> AsyncGenerator[str, None]:
        """Yield the reply as Claude writes it. `history` holds earlier turns as Claude messages."""
        messages = [*(history or []), {"role": "user", "content": user_input}]
        system = SYSTEM_PROMPT
        if re.search(r"[\u0621-\u064A]", user_input):
            # Small local models otherwise stay in English when the earlier turns were English.
            system += "\n\nThe user's last message is in Arabic. Reply in Arabic."
        async with self.client.messages.stream(
            model=self.model, max_tokens=300, system=system, messages=messages
        ) as stream:
            async for text in stream.text_stream:
                yield text

    def detect_emotion(self, text: str) -> str:
        """Rule-based tone for the voice, from words in the reply (English and Arabic)."""
        text = text.lower()
        for emotion, words in EMOTION_WORDS.items():
            if any(word in text for word in words):
                return emotion
        return "friendly"
