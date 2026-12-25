"""Streamlit Dashboard UI for Wise Assistant (Voice-Enabled AI)."""

import base64
from typing import Optional

import streamlit as st
import streamlit.components.v1 as components

from wise_assistant.assistant import AssistantTurn, WiseAssistant
from wise_assistant.config import DEFAULT_SYSTEM_PROMPT, Settings, load_settings

PRESET_VOICES = [
    {"voice_id": "JBFqnCBsd6RMkjVDRZzb", "name": "George (Default)"},
    {"voice_id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel"},
    {"voice_id": "EXAVITQu4vr4xnSDxMaL", "name": "Sarah"},
    {"voice_id": "TX3LPaxmHKxFdv7VOQHJ", "name": "Liam"},
]

LLM_MODELS = {
    "gemini": ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-2.0-flash"],
    "openai": ["gpt-4o-mini", "gpt-4o"],
}


def _init_session_state(defaults: Settings) -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "assistant" not in st.session_state:
        st.session_state.assistant = None
    if "assistant_signature" not in st.session_state:
        st.session_state.assistant_signature = None
    if "cached_voices" not in st.session_state:
        st.session_state.cached_voices = None
    if "system_prompt" not in st.session_state:
        st.session_state.system_prompt = defaults.system_prompt


def _get_or_build_assistant(settings: Settings) -> Optional[WiseAssistant]:
    if settings.validate():
        return None

    sig = (
        settings.elevenlabs_api_key,
        settings.llm_provider,
        settings.llm_model,
        settings.gemini_api_key,
        settings.openai_api_key,
        settings.elevenlabs_voice_id,
        settings.elevenlabs_tts_model,
        settings.elevenlabs_stt_model,
        settings.system_prompt,
    )
    if st.session_state.assistant is None or st.session_state.assistant_signature != sig:
        assistant = WiseAssistant.from_settings(settings)
        for msg in st.session_state.messages:
            assistant.brain.history.append(
                {"role": msg["role"], "content": msg["content"]}
            )
        st.session_state.assistant = assistant
        st.session_state.assistant_signature = sig
    return st.session_state.assistant


def _get_voices(assistant: Optional[WiseAssistant]) -> list[dict[str, str]]:
    if assistant is None:
        return PRESET_VOICES
    if st.session_state.cached_voices is None:
        try:
            voices = assistant.tts.list_voices()
            st.session_state.cached_voices = voices or PRESET_VOICES
        except Exception:
            st.session_state.cached_voices = PRESET_VOICES
    return st.session_state.cached_voices


def _play_audio_hidden(audio_bytes: bytes) -> None:
    """Play MP3 audio automatically without rendering a visible timeline player."""
    b64 = base64.b64encode(audio_bytes).decode("ascii")
    components.html(
        f"""
        <audio autoplay style="display:none;">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
        </audio>
        """,
        height=0,
    )


def _record_turn(turn: AssistantTurn) -> None:
    st.session_state.messages.append({"role": "user", "content": turn.user_text})
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": turn.assistant_text,
            "audio_bytes": turn.audio_bytes,
        }
    )


