# Welcome to the SiliScribe Wiki

**SiliScribe** is a fast, 100% local voice-to-text and smart dictation utility built natively for Apple Silicon. Powered by `mlx-whisper` and local `Ollama` LLMs, it transcribes your speech on-device, adapts tone and formatting to the active app you are typing into, and preserves your existing clipboard.

---

## Architecture Overview

1. **Audio Capture & Transcription (`mlx-whisper`):** Runs Whisper models natively on Apple Silicon's unified memory and Neural Engine for low-latency, offline speech-to-text.
2. **Context-Aware Cleanup (`Ollama`):** Detects the active frontmost application and refines raw transcription (fixing punctuation, removing filler words, and matching tone—e.g., concise code comments in VS Code vs. structured prose in Slack/Mail).
3. **Non-Destructive Injection:** Pastes cleaned text seamlessly at your cursor while saving and restoring whatever was previously on your clipboard.

---

## Roadmap

- [x] **Native Apple Silicon transcription** via `mlx-whisper` + local `Ollama` cleanup
- [x] **App-aware tone & formatting** + clipboard preservation
- [ ] **Windows & Linux Support (Coming Soon):** Cross-platform backend using `faster-whisper` (CUDA/CPU) and cross-platform window detection. *Star/Watch the repo for updates, or open a PR if you'd like to help!*
- [ ] **One-click standalone installer:** Pre-packaged `.dmg`, `.exe`, and Linux bundles.

---

## Contributing & Support

* **Found a bug or have a feature request?** Open an [Issue](https://github.com/swaroop168/siliscribe/issues).
* **Want to help build Windows/Linux support?** Check open issues or submit a Pull Request—contributors are welcome!