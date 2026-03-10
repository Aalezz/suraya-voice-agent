# 🎙️ Suraya AI — Voice Agent

A Python-based voice AI agent that **listens, thinks, and speaks** with emotional intelligence. Built for the Suraya AI platform.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔔 Wake Word | Activates on **"Hey Suraya"** using Picovoice Porcupine |
| 🎤 Speech-to-Text | Real-time transcription with **faster-whisper** |
| 🧠 LLM Brain | Powered by **Claude (claude-sonnet)** via streaming |
| 🔊 Expressive TTS | Speaks with **emotional tone** using ElevenLabs |
| 💾 Memory | **Remembers past conversations** across sessions |
| ⚡ Streaming | Responses stream in real-time — no lag |
| 🛟 Fallbacks | Works without hardware (keyboard + print mode for dev) |

---

## 🗂️ Project Structure

```
suraya-voice-agent/
├── main.py                  # Entry point
├── core/
│   ├── agent.py             # Main orchestrator loop
│   └── llm.py               # Claude API + streaming + emotion detection
├── audio/
│   ├── wake_word.py         # Wake word detection (Porcupine)
│   ├── listener.py          # Microphone recording + Whisper STT
│   └── speaker.py           # ElevenLabs / pyttsx3 TTS with emotion
├── memory/
│   ├── memory_manager.py    # Persistent JSON-based conversation memory
│   └── memory_store.json    # Auto-generated memory file (gitignored)
├── utils/
│   └── logger.py            # Logging utility
├── requirements.txt
└── .env.example
```

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/suraya-voice-agent.git
cd suraya-voice-agent
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note on PyAudio:** If installation fails on macOS:
> ```bash
> brew install portaudio && pip install pyaudio
> ```
> On Linux: `sudo apt-get install portaudio19-dev`

### 3. Set up environment variables
```bash
cp .env.example .env
# Then edit .env with your API keys
```

### 4. Run the agent
```bash
python main.py
```

---

## 🔑 API Keys

| Key | Where to get it | Required? |
|---|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) | ✅ Yes |
| `ELEVENLABS_API_KEY` | [elevenlabs.io](https://elevenlabs.io) | ⭐ Recommended |
| `PORCUPINE_ACCESS_KEY` | [picovoice.ai](https://picovoice.ai) | Optional |

---

## 🧪 Dev Mode (No Hardware Needed)

If you don't have a microphone or API keys set up, the agent **automatically falls back** to:
- ⌨️ **Keyboard input** instead of microphone
- 🖨️ **Print output** instead of audio playback
- ↩️ **Enter key** to simulate wake word

This makes it easy to test the full pipeline without any hardware.

---

## 🎭 Emotion System

Suraya detects emotional tone from its own responses and adjusts the voice:

| Emotion | Trigger words | TTS Effect |
|---|---|---|
| `friendly` | (default) | Warm, balanced |
| `excited` | amazing, wonderful, love | Fast, high energy |
| `sad` | sorry, unfortunately | Slow, soft |
| `serious` | warning, important | Stable, clear |
| `cheerful` | haha, funny, joke | Upbeat, lively |

---

## 🧠 Memory System

Conversations are saved to `memory/memory_store.json` and automatically loaded on startup. The last **10 turns** are injected into each LLM prompt as context.

To clear memory:
```python
from memory.memory_manager import MemoryManager
MemoryManager().clear()
```

---

## 🛣️ Roadmap

- [ ] Custom "Hey Suraya" wake word model (Porcupine custom keyword)
- [ ] Web dashboard to view memory + transcripts
- [ ] Multi-language support
- [ ] Real-time voice activity detection (VAD) for smarter recording
- [ ] Tool use: web search, calendar, reminders

---

## 🤝 Contributing

Pull requests are welcome! Please open an issue first to discuss what you'd like to change.

---

## 📄 License

MIT License — feel free to use, modify, and build on this.

---

*Built with ❤️ for Suraya AI*
