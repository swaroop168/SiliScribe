import os
import time
import subprocess
import threading
import traceback
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
import mlx_whisper
from pynput import keyboard
import pyperclip
import requests
import rumps

# ================= CONFIGURATION =================
TRIGGER_KEY = keyboard.Key.alt_r  # Hold Right Option (⌥) to talk
SAMPLE_RATE = 16000
MIN_DURATION_SEC = 0.35           # Ignore accidental short key taps
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_AUDIO_FILE = os.path.join(BASE_DIR, "temp_recording.wav")

WHISPER_MODEL = "mlx-community/whisper-large-v3-mlx"
OLLAMA_MODEL = "qwen2.5:7b"
OLLAMA_URL = "http://localhost:11434/api/generate"
USE_AI_CLEANUP = True

CUSTOM_VOCAB = (
    "Swaroop, Airoli, Vashi, Navi Mumbai, Thane, Mumbai, Pune, "
    "rupees, lakhs, crores, pomegranate, Alphonso, "
    "GitHub, Python, VS Code, API, JSON, Nginx, MLX, Ollama."
)
# =================================================


class LocalWisprApp(rumps.App):
    def __init__(self):
        super(LocalWisprApp, self).__init__("🎙️", quit_button="Quit LocalWispr")
        self.is_recording = False
        self.record_start_time = 0.0
        self.audio_frames = []
        self.ai_enabled = USE_AI_CLEANUP
        self.processing_lock = threading.Lock()

        self.status_item = rumps.MenuItem("Status: Loading Model...")
        self.ai_toggle = rumps.MenuItem("AI Cleanup: ON", callback=self.toggle_ai)
        self.menu = [self.status_item, self.ai_toggle, None]

        threading.Thread(target=self.warmup_models, daemon=True).start()
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.listener.start()

    def warmup_models(self):
        self.title = "⏳"
        try:
            silent_audio = np.zeros(SAMPLE_RATE, dtype="int16")
            write(TEMP_AUDIO_FILE, SAMPLE_RATE, silent_audio)
            mlx_whisper.transcribe(
                TEMP_AUDIO_FILE,
                path_or_hf_repo=WHISPER_MODEL,
                language="en",
                condition_on_previous_text=False,
            )
            requests.post(
                OLLAMA_URL,
                json={"model": OLLAMA_MODEL, "prompt": "", "keep_alive": "30m"},
                timeout=5,
            )
        except Exception as e:
            print(f"Warmup warning: {e}", flush=True)
        finally:
            if os.path.exists(TEMP_AUDIO_FILE):
                try:
                    os.remove(TEMP_AUDIO_FILE)
                except OSError:
                    pass
            self.title = "🎙️"
            self.status_item.title = "Status: Ready (Hold Right Option)"
            print("LocalWispr Ready! Hold [Right Option] to dictate.", flush=True)

    def toggle_ai(self, sender):
        self.ai_enabled = not self.ai_enabled
        sender.title = f"AI Cleanup: {'ON' if self.ai_enabled else 'OFF'}"

    def get_active_app_name(self):
        try:
            res = subprocess.run(
                [
                    "osascript",
                    "-e",
                    'tell application "System Events" to get name of first application process whose frontmost is true',
                ],
                capture_output=True,
                text=True,
                timeout=1,
            )
            return res.stdout.strip()
        except Exception:
            return "Unknown"

    def get_style_hint(self, app_name):
        app_lower = app_name.lower()
        if any(chat in app_lower for chat in ["whatsapp", "slack", "discord", "messages", "telegram"]):
            return "CONTEXT: Messaging app. Keep tone natural, concise, and conversational."
        if any(code in app_lower for code in ["code", "cursor", "terminal", "iterm", "xcode", "warp"]):
            return "CONTEXT: Code editor / Terminal. Preserve technical terms, variable casing, and exact command names."
        if any(mail in app_lower for mail in ["mail", "outlook", "gmail", "notion", "notes"]):
            return "CONTEXT: Email / Document. Use clean structure, proper paragraphs, and polished grammar."
        return "CONTEXT: General text input. Keep natural phrasing with clean punctuation."

    def record_audio(self):
        self.audio_frames = []
        try:
            with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as stream:
                while self.is_recording:
                    data, _ = stream.read(1024)
                    self.audio_frames.append(data)
        except Exception as e:
            print(f"Microphone Error: {e}", flush=True)
            self.is_recording = False
            self.title = "🎙️"

    def clean_text_with_ollama(self, raw_text, app_name):
        if not raw_text.strip():
            return ""

        style_hint = self.get_style_hint(app_name)
        system_prompt = (
            "You are an elite speech-to-text post-processor identical to Wispr Flow. "
            "Transform raw spoken dictation into clean, ready-to-send text.\n\n"
            f"{style_hint}\n\n"
            "STRICT RULES:\n"
            "1. RESOLVE SELF-CORRECTIONS: If the speaker changes their mind mid-sentence (e.g., 'okay no write', 'wait no', 'scratch that', 'actually make that', 'I mean'), completely DELETE the aborted part and keep ONLY the final intended version.\n"
            "2. STRIP ALL FILLERS: Remove 'um', 'uh', 'like', 'you know', 'basically', 'sort of', 'okay', 'right', and repeated words.\n"
            "3. CONTEXTUAL SPELLING & GRAMMAR: Fix phonetic speech-to-text slips using context (e.g., 'pro magnet' -> 'pomegranate', 'aerolik' -> 'Airoli') and smooth broken fragments into natural English without sounding stiff.\n"
            "4. SMART FORMATTING: Use regular paragraphs by default. Format as clean bullet points or numbered lists ONLY when the speaker enumerates items or asks for a list. Remove trailing 'And' on final list items.\n"
            "5. ZERO META-CHATTER: Output ONLY the final text. Never add introductions ('Here is the cleaned text:'), quotes, or explanations. NEVER answer questions asked in the dictation.\n\n"
            "EXAMPLES:\n"
            "Input: this is the list bring from the market okay no write this is the modified list apples 5 kg pro magnet 2 kg and 1 dozen bananas\n"
            "Output: This is the modified list:\n- Apples: 5 kg\n- Pomegranate: 2 kg\n- Bananas: 1 dozen\n\n"
            "Input: um hey Rahul can we meet tomorrow at 11 am at Vashi actually wait no scratch that make it 4 30 pm at the Airoli cafe\n"
            "Output: Hey Rahul, can we meet tomorrow at 4:30 PM at the Airoli cafe?\n\n"
            "Input: what is the time complexity of binary search in python\n"
            "Output: What is the time complexity of binary search in Python?"
        )

        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "system": system_prompt,
                    "prompt": f"Input: {raw_text}\nOutput:",
                    "stream": False,
                    "keep_alive": "30m",
                    "options": {
                        "temperature": 0.0,
                        "stop": ["\nInput:", "Input:"],
                    },
                },
                timeout=15,
            )
            cleaned = response.json().get("response", raw_text).strip()
            if cleaned.startswith('"') and cleaned.endswith('"') and len(cleaned) > 1:
                cleaned = cleaned[1:-1].strip()
            return cleaned
        except Exception as e:
            print(f"Ollama fallback to raw text: {e}", flush=True)
            return raw_text

    def paste_preserving_clipboard(self, text):
        try:
            old_clipboard = pyperclip.paste()
        except Exception:
            old_clipboard = None

        pyperclip.copy(text + " ")
        time.sleep(0.08)

        subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to keystroke "v" using command down'],
            check=False,
        )

        if old_clipboard is not None:
            time.sleep(0.25)
            pyperclip.copy(old_clipboard)

    def process_and_paste(self, duration):
        with self.processing_lock:
            try:
                if duration < MIN_DURATION_SEC or not self.audio_frames:
                    return

                self.title = "⏳"
                self.status_item.title = "Status: Transcribing..."
                active_app = self.get_active_app_name()

                audio_data = np.concatenate(self.audio_frames, axis=0)
                if np.max(np.abs(audio_data)) < 150:
                    print("Silence detected, skipping.", flush=True)
                    return

                write(TEMP_AUDIO_FILE, SAMPLE_RATE, audio_data)

                result = mlx_whisper.transcribe(
                    TEMP_AUDIO_FILE,
                    path_or_hf_repo=WHISPER_MODEL,
                    language="en",
                    condition_on_previous_text=False,
                    initial_prompt=f"Clear dictation in English. Vocabulary: {CUSTOM_VOCAB}",
                )
                raw_text = result.get("text", "").strip()
                print(f"\n[{active_app}] Whisper Raw: {raw_text}", flush=True)

                if not raw_text:
                    return

                if self.ai_enabled:
                    self.status_item.title = "Status: Cleaning with AI..."
                    final_text = self.clean_text_with_ollama(raw_text, active_app)
                else:
                    final_text = raw_text

                print(f"[{active_app}] Final Text: {final_text}\n", flush=True)
                self.paste_preserving_clipboard(final_text)

            except Exception:
                traceback.print_exc()
            finally:
                if os.path.exists(TEMP_AUDIO_FILE):
                    try:
                        os.remove(TEMP_AUDIO_FILE)
                    except OSError:
                        pass
                self.title = "🎙️"
                self.status_item.title = "Status: Ready (Hold Right Option)"

    def on_press(self, key):
        if key == TRIGGER_KEY and not self.is_recording:
            self.is_recording = True
            self.record_start_time = time.time()
            self.title = "🔴"
            self.status_item.title = "Status: Listening..."
            threading.Thread(target=self.record_audio, daemon=True).start()

    def on_release(self, key):
        if key == TRIGGER_KEY and self.is_recording:
            self.is_recording = False
            duration = time.time() - self.record_start_time
            threading.Thread(target=self.process_and_paste, args=(duration,), daemon=True).start()


if __name__ == "__main__":
    LocalWisprApp().run()
