# audio_utils.py
import subprocess
import os

def convert_to_wav(input_file, output_file=None, sample_rate=16000):
    """
    Convert MP4/any audio to WAV format compatible with Vosk.
    
    Args:
        input_file: Path to input audio/video file
        output_file: Path to output WAV file (optional)
        sample_rate: Target sample rate (default 16000)
    
    Returns:
        Path to converted WAV file
    """
    if output_file is None:
        base = os.path.splitext(input_file)[0]
        output_file = f"{base}_converted.wav"
    
    # Use ffmpeg to convert
    cmd = [
        "ffmpeg", "-i", input_file,
        "-ar", str(sample_rate),  # Sample rate
        "-ac", "1",               # Mono
        "-sample_fmt", "s16",     # 16-bit PCM
        "-y",                     # Overwrite output
        output_file
    ]
    
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"✓ Converted {input_file} → {output_file}")
    return output_file
