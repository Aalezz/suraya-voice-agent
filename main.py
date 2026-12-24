"""
Suraya AI - Voice Agent
Main entry point
"""

from dotenv import load_dotenv
load_dotenv(encoding="utf-8")

import asyncio
from core.agent import SurayaAgent
from utils.logger import get_logger

logger = get_logger(__name__)


async def main():
    print("=" * 50)
    print("  🎙️  SURAYA AI — Voice Agent")
    print("  Say the wake word to wake me up")
    print("  Press Ctrl+C to exit")
    print("=" * 50)

    agent = SurayaAgent()
    await agent.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):
        print("\n\n👋 Suraya is shutting down. Goodbye!")
