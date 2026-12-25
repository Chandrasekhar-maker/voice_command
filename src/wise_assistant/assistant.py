"""Pipeline orchestrator for Wise Assistant (Listen -> Think -> Speak)."""

from collections.abc import Iterator
from dataclasses import dataclass
import time
from typing import Optional

from wise_assistant.brain import ConversationBrain
from wise_assistant.config import Settings
from wise_assistant.stt import SpeechToText
from wise_assistant.tts import TextToSpeech


@dataclass(frozen=True)
class TurnMetrics:
    """Latency breakdown in milliseconds for a single conversation turn."""

    stt_ms: float
    llm_ms: float
    tts_ms: float
    total_ms: float


@dataclass(frozen=True)
class AssistantTurn:
    """Complete output of a single Listen -> Think -> Speak turn."""

    user_text: str
    assistant_text: str
    audio_bytes: bytes
    metrics: TurnMetrics


class TurnStream:
    """Streams LLM text chunks live, then finalizes audio synthesis and metrics."""

    def __init__(
        self,
        *,
        user_text: str,
        stt_ms: float,
        turn_start: float,
        brain: ConversationBrain,
        tts: TextToSpeech,
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
    ) -> None:
        self.user_text = user_text
        self._stt_ms = stt_ms
        self._turn_start = turn_start
        self._brain = brain
        self._tts = tts
        self._voice_id = voice_id
        self._stability = stability
        self._similarity_boost = similarity_boost
        self.result: Optional[AssistantTurn] = None

    def stream_text(self) -> Iterator[str]:
        """Yield LLM text chunks, then synthesize TTS audio in a single fast call."""
        t_llm = time.perf_counter()
        chunks: list[str] = []
        for piece in self._brain.think_stream(self.user_text):
            chunks.append(piece)
            yield piece
        llm_ms = (time.perf_counter() - t_llm) * 1000

        assistant_text = "".join(chunks).strip()
        t_tts = time.perf_counter()
        audio_bytes = self._tts.synthesize(
            assistant_text,
            voice_id=self._voice_id,
            stability=self._stability,
            similarity_boost=self._similarity_boost,
        )
        tts_ms = (time.perf_counter() - t_tts) * 1000
        total_ms = (time.perf_counter() - self._turn_start) * 1000

        self.result = AssistantTurn(
            user_text=self.user_text,
            assistant_text=assistant_text,
            audio_bytes=audio_bytes,
            metrics=TurnMetrics(
                stt_ms=round(self._stt_ms, 1),
                llm_ms=round(llm_ms, 1),
                tts_ms=round(tts_ms, 1),
                total_ms=round(total_ms, 1),
            ),
        )


class WiseAssistant:
    """Coordinates speech-to-text, streaming LLM reasoning, and text-to-speech."""

    def __init__(
        self,
        *,
        stt: SpeechToText,
        brain: ConversationBrain,
        tts: TextToSpeech,
    ) -> None:
        self.stt = stt
        self.brain = brain
        self.tts = tts

    @classmethod
    def from_settings(cls, settings: Settings) -> "WiseAssistant":
        """Build a WiseAssistant instance from validated Settings."""
        errors = settings.validate()
        if errors:
            raise ValueError("Invalid configuration: " + " ".join(errors))

        llm_api_key = (
            settings.gemini_api_key
            if settings.llm_provider == "gemini"
            else settings.openai_api_key
        )
        return cls(
            stt=SpeechToText(
                api_key=settings.elevenlabs_api_key,
                model_id=settings.elevenlabs_stt_model,
            ),
            brain=ConversationBrain(
                provider=settings.llm_provider,  # type: ignore[arg-type]
                api_key=llm_api_key,
                model=settings.llm_model,
                system_prompt=settings.system_prompt,
            ),
            tts=TextToSpeech(
                api_key=settings.elevenlabs_api_key,
                voice_id=settings.elevenlabs_voice_id,
                model_id=settings.elevenlabs_tts_model,
                stability=settings.elevenlabs_stability,
                similarity_boost=settings.elevenlabs_similarity_boost,
            ),
        )

    def reset(self) -> None:
        """Reset conversation memory."""
        self.brain.reset()

    def transcribe_audio(
        self, audio_bytes: bytes, *, filename: str = "recording.wav"
    ) -> tuple[str, float]:
        """Transcribe audio bytes and return (text, stt_ms)."""
        t_stt = time.perf_counter()
        user_text = self.stt.transcribe(audio_bytes, filename=filename)
        stt_ms = (time.perf_counter() - t_stt) * 1000
        if not user_text:
            raise ValueError("No speech detected in the audio recording.")
        return user_text, stt_ms

    def start_stream(
        self,
        user_text: str,
        *,
        stt_ms: float = 0.0,
        turn_start: Optional[float] = None,
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
    ) -> TurnStream:
        """Create a TurnStream for live word-by-word output and voice synthesis."""
        return TurnStream(
            user_text=user_text,
            stt_ms=stt_ms,
            turn_start=turn_start or time.perf_counter(),
            brain=self.brain,
            tts=self.tts,
            voice_id=voice_id,
            stability=stability,
            similarity_boost=similarity_boost,
        )

    def respond_to_audio(
        self,
        audio_bytes: bytes,
        *,
        filename: str = "recording.wav",
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
    ) -> AssistantTurn:
        """Run the full Listen -> Think -> Speak pipeline on recorded audio."""
        t0 = time.perf_counter()
        user_text, stt_ms = self.transcribe_audio(audio_bytes, filename=filename)
        stream = self.start_stream(
            user_text,
            stt_ms=stt_ms,
            turn_start=t0,
            voice_id=voice_id,
            stability=stability,
            similarity_boost=similarity_boost,
        )
        for _ in stream.stream_text():
            pass
        assert stream.result is not None
        return stream.result

    def respond_to_text(
        self,
        text: str,
        *,
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
    ) -> AssistantTurn:
        """Run Think -> Speak for text input."""
        stream = self.start_stream(
            text,
            stt_ms=0.0,
            voice_id=voice_id,
            stability=stability,
            similarity_boost=similarity_boost,
        )
        for _ in stream.stream_text():
            pass
        assert stream.result is not None
        return stream.result
