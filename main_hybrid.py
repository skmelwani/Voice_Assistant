import sys
from nlu import parse
from dialog_manager import DialogManager
from audio_utils import convert_to_wav
from asr_file import ASRFile


def main(use_files=False, file_list=None):

    dialog = DialogManager()
    asr = ASRFile()

    if use_files:

        if not file_list:
            print("❌ Error: No files provided")
            return

        print("------Welcome to Voice Assistant-------")

        for audio_file in file_list:

            print(f"\n--- Processing: {audio_file} ---")

            # Convert only if mp4
            if audio_file.endswith(".mp4"):
                wav_file = convert_to_wav(audio_file)
            else:
                wav_file = audio_file

            # Transcribe
            text = asr.transcribe_file(wav_file)

            if not text:
                print("❌ No speech detected.")
                continue

            print("Recognized Text:", text)

            # NLU + Response
            nlu_result = parse(text)
            response = dialog.handle(nlu_result)

            print("Assistant:", response)


if __name__ == "__main__":

    files = sys.argv[1:]
    main(use_files=True, file_list=files)
