

from dataclasses import dataclass, field
import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_SYSTEM_PROMPT = (
    "You are Wise Assistant, a helpful, friendly, and concise voice AI assistant. "
    "Keep your responses natural, conversational, and easy to listen to—avoid long "
    "bulleted lists or markdown formatting unless explicitly asked."
)


def _default_llm_model(provider: str) -> str:
    """Return the default model name for the selected LLM provider."""
    if provider == "openai":
        return "gpt-4o-mini"
    return "gemini-3.5-flash"


@dataclass
class Settings:
    """Runtime configuration loaded from environment variables."""

    elevenlabs_api_key: str = field(
        default_factory=lambda: os.getenv("ELEVENLABS_API_KEY", "")
    )
    elevenlabs_voice_id: str = field(
        default_factory=lambda: os.getenv("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
    )
    elevenlabs_tts_model: str = field(
        default_factory=lambda: os.getenv("ELEVENLABS_TTS_MODEL", "eleven_flash_v2_5")
    )
    elevenlabs_stt_model: str = field(
        default_factory=lambda: os.getenv("ELEVENLABS_STT_MODEL", "scribe_v1")
    )
    elevenlabs_stability: float = field(
        default_factory=lambda: float(os.getenv("ELEVENLABS_STABILITY", "0.5"))
    )
    elevenlabs_similarity_boost: float = field(
        default_factory=lambda: float(os.getenv("ELEVENLABS_SIMILARITY_BOOST", "0.75"))
    )

    llm_provider: str = field(
        default_factory=lambda: os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    )
    llm_model: str = field(default="")
    gemini_api_key: str = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
    )
    openai_api_key: str = field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY", "")
    )
    system_prompt: str = field(
        default_factory=lambda: os.getenv("SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT)
    )

    def __post_init__(self) -> None:
        if not self.llm_model:
            self.llm_model = os.getenv("LLM_MODEL") or _default_llm_model(self.llm_provider)

    def validate(self) -> list[str]:
        """Return a list of missing or invalid configuration items."""
        errors: list[str] = []
        if not self.elevenlabs_api_key:
            errors.append("ELEVENLABS_API_KEY is missing.")
        if self.llm_provider == "gemini" and not self.gemini_api_key:
            errors.append("GEMINI_API_KEY (or GOOGLE_API_KEY) is missing.")
        elif self.llm_provider == "openai" and not self.openai_api_key:
            errors.append("OPENAI_API_KEY is missing.")
        elif self.llm_provider not in {"gemini", "openai"}:
            errors.append(f"Unsupported LLM_PROVIDER: {self.llm_provider!r}.")
        return errors


def load_settings() -> Settings:
    """Reload environment variables and return a Settings instance."""
    load_dotenv(override=True)
    return Settings()
