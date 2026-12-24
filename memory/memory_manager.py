"""
Suraya AI — Memory Manager
Stores and retrieves conversation history across sessions.
Uses a local JSON file for persistence.
"""

import json
import os
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "memory_store.json")
MAX_TURNS_IN_CONTEXT = 10  # How many past turns to inject into LLM context
MAX_STORED_TURNS = 100     # How many turns to keep on disk


class MemoryManager:
    def __init__(self):
        self.turns = []
        self._load()

    def _load(self):
        """Load memory from disk."""
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE, encoding="utf-8") as f:
                    data = json.load(f)
                    self.turns = data.get("turns", [])
                logger.info(f"Loaded {len(self.turns)} memory turns from disk.")
            except Exception as e:
                logger.warning(f"Could not load memory: {e}")
                self.turns = []
        else:
            self.turns = []

    def _save(self):
        """Save memory to disk."""
        try:
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump({"turns": self.turns[-MAX_STORED_TURNS:]}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Could not save memory: {e}")

    def save_turn(self, user_text: str, agent_text: str):
        """Save a conversation turn."""
        self.turns.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_text,
            "suraya": agent_text,
        })
        self._save()
        logger.info("Turn saved to memory.")

    def get_messages(self) -> list[dict]:
        """Return the most recent turns as Claude messages."""
        messages = []
        for turn in self.turns[-MAX_TURNS_IN_CONTEXT:]:
            messages.append({"role": "user", "content": turn["user"]})
            messages.append({"role": "assistant", "content": turn["suraya"]})
        return messages

    def clear(self):
        """Clear all memory."""
        self.turns = []
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
        logger.info("Memory cleared.")

    def summary(self) -> str:
        """Return a short summary of memory state."""
        return f"{len(self.turns)} turns stored in memory."
