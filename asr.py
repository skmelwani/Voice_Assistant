# app/asr.py
import json
import vosk
import sounddevice as sd


## STREAMING ASR

SAMPLE_RATE = 16000
MODEL_PATH = "models/vosk-model-small-en-us-0.15"


class ASR:
    def __init__(self, model_path=MODEL_PATH, sample_rate=SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.model = vosk.Model(model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)

    def listen_once(self):
        
        # Listen until Vosk detects silence, then return recognized text.
        
        print("Listening..")

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=4000,
            dtype="int16",
            channels=1
        ) as stream:

            while True:
                data, overflow = stream.read(4000)

                if overflow:
                    print("Audio overflow")

                # Convert to bytes
                data_bytes = bytes(data)

                # Vosk decides when the utterance is complete
                if self.recognizer.AcceptWaveform(data_bytes):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").strip()

                    if text:
                        print(f"ASR: {text}")
                        return text
