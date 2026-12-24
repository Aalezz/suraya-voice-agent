import asyncio
import io
import sys

import pytest

import memory.memory_manager as memory_module
from audio.listener import AudioListener
from audio.speaker import AudioSpeaker
from core.agent import SurayaAgent
from core.llm import LLMClient
from memory.memory_manager import MemoryManager


@pytest.fixture(autouse=True)
def memory_file(tmp_path, monkeypatch):
    monkeypatch.setattr(memory_module, "MEMORY_FILE", str(tmp_path / "memory.json"))


class Script:
    """Plays the user, the wake word and Claude, and stops the endless loop when the script runs out."""

    def __init__(self, lines, replies):
        self.lines, self.replies = list(lines), list(replies)
        self.spoken, self.histories = [], []

    async def wait_for_wake_word(self):
        if not self.lines:
            raise KeyboardInterrupt
        return True

    async def listen(self):
        return self.lines.pop(0)

    async def speak(self, text, emotion="friendly"):
        self.spoken.append((text, emotion))

    async def stream_response(self, text, history):
        self.histories.append(history)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        for word in reply.split(" "):
            yield word + " "

    detect_emotion = LLMClient.detect_emotion


def run(lines, replies):
    script = Script(lines, replies)
    agent = SurayaAgent.__new__(SurayaAgent)
    agent.listener = agent.speaker = agent.wake_word = agent.llm = script
    agent.memory = MemoryManager()
    with pytest.raises(KeyboardInterrupt):
        asyncio.run(agent.start())
    return script


def test_second_turn_includes_the_first():
    script = run(["اسمي علي", "ما اسمي؟"], ["أهلًا علي", "اسمك علي"])
    assert script.histories[0] == []
    assert [m["content"].strip() for m in script.histories[1]] == ["اسمي علي", "أهلًا علي"]


def test_memory_is_reloaded_from_disk_with_arabic_text():
    run(["مرحبا"], ["أهلًا"])
    assert MemoryManager().get_messages()[0] == {"role": "user", "content": "مرحبا"}


def test_failed_reply_is_apologised_for_and_not_remembered():
    script = run(["hello"], [RuntimeError("down")])
    assert "Sorry" in script.spoken[-1][0]
    assert MemoryManager().get_messages() == []


def test_arabic_is_asked_for_after_an_arabic_message(monkeypatch):
    calls = []

    class Stream:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *error):
            return False

        @property
        async def text_stream(self):
            yield "ok"

    messages = type("Messages", (), {"stream": lambda self, **options: calls.append(options) or Stream()})()
    llm = LLMClient(type("Client", (), {"messages": messages})())

    async def talk():
        for text in ("Hello", "كيف حالك؟"):
            assert [chunk async for chunk in llm.stream_response(text)] == ["ok"]

    asyncio.run(talk())
    assert ["Reply in Arabic" in call["system"] for call in calls] == [False, True]


@pytest.mark.parametrize("text, emotion", [
    ("Unfortunately it rained", "sad"), ("هذا رائع", "excited"), ("It is noon", "friendly"),
])
def test_emotion(text, emotion):
    assert LLMClient.detect_emotion(None, text) == emotion


def test_keyboard_mode_runs_a_conversation_and_stops_when_the_input_ends(monkeypatch, capsys):
    """The real loop with typed input, as on a computer with no microphone and no extra keys."""
    for name in ("PORCUPINE_ACCESS_KEY", "ELEVENLABS_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setitem(sys.modules, "pyaudio", None)
    monkeypatch.setitem(sys.modules, "pyttsx3", None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setattr("sys.stdin", io.StringIO("\nhello\n\nbye\n"))
    agent = SurayaAgent()
    agent.llm = Script([], ["Hi there", "Goodbye"])
    with pytest.raises(EOFError):
        asyncio.run(agent.start())
    assert [t["suraya"].strip() for t in agent.memory.turns] == ["Hi there", "Goodbye"]
    assert "Goodbye" in capsys.readouterr().out


def test_recorded_sound_reaches_whisper_as_samples(monkeypatch):
    numpy = pytest.importorskip("numpy")
    block = numpy.full(1024, 16384, dtype=numpy.int16).tobytes()

    class Microphone:
        def open(self, **options):
            assert (options["rate"], options["channels"]) == (16000, 1)
            return self

        def read(self, count, exception_on_overflow):
            return block

        def stop_stream(self): ...
        def close(self): ...
        def terminate(self): ...

    class Whisper:
        def transcribe(self, waves, beam_size):
            assert waves.dtype == numpy.float32 and len(waves) == 93 * 1024 and waves[0] == 0.5
            return [type("Segment", (), {"text": text}) for text in (" Hello", " there.")], None

    monkeypatch.setitem(sys.modules, "pyaudio", type("PyAudio", (), {"PyAudio": Microphone, "paInt16": 8}))
    listener = AudioListener.__new__(AudioListener)
    listener.use_whisper, listener.model = True, Whisper()
    assert asyncio.run(listener.listen()) == "Hello there."


def test_elevenlabs_call_matches_the_installed_sdk(monkeypatch):
    elevenlabs = pytest.importorskip("elevenlabs")
    import inspect

    from elevenlabs.client import ElevenLabs

    calls = {}
    client = ElevenLabs(api_key="test")
    signature = inspect.signature(client.text_to_speech.convert)

    class Speech:
        def convert(self, *args, **kwargs):
            signature.bind(*args, **kwargs)
            calls.update(kwargs)
            return iter([b"audio"])

    speaker = AudioSpeaker.__new__(AudioSpeaker)
    speaker.voice_id = "voice"
    speaker.elevenlabs_client = type("Client", (), {"text_to_speech": Speech()})()
    monkeypatch.setattr("elevenlabs.play.play", lambda audio: calls.update(played=b"".join(audio)))
    speaker._speak_elevenlabs_sync("hello", "excited")
    assert calls["text"] == "hello" and calls["played"] == b"audio"
    assert isinstance(calls["voice_settings"], elevenlabs.VoiceSettings)
