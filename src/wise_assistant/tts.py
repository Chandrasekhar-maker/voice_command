"""Text-to-Speech module powered by the ElevenLabs API."""

from typing import Optional

from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs


class TextToSpeech:
    """Synthesizes natural speech audio bytes using ElevenLabs TTS."""

    def __init__(
        self,
        api_key: str,
        voice_id: str = "JBFqnCBsd6RMkjVDRZzb",
        model_id: str = "eleven_flash_v2_5",
        stability: float = 0.5,
        similarity_boost: float = 0.75,
        output_format: str = "mp3_44100_128",
        client: Optional[ElevenLabs] = None,
    ) -> None:
        if not client and not api_key:
            raise ValueError("ELEVENLABS_API_KEY is required for TextToSpeech.")
        self.voice_id = voice_id
        self.model_id = model_id
        self.stability = stability
        self.similarity_boost = similarity_boost
        self.output_format = output_format
        self._client = client or ElevenLabs(api_key=api_key)

    def synthesize(
        self,
        text: str,
        *,
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
    ) -> bytes:
        """Convert assistant text into MP3 audio bytes."""
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("Text for speech synthesis cannot be empty.")

        audio_stream = self._client.text_to_speech.convert(
            voice_id=voice_id or self.voice_id,
            text=cleaned,
            model_id=self.model_id,
            output_format=self.output_format,
            optimize_streaming_latency=4,
            voice_settings=VoiceSettings(
                stability=self.stability if stability is None else stability,
                similarity_boost=(
                    self.similarity_boost
                    if similarity_boost is None
                    else similarity_boost
                ),
            ),
        )
        if isinstance(audio_stream, (bytes, bytearray)):
            return bytes(audio_stream)
        return b"".join(chunk for chunk in audio_stream if chunk)

    def list_voices(self) -> list[dict[str, str]]:
        """Return available ElevenLabs voices as [{voice_id, name}]."""
        response = self._client.voices.get_all()
        voices = getattr(response, "voices", []) or []
        return [
            {"voice_id": v.voice_id, "name": v.name}
            for v in voices
            if getattr(v, "voice_id", None) and getattr(v, "name", None)
        ]