def main() -> None:
    st.set_page_config(
        page_title="Wise Assistant",
        page_icon="🎙️",
        layout="wide",
    )

    if "env_settings" not in st.session_state:
        st.session_state.env_settings = load_settings()
    env_settings = st.session_state.env_settings
    _init_session_state(env_settings)

    with st.sidebar:
        st.header("⚙️ Configuration")

        elevenlabs_key = st.text_input(
            "ElevenLabs API Key",
            value=env_settings.elevenlabs_api_key,
            type="password",
            help="Loaded from .env by default.",
        )
        provider = st.selectbox(
            "LLM Provider",
            options=["gemini", "openai"],
            index=0 if env_settings.llm_provider == "gemini" else 1,
        )
        model_options = LLM_MODELS[provider]
        default_model_idx = (
            model_options.index(env_settings.llm_model)
            if env_settings.llm_model in model_options
            else 0
        )
        llm_model = st.selectbox("LLM Model", options=model_options, index=default_model_idx)

        if provider == "gemini":
            llm_key = st.text_input(
                "Gemini API Key",
                value=env_settings.gemini_api_key,
                type="password",
            )
            gemini_key, openai_key = llm_key, env_settings.openai_api_key
        else:
            llm_key = st.text_input(
                "OpenAI API Key",
                value=env_settings.openai_api_key,
                type="password",
            )
            gemini_key, openai_key = env_settings.gemini_api_key, llm_key

        st.divider()
        st.subheader("🗣️ Voice Settings")

        runtime_settings = Settings(
            elevenlabs_api_key=elevenlabs_key.strip(),
            elevenlabs_voice_id=env_settings.elevenlabs_voice_id,
            elevenlabs_tts_model=env_settings.elevenlabs_tts_model,
            elevenlabs_stt_model=env_settings.elevenlabs_stt_model,
            elevenlabs_stability=env_settings.elevenlabs_stability,
            elevenlabs_similarity_boost=env_settings.elevenlabs_similarity_boost,
            llm_provider=provider,
            llm_model=llm_model,
            gemini_api_key=gemini_key.strip(),
            openai_api_key=openai_key.strip(),
            system_prompt=st.session_state.system_prompt,
        )

        assistant = _get_or_build_assistant(runtime_settings)
        voices = _get_voices(assistant)
        voice_names = [v["name"] for v in voices]
        voice_map = {v["name"]: v["voice_id"] for v in voices}
        selected_voice_name = st.selectbox("Voice", options=voice_names)
        selected_voice_id = voice_map[selected_voice_name]

        stability = st.slider(
            "Stability",
            min_value=0.0,
            max_value=1.0,
            value=float(env_settings.elevenlabs_stability),
            step=0.05,
        )
        similarity_boost = st.slider(
            "Similarity Boost",
            min_value=0.0,
            max_value=1.0,
            value=float(env_settings.elevenlabs_similarity_boost),
            step=0.05,
        )
        autoplay = st.toggle("Auto-play assistant voice", value=True)

        st.divider()
        st.session_state.system_prompt = st.text_area(
            "Assistant Persona",
            value=st.session_state.system_prompt or DEFAULT_SYSTEM_PROMPT,
            height=100,
        )

        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.assistant is not None:
                st.session_state.assistant.reset()
            st.rerun()

    st.title("🎙️ Wise Assistant")
    st.caption("Listen → Think → Talk Back · Powered by ElevenLabs & UV")

    config_errors = runtime_settings.validate()
    if config_errors:
        st.warning("Configure your API keys in `.env` or the sidebar: " + " ".join(config_errors))

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input(
        "Type a message or click the mic to talk...",
        accept_audio=True,
        audio_sample_rate=16000,
    )

    if user_input is not None and assistant is not None:
        audio_file = getattr(user_input, "audio", None) or user_input.get("audio")
        text_input = (getattr(user_input, "text", None) or user_input.get("text") or "").strip()

        try:
            if audio_file is not None:
                with st.spinner("Listening, thinking, and preparing voice..."):
                    turn = assistant.respond_to_audio(
                        audio_file.getvalue(),
                        filename=getattr(audio_file, "name", None) or "recording.wav",
                        voice_id=selected_voice_id,
                        stability=stability,
                        similarity_boost=similarity_boost,
                    )
            elif text_input:
                with st.spinner("Thinking and preparing voice..."):
                    turn = assistant.respond_to_text(
                        text_input,
                        voice_id=selected_voice_id,
                        stability=stability,
                        similarity_boost=similarity_boost,
                    )
            else:
                return

            with st.chat_message("user"):
                st.markdown(turn.user_text)

            with st.chat_message("assistant"):
                st.markdown(turn.assistant_text)

            _record_turn(turn)
            if autoplay and turn.audio_bytes:
                _play_audio_hidden(turn.audio_bytes)
        except Exception as exc:
            st.error(f"Turn failed: {exc}")


if __name__ == "__main__":
    main()
