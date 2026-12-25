"""Unit tests for the Wise Assistant pipeline using mocked API clients."""

from types import SimpleNamespace

import pytest

from wise_assistant.assistant import WiseAssistant
from wise_assistant.brain import ConversationBrain
from wise_assistant.config import Settings
from wise_assistant.stt import SpeechToText
from wise_assistant.tts import TextToSpeech


def _mock_stt(transcript: str = "Hello assistant") -> SpeechToText:
    client = SimpleNamespace(
        speech_to_text=SimpleNamespace(
            convert=lambda **kwargs: SimpleNamespace(text=transcript)
        )
    )
    return SpeechToText(api_key="test-key", client=client)


def _mock_gemini_brain(chunks: list[str] | None = None) -> ConversationBrain:
    pieces = chunks or ["Hi ", "there!"]
    client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content_stream=lambda **kwargs: iter(
                [SimpleNamespace(text=p) for p in pieces]
            )
        )
    )
    return ConversationBrain(
        provider="gemini",
        api_key="test-key",
        model="gemini-3.5-flash",
        system_prompt="Be concise.",
        client=client,
    )


def _mock_openai_brain(chunks: list[str] | None = None) -> ConversationBrain:
    pieces = chunks or ["OpenAI ", "reply."]
    client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=lambda **kwargs: iter(
                    [
                        SimpleNamespace(
                            choices=[SimpleNamespace(delta=SimpleNamespace(content=p))]
                        )
                        for p in pieces
                    ]
                )
            )
        )
    )
    return ConversationBrain(
        provider="openai",
        api_key="test-key",
        model="gpt-4o-mini",
        system_prompt="Be concise.",
        client=client,
    )


def _mock_tts(audio_chunks: list[bytes] | None = None) -> TextToSpeech:
    chunks = audio_chunks or [b"ID3", b"mp3bytes"]
    client = SimpleNamespace(
        text_to_speech=SimpleNamespace(convert=lambda **kwargs: iter(chunks)),
        voices=SimpleNamespace(
            get_all=lambda: SimpleNamespace(
                voices=[SimpleNamespace(voice_id="v1", name="George")]
            )
        ),
    )
    return TextToSpeech(api_key="test-key", client=client)


def test_settings_validation() -> None:
    bad = Settings(elevenlabs_api_key="", gemini_api_key="", llm_provider="gemini")
    errors = bad.validate()
    assert len(errors) == 2

    good = Settings(
        elevenlabs_api_key="el-key",
        gemini_api_key="gem-key",
        llm_provider="gemini",
    )
    assert good.validate() == []
    assert good.llm_model == "gemini-3.5-flash"


def test_stt_transcribe_and_empty_guard() -> None:
    stt = _mock_stt("  test speech  ")
    assert stt.transcribe(b"RIFFdata") == "test speech"

    with pytest.raises(ValueError, match="empty"):
        stt.transcribe(b"")


def test_brain_streaming_and_history() -> None:
    brain = _mock_gemini_brain(["Hello ", "friend!"])
    streamed = list(brain.think_stream("Hi"))
    assert streamed == ["Hello ", "friend!"]
    assert brain.history == [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello friend!"},
    ]

    brain.reset()
    assert brain.history == []

    oa_brain = _mock_openai_brain(["Sure."])
    assert oa_brain.think("Can you help?") == "Sure."
    assert len(oa_brain.history) == 2


def test_tts_synthesize_and_list_voices() -> None:
    tts = _mock_tts([b"part1", b"part2"])
    assert tts.synthesize("Hello") == b"part1part2"
    assert tts.list_voices() == [{"voice_id": "v1", "name": "George"}]

    with pytest.raises(ValueError, match="empty"):
        tts.synthesize("   ")


def test_assistant_end_to_end_audio_and_text() -> None:
    assistant = WiseAssistant(
        stt=_mock_stt("What is Python?"),
        brain=_mock_gemini_brain(["Python is ", "a programming language."]),
        tts=_mock_tts([b"audio-output"]),
    )

    turn = assistant.respond_to_audio(b"wav-bytes")
    assert turn.user_text == "What is Python?"
    assert turn.assistant_text == "Python is a programming language."
    assert turn.audio_bytes == b"audio-output"
    assert turn.metrics.total_ms >= 0.0

    text_turn = assistant.respond_to_text("Thanks!")
    assert text_turn.user_text == "Thanks!"
    assert text_turn.metrics.stt_ms == 0.0
    assert len(assistant.brain.history) == 4
