# 🎙️ Python Voice Assistant

A basic voice-controlled assistant built with Python that listens to your voice commands and performs actions like opening websites, applications, and system tools.

---

## 🎯 Aim & What This Project Achieves

The goal of this project is to build a **basic voice assistant from scratch using Python** that can:
- Listen to user's voice commands through microphone
- Convert speech to text using Google's Speech Recognition API
- Execute commands like opening websites and applications
- Respond back to the user with voice output
- Wait for user to finish using a website before taking next command

This is the **first basic approach** — a foundation for building a more advanced voice assistant in future commits.

---

## 🛠️ Libraries Used

| Library | Purpose |
|---|---|
| `speech_recognition` | Captures and converts voice to text |
| `pyttsx3` | Converts text to speech (voice output) |
| `webbrowser` | Opens websites in default browser |
| `subprocess` | Opens system applications |
| `pyautogui` | Controls keyboard to close browser tabs |

---

## ⚙️ Project Workflow

```
Program Starts
      ↓
Greets the user
      ↓
Mic opens → Listens for voice command
      ↓
Converts voice to text (Google Speech API)
      ↓
Checks command against known commands
      ↓
Executes the command (open website / open app)
      ↓
If website opened → waits for "close" command → closes tab
      ↓
Goes back to listening for next command
      ↓
Exits when user says "stop" / "exit" / "bye"
```

---

## 🗣️ Supported Commands

### Websites
- `open youtube` — Opens YouTube
- `open google` — Opens Google
- `open gmail` — Opens Gmail
- `open chatgpt` — Opens ChatGPT

### System Applications
- `open notepad` — Opens Notepad
- `open calculator` — Opens Calculator
- `open powershell` — Opens PowerShell
- `open command prompt` — Opens CMD
- `open paint` — Opens MS Paint

### General
- `who are you` — Assistant introduces itself
- `stop` / `exit` / `bye` — Exits the assistant

---

## 🔧 Setup & Installation

### Prerequisites
- Python 3.11 or above
- Internet connection (for Google Speech Recognition)

### Install Required Libraries
```bash
pip install speechrecognition pyttsx3 pyaudio pyautogui
```

### Run the Project
```bash
python first.py
```

---

## 📁 Project Structure

```
voice_command/
└── first.py       # Main voice assistant script
```

---

## ⚠️ Known Bugs & Limitations (To Be Fixed in Future Commits)

- Web closer loop keeps asking even when user is silent
- No wake word support — mic activates immediately on program start
- Response lag due to Google Speech API network delay
- Browser tab closing may affect other open tabs

---

## 🚀 Future Improvements Planned

- Wake word detection (e.g. "Hey Chandu") before listening for commands
- Improve web closer with silent monitoring
- Add more commands and applications
- Reduce CPU usage with event-driven approach

---

## 👨‍💻 Author

**Chandrasekhar**  
First commit — Basic approach of Python Voice Assistant
