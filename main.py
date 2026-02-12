# main.py
from asr import ASR
from tts import TTS
from nlu import parse
from dialog_manager import DialogManager

def main():
    asr = ASR()
    tts = TTS()
    dialog = DialogManager()

    tts.speak("Hello. How can I help you?")

    while True:
        text = asr.listen_once()
        if not text:
            continue

        if text.lower() in ["exit", "bye", "stop"]:
            tts.speak("Goodbye.")
            break

        nlu_result = parse(text)
        response = dialog.handle(nlu_result)
        print("Assistant:", response)
        tts.speak(response)

if __name__ == "__main__":
    main()
