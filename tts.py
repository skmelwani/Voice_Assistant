# tts.py
import subprocess

class TTS:
    def __init__(self, voice="Matilda"):
        # Use a known working default first
        self.voice = voice

    def speak(self, text: str):
        if not text:
            return
        voice = (self.voice or "").strip()

        try:
            subprocess.run(["say", "-v", voice, text], check=True)
        except Exception as e:
            print(f"[TTS] Error with voice {repr(voice)}: {e}")
            print("[TTS] Falling back to default system voice.")
            subprocess.run(["say", text])
