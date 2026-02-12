# asr_file.py
import json
import vosk
import wave
import os
from audio_utils import convert_to_wav

SAMPLE_RATE = 16000
MODEL_PATH = "models/vosk-model-small-en-us-0.15"

class ASRFile:
    """
    ASR that processes audio files instead of microphone input.
    Supports MP4, WAV, MP3, etc. (anything ffmpeg can read).
    """
    
    def __init__(self, model_path=MODEL_PATH, sample_rate=SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.model = vosk.Model(model_path)
    
    def transcribe_file(self, audio_file):
        """
        Transcribe an audio file to text.
        
        Args:
            audio_file: Path to audio file (MP4, WAV, MP3, etc.)
        
        Returns:
            Recognized text string
        """
        # Convert to WAV if not already
        if not audio_file.endswith('.wav'):
            wav_file = convert_to_wav(audio_file)
        else:
            wav_file = audio_file
        
        # Open and process WAV file
        with wave.open(wav_file, "rb") as wf:
            # Verify format
            if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != self.sample_rate:
                print(f"⚠️ Audio format mismatch. Expected: 16kHz, mono, 16-bit")
                print(f"   Got: {wf.getframerate()}Hz, {wf.getnchannels()}ch, {wf.getsampwidth()*8}bit")
                # Reconvert with correct parameters
                wav_file = convert_to_wav(audio_file, sample_rate=self.sample_rate)
                wf = wave.open(wav_file, "rb")
            
            # Create recognizer
            recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
            
            # Process audio in chunks
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                recognizer.AcceptWaveform(data)
            
            # Get final result
            result = json.loads(recognizer.FinalResult())
            text = result.get("text", "").strip()
            
            print(f"ASR: {text}")
            return text
