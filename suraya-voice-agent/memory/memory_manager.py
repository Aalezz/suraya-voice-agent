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
                with open(MEMORY_FILE, "r") as f:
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
            with open(MEMORY_FILE, "w") as f:
                json.dump({"turns": self.turns[-MAX_STORED_TURNS:]}, f, indent=2)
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

    def get_context(self) -> str:
        """
        Build a context string from recent turns to inject into LLM prompt.
        Returns empty string if no history.
        """
        recent = self.turns[-MAX_TURNS_IN_CONTEXT:]
        if not recent:
            return ""

        lines = []
        for turn in recent:
            ts = turn.get("timestamp", "")[:10]  # date only
            lines.append(f"[{ts}] User: {turn['user']}")
            lines.append(f"[{ts}] Suraya: {turn['suraya']}")

        return "\n".join(lines)

    def clear(self):
        """Clear all memory."""
        self.turns = []
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
        logger.info("Memory cleared.")

    def summary(self) -> str:
        """Return a short summary of memory state."""
        return f"{len(self.turns)} turns stored in memory."
