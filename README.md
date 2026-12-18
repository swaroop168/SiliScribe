# SiliScribe 🎙️

A 100% private, on-device voice dictation utility and open-source alternative to Wispr Flow and Willow Voice for macOS Apple Silicon. Powered by Apple `mlx-whisper` and local `Ollama`, SiliScribe gives you push-to-talk speech-to-text, intelligent filler removal, app-aware formatting, and clipboard preservation—with zero cloud dependencies and zero API costs.

[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-black?logo=apple)](https://apple.com/os/macos/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)](https://python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## ✨ Features

* **100% On-Device & Private:** Runs `whisper-large-v3-turbo` natively on Apple Silicon GPU/Neural Engine alongside a local Ollama LLM (`qwen2.5:3b`) for cleanup. Your audio and text never leave your Mac.
* **Global Push-to-Talk:** Hold **Right Option (`⌥`)** in any app to dictate, and release to automatically paste cleaned text at your cursor.
* **Smart Self-Correction & Cleanup:** Strips filler words (`"um"`, `"uh"`, `"like"`), resolves mid-sentence changes of mind (*"meet at 3... actually make that 4:30"*), and formats spoken lists cleanly.
* **App-Aware Context:** Automatically detects your frontmost macOS app—keeping tone conversational in chat apps (WhatsApp, Slack, Discord), preserving technical precision in editors (VS Code, Cursor, Terminal), and polishing prose in email/docs (Mail, Notion, Notes).
* **Clipboard Preservation:** Saves and restores your existing clipboard contents automatically so dictating never overwrites what you previously copied.
* **Native Menu Bar Utility:** Lightweight status indicators (`🎙️` Ready, `🔴` Listening, `⏳` Transcribing) with a one-click toggle to turn AI cleanup **ON** or **OFF**.

---

## 📋 Prerequisites

* **Hardware:** macOS on Apple Silicon (M1 / M2 / M3 / M4 / M5)
* **Python:** [Python 3.10+](https://python.org/)
* **LLM Runtime:** [Ollama](https://ollama.com/) installed and running locally

---

## 🚀 Installation & Setup

### 1. Pull a Local Cleanup Model in Ollama

Start Ollama and pull the default cleanup model (`qwen2.5:3b`, or `llama3.2:1b` for an ultra-lightweight footprint):

````bash
brew install ollama
brew services start ollama
ollama pull qwen2.5:3b
````

2. Clone the Repository & Install Dependencies

````bash
git clone [https://github.com/swaroop168/SiliScribe.git](https://github.com/swaroop168/SiliScribe.git)
cd SiliScribe

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
````

3. Run SiliScribe

````bash
python app.py
````

Note: On the very first launch, mlx-whisper downloads whisper-large-v3-turbo (~1.5 GB) while showing ⏳ in the menu bar. Once warmed up and pinned in unified memory, the icon switches to 🎙️.

🔐 Required macOS Permissions

Because SiliScribe listens for a global hotkey, captures microphone audio, and pastes text into active apps, grant the following permissions in System Settings → Privacy & Security to your Terminal (or Python binary):

1. Microphone — to record voice input while holding the hotkey.
2. Input Monitoring — to detect the global Right Command (⌘) key press and release.
3. Accessibility — to paste transcribed text into the active window via System Events (listed under Device Control / Accessibility depending on macOS version).

## ⚙️ Configuration

You can customize behavior directly at the top of app.py:

| Setting	| Default	| Description |
| :--- | :---| :--- |
| `TRIGGER_KEY`: | `keyboard.Key.option_r` |	Push-to-talk hotkey (Right Option by default) |
| `WHISPER_MODEL`: | `mlx-community/whisper-large-v3-turbo` |	Apple MLX speech-to-text model |
| `OLLAMA_MODEL`: | `qwen2.5:3b`	| Local Ollama model used for post-processing |
| `USE_AI_CLEANUP`: | `True` |	Toggle LLM cleanup by default (also switchable from menu bar) |
| `CUSTOM_VOCAB`: | `Custom string`	| Comma-separated proper nouns, local terms, and tech keywords |

## 🗺️ Roadmap

- [x] **Native Apple Silicon Transcription:** Fast local speech-to-text via `mlx-whisper` paired with local LLM cleanup using Ollama.
- [x] **App-Aware Formatting:** Automatic tone adjustment based on the active application, with smart clipboard preservation.
- [ ] **Custom Vocabulary & Screen Context:** User-defined terminology dictionary and optional on-screen OCR to ensure accurate spelling of names and technical terms.
- [ ] **Windows & Linux Support *(Coming Soon)*:** Cross-platform backend powered by `faster-whisper` (CUDA/CPU) and native active-window detection. *(Star/Watch the repo for updates, or open a PR to contribute!)*
- [ ] **One-Click Standalone Installers:** Pre-packaged `.dmg`, `.exe`, and Linux release bundles for zero-setup installation.


(See the SiliScribe Wiki for architecture notes and full roadmap details.)

📄 License

This project is licensed under the MIT License — see the LICENSE file for details.

---
