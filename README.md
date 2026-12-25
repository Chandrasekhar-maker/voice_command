# 🎙️ Wise Assistant

A low-latency, voice-enabled conversational AI assistant (**Listen → Think → Talk Back**) built with Python, **ElevenLabs** (Scribe STT + Flash TTS), **Google Gemini / OpenAI** streaming LLMs, **Streamlit**, and **`uv`**.

---

## ✨ Features

- **Unified Voice & Text Input:** Single bottom chat bar (`st.chat_input`) supporting both typed messages and browser microphone recording.
- **Real-Time Streaming Pipeline:**
  - LLM responses stream word-by-word directly into the chat UI (`think_stream()`).
  - Sentence-level **parallel TTS synthesis** starts generating voice audio in a background thread while the LLM is still streaming the rest of the reply.
  - Gemini Flash models run with `thinking_budget=0` and ElevenLabs runs with `eleven_flash_v2_5` + `optimize_streaming_latency=3` for fast turn-around.
- **Clean Audio Experience:** Auto-plays assistant voice responses without bulky timeline player bars, while retaining conversation history and audio in session memory.
- **Live Telemetry:** Displays per-turn latency metrics (`STT`, `LLM`, `TTS`, and `Total Turn` in milliseconds).
- **Configurable Sidebar:** Switch between **Gemini** and **OpenAI**, pick any ElevenLabs voice, tune `Stability` and `Similarity Boost`, or customize the assistant persona at runtime.
- **Isolated `uv` Environment & Docker-Ready:** Cleanly packaged with `pyproject.toml`, `uv.lock`, `pytest` unit tests, and a production `Dockerfile`.

---

## 🏗️ Architecture

```text
User (Voice or Text)
        │
        ▼
  [stt.py] ElevenLabs Scribe (Audio ──► Text)
        │
        ▼
  [brain.py] Streaming LLM (Gemini / OpenAI + In-Session History)
        │
        ├──► Live word stream to Streamlit UI (st.write_stream)
        │
        └──► Sentence chunks ──► [tts.py] ElevenLabs Flash TTS (Parallel)
                                        │
                                        ▼
                            [app.py] Auto-play Voice Response
```

### Project Structure

```text
wise_assistant/
├── .env.example                  # Environment variables template
├── .python-version               # Pinned Python version (3.11)
├── pyproject.toml                # Project dependencies & build config (uv)
├── uv.lock                       # Reproducible lockfile
├── Dockerfile                    # Production container setup
├── app.py                        # Streamlit dashboard UI
├── src/
│   └── wise_assistant/
│       ├── __init__.py
│       ├── config.py             # Settings dataclass & .env loader
│       ├── stt.py                # SpeechToText (ElevenLabs Scribe)
│       ├── brain.py              # ConversationBrain (Gemini / OpenAI streaming)
│       ├── tts.py                # TextToSpeech (ElevenLabs Flash TTS)
│       └── assistant.py          # WiseAssistant & TurnStream orchestrator
└── tests/
    └── test_pipeline.py          # Unit tests with mocked API clients
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- **[`uv`](https://docs.astral.sh/uv/)** installed (`pip install uv` or `irm https://astral.sh/uv/install.ps1 | iex` on Windows)
- An **ElevenLabs API Key**
- A **Google Gemini API Key** (or **OpenAI API Key**)

### 1. Clone the Repository

```bash
git clone https://github.com/Chandrasekhar-maker/voice_command.git
cd voice_command
```

*(If running from your local workspace folder: `cd "E:\problem solving\projects\wise_assistant"`)*

### 2. Install Dependencies with `uv`

`uv sync` automatically creates an isolated `.venv` inside the project folder and installs exact locked dependencies:

```bash
uv sync
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and add your API keys:

```powershell
# Windows PowerShell
copy .env.example .env
```

```bash
# macOS / Linux
cp .env.example .env
```

Edit `.env`:

```env
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=JBFqnCBsd6RMkjVDRZzb
ELEVENLABS_TTS_MODEL=eleven_flash_v2_5
ELEVENLABS_STT_MODEL=scribe_v1

LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash
GEMINI_API_KEY=your_gemini_api_key_here
```

> **Note:** You can also enter or override API keys, models, and voice settings directly in the Streamlit sidebar at runtime.

---

## 🖥️ Running the Application

Launch the Streamlit dashboard inside the isolated `uv` environment:

```bash
uv run streamlit run app.py
```

Then open **http://localhost:8501** in your browser, allow microphone access when prompted, and click the mic icon (or type) in the bottom input bar.

---

## 🧪 Running Tests

Run the automated unit test suite (uses mocked ElevenLabs, Gemini, and OpenAI clients—no API credits consumed):

```bash
uv run pytest -v
```

---

## 🐳 Docker Deployment

Build and run the containerized app:

```bash
docker build -t wise-assistant .
docker run -p 8501:8501 --env-file .env wise-assistant
```

The container exposes port `8501` and includes a built-in Streamlit healthcheck at `/_stcore/health`.
