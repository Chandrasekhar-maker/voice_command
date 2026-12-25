"""Conversational AI Brain supporting Google Gemini and OpenAI with streaming."""

from collections.abc import Iterator
from typing import Any, Literal, Optional

from google import genai
from google.genai import types
from openai import OpenAI

Provider = Literal["gemini", "openai"]


class ConversationBrain:
    """Manages multi-turn conversation history and streams assistant replies."""

    def __init__(
        self,
        *,
        provider: Provider = "gemini",
        api_key: str,
        model: str,
        system_prompt: str,
        client: Optional[Any] = None,
    ) -> None:
        if provider not in {"gemini", "openai"}:
            raise ValueError(f"Unsupported LLM provider: {provider!r}")
        if not client and not api_key:
            raise ValueError(f"API key is required for provider {provider!r}.")

        self.provider: Provider = provider
        self.model = model
        self.system_prompt = system_prompt
        self.history: list[dict[str, str]] = []

        if client is not None:
            self._client = client
        elif provider == "gemini":
            self._client = genai.Client(api_key=api_key)
        else:
            self._client = OpenAI(api_key=api_key)

    def reset(self) -> None:
        """Clear conversation history."""
        self.history.clear()

    def think(self, user_message: str) -> str:
        """Generate a complete reply for the user's message."""
        return "".join(self.think_stream(user_message)).strip()

    def think_stream(self, user_message: str) -> Iterator[str]:
        """Stream reply chunks for the user's message and update history."""
        cleaned = user_message.strip()
        if not cleaned:
            raise ValueError("User message cannot be empty.")

        self.history.append({"role": "user", "content": cleaned})
        chunks: list[str] = []

        try:
            stream = (
                self._stream_gemini()
                if self.provider == "gemini"
                else self._stream_openai()
            )
            for piece in stream:
                if piece:
                    chunks.append(piece)
                    yield piece
        except Exception:
            self.history.pop()
            raise

        full_reply = "".join(chunks).strip()
        self.history.append({"role": "assistant", "content": full_reply})

    def _stream_gemini(self) -> Iterator[str]:
        contents = [
            types.Content(
                role="model" if msg["role"] == "assistant" else "user",
                parts=[types.Part.from_text(text=msg["content"])],
            )
            for msg in self.history
        ]
        config_kwargs: dict[str, Any] = {
            "system_instruction": self.system_prompt,
            "max_output_tokens": 150,
        }
        if "flash" in self.model.lower():
            config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

        response_stream = self._client.models.generate_content_stream(
            model=self.model,
            contents=contents,
            config=types.GenerateContentConfig(**config_kwargs),
        )
        for chunk in response_stream:
            text = getattr(chunk, "text", None)
            if text:
                yield text

    def _stream_openai(self) -> Iterator[str]:
        messages = [{"role": "system", "content": self.system_prompt}, *self.history]
        response_stream = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
        )
        for chunk in response_stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            text = getattr(delta, "content", None)
            if text:
                yield text
