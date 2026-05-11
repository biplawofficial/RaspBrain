import requests

from services.stt_service import (
    record_audio,
    transcribe_audio
)

from services.tts_service import speak


API_URL = "http://127.0.0.1:8000/chat/"


while True:

    try:

        # RECORD
        record_audio()

        # TRANSCRIBE
        text = transcribe_audio()

        print("\nUSER SAID:")
        print(text)

        # SEND TO ASSISTANT
        response = requests.post(
            API_URL,
            json={
                "message": text
            }
        )

        assistant_reply = response.text

        print("\nASSISTANT:")
        print(assistant_reply)

        # SPEAK RESPONSE
        speak(assistant_reply)

    except KeyboardInterrupt:

        print("\nExiting...")
        break

    except Exception as e:

        print("ERROR:", e)
