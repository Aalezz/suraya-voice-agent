# 🎙️ Surayai AI — Voice Agent

A Python-based voice AI agent that **listens, thinks, and speaks**, in Arabic and English. Built for the Suraya AI platform.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔔 Wake Word | Picovoice Porcupine. "Jarvis" by default; **"Hey Suraya"** with a custom keyword file (`WAKE_WORD_FILE`) |
| 🎤 Speech-to-Text | Records six seconds, then transcribes locally with **faster-whisper**. For Arabic, set `WHISPER_MODEL=turbo` |
| 🧠 LLM Brain | Powered by **Claude (claude-sonnet)** via streaming |
| 🔊 Expressive TTS | Speaks with **emotional tone** using ElevenLabs |
| 💾 Memory | **Remembers past conversations** across sessions |
| ⚡ Streaming | Replies are printed as they are written, then spoken |
| 🛟 Fallbacks | Without a microphone or speech keys, you type and it prints |
| 🆓 Free mode | Runs with a local model through Ollama, with no API key |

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
git clone https://github.com/Aalezz/suraya-voice-agent.git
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

### Or run it free, without an API key

- **In Colab:** [open the notebook](https://colab.research.google.com/github/Aalezz/suraya-voice-agent/blob/main/colab.ipynb). It uses typed messages, because Colab has no microphone.
- **On your computer:** install [Ollama](https://ollama.com/download), run `ollama pull gemma3:12b`, and use the three lines marked in `.env.example`.

---

## 🔑 API Keys

| Key | Where to get it | Required? |
|---|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) | ✅ Yes, unless you use a local model |
| `ELEVENLABS_API_KEY` | [elevenlabs.io](https://elevenlabs.io) | ⭐ Recommended |
| `PORCUPINE_ACCESS_KEY` | [picovoice.ai](https://picovoice.ai) | Optional |

---

## 🧪 Dev Mode (No Hardware Needed)

If you don't have a microphone or speech keys set up, the agent **automatically falls back** to:
- ⌨️ **Keyboard input** instead of microphone
- 🖨️ **Print output** instead of audio playback
- ↩️ **Enter key** to simulate wake word

This makes it easy to test the full pipeline without any hardware.

---

## 🎭 Emotion System

Simple word rules (English and Arabic) pick the tone of voice from the reply:

| Emotion | Trigger words | TTS Effect |
|---|---|---|
| `friendly` | (default) | Warm, balanced |
| `excited` | amazing, wonderful, love | Fast, high energy |
| `sad` | sorry, unfortunately | Slow, soft |
| `serious` | warning, important | Stable, clear |
| `cheerful` | haha, funny, joke | Upbeat, lively |

---

## 🧠 Memory System

Conversations are saved to `memory/memory_store.json` and automatically loaded on startup. The last **10 turns** are sent to Claude as earlier messages.

To clear memory:
```python
from memory.memory_manager import MemoryManager
MemoryManager().clear()
```

---

## ✅ Tests

```bash
pip install anthropic python-dotenv pytest && pytest
```

They need no microphone and no API key.

---

## 🛣️ Roadmap

- [ ] Ship a trained "Hey Suraya" keyword file
- [ ] Web dashboard to view memory + transcripts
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
