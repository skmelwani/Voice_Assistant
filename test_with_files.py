# test_with_files.py
from asr_file import ASRFile
from tts_mac import TTS
from nlu import parse
from dialog_manager import DialogManager

# Define your test audio files
TEST_SCENARIOS = [
    {
        "file": "samples/weather_query.mp4",
        "description": "Weather query for Munich"
    },
    {
        "file": "samples/create_appointment.mp4",
        "description": "Create appointment tomorrow"
    },
    {
        "file": "samples/list_events.mp4",
        "description": "List all events"
    },
    {
        "file": "samples/delete_previous.mp4",
        "description": "Delete previous appointment"
    }
]

def test_with_sample_files():
    """Test the system using pre-recorded audio files."""
    asr = ASRFile()
    tts = TTS(voice="Matilda")
    dialog = DialogManager()
    
    tts.speak("Testing with sample audio files")
    
    for scenario in TEST_SCENARIOS:
        print(f"\n{'='*60}")
        print(f"Testing: {scenario['description']}")
        print(f"File: {scenario['file']}")
        print(f"{'='*60}")
        
        # Transcribe audio file
        text = asr.transcribe_file(scenario['file'])
        
        if not text:
            print("⚠️ No text recognized")
            continue
        
        # Process with NLU and Dialog Manager
        nlu_result = parse(text)
        response = dialog.handle(nlu_result)
        
        print(f"NLU: {nlu_result}")
        print(f"Assistant: {response}")
        tts.speak(response)
        
        input("\nPress Enter to continue to next scenario...")

if __name__ == "__main__":
    test_with_sample_files()
