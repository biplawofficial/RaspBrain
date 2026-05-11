import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL = "gpt-oss:120b-cloud"

CLASSIFIER_MODEL = "gpt-oss:20b-cloud"


def _classify(prompt: str) -> bool:
    """Ask the LLM a yes/no question. Returns True if 'yes'."""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": CLASSIFIER_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 200
                }
            },
            timeout=30
        )

        data = response.json()
        answer = data.get("response", "").strip().lower()

        # strip markdown formatting the model might add
        answer = answer.lstrip("*").lstrip()

        print(f"[CLASSIFIER] answer='{answer}' | thinking={bool(data.get('thinking'))}")

        return answer.startswith("yes")

    except Exception as e:
        print(f"[CLASSIFIER ERROR] {type(e).__name__}: {e}")
        return False


def ask_llm(prompt: str):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )

    data = response.json()

    return data.get("response", "")


def stream_llm(prompt: str):

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": True
            },
            stream=True,
            timeout=120
        )

        for line in response.iter_lines():

            if line:

                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError:
                    continue

                token = chunk.get("response", "")

                # only yield non-empty tokens (skip thinking phase empty chunks)
                if token:
                    yield token

                # stop if the model signals done
                if chunk.get("done", False):
                    break

    except requests.exceptions.ConnectionError as e:
        print(f"[STREAM ERROR] Connection lost: {e}")
    except requests.exceptions.Timeout:
        print("[STREAM ERROR] Request timed out")
    except Exception as e:
        print(f"[STREAM ERROR] {type(e).__name__}: {e}")


def should_retrieve_memory(message: str):

    # truncate very long messages for the classifier
    truncated = message[:500]

    prompt = (
        "Determine if the following user message is asking about something "
        "they previously told you, or is trying to recall past information from memory.\n\n"
        "Examples that SHOULD retrieve memory:\n"
        '- "What\'s my name?"\n'
        '- "Do you remember what I told you yesterday?"\n'
        '- "What are my hobbies?"\n'
        '- "Who am I?"\n\n'
        "Examples that should NOT retrieve memory:\n"
        '- "What is the capital of France?"\n'
        '- "Tell me a joke"\n'
        '- "How does gravity work?"\n'
        '- "Hello, how are you?"\n\n'
        f'User message: "{truncated}"\n\n'
        'Answer with ONLY "yes" or "no".'
    )

    return _classify(prompt)


def should_store_memory(message: str):

    # too short to be anything meaningful
    if len(message.split()) < 3:
        return False

    # truncate very long messages for the classifier
    truncated = message[:500]

    prompt = (
        "Determine if the following user message contains a personal fact, "
        "preference, or important information that should be remembered for future conversations.\n\n"
        "STORE if the user is sharing:\n"
        "- Personal info (name, age, location, job, etc.)\n"
        "- Preferences (likes, dislikes, favorites)\n"
        "- Important facts or requests to remember something\n"
        "- Life events, relationships, goals\n\n"
        "DO NOT STORE if the message is:\n"
        '- A generic question ("What is AI?", "How does X work?")\n'
        '- Casual chat ("Hello", "Thanks", "How are you?")\n'
        '- A command or request ("Write me a poem", "Help me debug")\n'
        "- Small talk or filler\n\n"
        f'User message: "{truncated}"\n\n'
        'Answer with ONLY "yes" or "no".'
    )

    return _classify(prompt)
