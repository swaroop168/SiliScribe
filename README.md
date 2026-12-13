Here is a polished, properly formatted README.md in clean Markdown for your repository. It fixes the code blocks, structures the configuration into a proper Markdown table, and adds a clean header and badges.

# SiliScribe 🎙️

A 100% private, on-device voice dictation utility for macOS Apple Silicon. Powered by Apple MLX-Whisper and Ollama, SiliScribe gives you push-to-talk speech-to-text, intelligent filler removal, and app-aware formatting—with zero cloud dependencies and zero API costs.

![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-black?logo=apple)
![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

* **100% On-Device & Private:** Runs `whisper-large-v3-mlx` natively on Apple Silicon GPU/Neural Engine alongside a local Ollama LLM for cleanup. Your audio and text never leave your Mac.
* **Global Push-to-Talk:** Hold **Right Option (`⌥`)** in any app to dictate, and release to automatically type cleaned text into your active cursor position.
* **Smart Self-Correction & Cleanup:** Strips filler words (`"um"`, `"uh"`, `"like"`), resolves mid-sentence changes of mind (*"meet at 3... actually make that 4:30"*), and formats spoken lists cleanly.
* **App-Aware Context:** Automatically detects your frontmost macOS app—keeping tone casual in chat apps (WhatsApp, Slack, Discord), preserving technical syntax in editors (VS Code, Cursor, Terminal), and polishing prose in email/docs (Mail, Notion, Notes).
* **Clipboard Preservation:** Saves and restores your existing clipboard contents automatically so dictating never overwrites what you previously copied.
* **Custom Vocabulary:** Built-in `CUSTOM_VOCAB` dictionary to ensure accurate spelling for personal names, local places, and technical jargon.
* **Native Menu Bar Utility:** Lightweight status indicators (`🎙️` Ready, `🔴` Listening, `⏳` Transcribing) with a one-click toggle to turn AI cleanup **ON** or **OFF**.

---

## 📋 Prerequisites

* **Hardware:** macOS on Apple Silicon (M1 / M2 / M3 / M4 / M5)
* **Python:** Python 3.10+
* **LLM Runtime:** [Ollama](https://ollama.com/) installed and running locally

---

## 🚀 Installation & Setup

### 1. Pull a Local Cleanup Model in Ollama

Start Ollama and pull your preferred local LLM (default is `qwen2.5:7b`, or use `gemma4:e4b` for an ultra-lightweight footprint):

```bash
brew install ollama
brew services start ollama
ollama pull qwen2.5:7b


2. Clone the Repository & Install Dependencies

git clone [https://github.com/swaroop168/SiliScribe.git](https://github.com/swaroop168/SiliScribe.git)
cd SiliScribe

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


3. Run SiliScribe

python app.py


Note: On the very first launch, mlx-whisper will download the Whisper model (~3 GB) while showing ⏳ in the menu bar. Once ready, the icon switches to 🎙️.

🔐 Required macOS Permissions

Because SiliScribe listens for a global hotkey, captures audio, and pastes text into active apps, grant the following permissions in System Settings > Privacy & Security to your Terminal (or Python binary):

1. Microphone — to record voice input while holding the hotkey.
2. Input Monitoring — to detect the global Right Option (⌥) key press and release.
3. Accessibility — to paste the transcribed text into the active window via System Events.

⚙️ Configuration

You can customize behavior directly at the top of app.py:

Setting	Default	Description
TRIGGER_KEY	keyboard.Key.alt_r	Push-to-talk hotkey (Right Option by default)
WHISPER_MODEL	mlx-community/whisper-large-v3-mlx	Apple MLX speech-to-text model
OLLAMA_MODEL	qwen2.5:7b	Local Ollama model used for post-processing
USE_AI_CLEANUP	True	Toggle LLM cleanup by default (also switchable from menu bar)
CUSTOM_VOCAB	Custom string	Comma-separated proper nouns, local terms, and tech keywords

📄 License

This project is licensed under the MIT License.


<ElicitationsGroup message="How would you like to build on this README?">
  <Elicitation label="Add a troubleshooting section for common macOS permission issues" query="Add a troubleshooting section to the SiliScribe README covering common macOS permission issues, Ollama connection errors, and audio device selection."/>
  <Elicitation label="Write a launchd plist guide to run SiliScribe automatically at login" query="Write a guide showing how to run SiliScribe automatically at login on macOS using a LaunchAgent plist file."/>
  <Elicitation label="Draft a short social media launch post for X and LinkedIn" query="Draft a concise, engaging launch post for SiliScribe tailored for X (Twitter) and LinkedIn."/>
</ElicitationsGroup>
