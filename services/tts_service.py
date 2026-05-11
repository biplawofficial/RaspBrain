import subprocess


PIPER_PATH = "/home/c1/piper-tts/piper"

VOICE_MODEL = "/home/c1/piper-tts/en_US-lessac-medium.onnx"


def speak(text: str):

    print("Assistant:", text)

    command = f'''
echo "{text}" | \
{PIPER_PATH} \
--model {VOICE_MODEL} \
--output_file /tmp/output.wav
'''

    subprocess.run(command, shell=True)

    subprocess.run(
        "aplay /tmp/output.wav",
        shell=True
    )
