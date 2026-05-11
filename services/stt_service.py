import subprocess


MIC_DEVICE = "bluez_source.00_A4_1C_7C_DB_01.handsfree_head_unit"

WHISPER_MODEL = "/home/c1/whisper.cpp/models/ggml-tiny.en.bin"

WHISPER_BINARY = "/home/c1/whisper.cpp/build/bin/whisper-cli"


def record_audio():

    print("Listening...")

    command = f'''
timeout 5 parec \
--device={MIC_DEVICE} \
--file-format=wav \
> /tmp/input.wav
'''

    subprocess.run(command, shell=True)


def transcribe_audio():

    command = f'''
{WHISPER_BINARY} \
-m {WHISPER_MODEL} \
-f /tmp/input.wav
'''

    result = subprocess.check_output(
        command,
        shell=True,
        text=True
    )

    return result
