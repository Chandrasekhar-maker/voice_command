"""Speech-to-Text module powered by the ElevenLabs Scribe API."""

from io import BytesIO
from typing import Optional

from elevenlabs.client import ElevenLabs


class SpeechToText:
    """Transcribes recorded audio bytes into text using ElevenLabs Scribe."""

    def __init__(
        self,
        api_key: str,
        model_id: str = "scribe_v1",
        client: Optional[ElevenLabs] = None,
    ) -> None:
        if not client and not api_key:
            raise ValueError("ELEVENLABS_API_KEY is required for SpeechToText.")
        self.model_id = model_id
        self._client = client or ElevenLabs(api_key=api_key)

    def transcribe(
        self,
        audio_bytes: bytes,
        *,
        filename: str = "recording.wav",
        language_code: Optional[str] = None,
    ) -> str:
        """Convert raw audio bytes (WAV/MP3/WebM) into a clean text transcript."""
        if not audio_bytes:
            raise ValueError("Audio input is empty.")

        audio_buffer = BytesIO(audio_bytes)
        audio_buffer.name = filename

        kwargs = {
            "model_id": self.model_id,
            "file": audio_buffer,
        }
        if language_code:
            kwargs["language_code"] = language_code

        response = self._client.speech_to_text.convert(**kwargs)
        text = getattr(response, "text", "") or ""
        return text.strip()
