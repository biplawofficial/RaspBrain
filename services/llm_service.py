import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL = "gpt-oss:120b-cloud"

MEMORY_KEYWORDS = [
    "remember",
    "who",
    "what",
    "favorite",
    "saved",
    "know",
    "likes",
    "like",
    "about"
]


def ask_llm(prompt: str):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    data = response.json()

    return data["response"]


def stream_llm(prompt: str):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": True
        },
        stream=True
    )

    for line in response.iter_lines():

        if line:

            chunk = json.loads(line)

            if "response" in chunk:

                yield chunk["response"]


def should_retrieve_memory(message: str):

    text = message.lower()

    return any(
        keyword in text
        for keyword in MEMORY_KEYWORDS
    )


def should_store_memory(message: str):

    if len(message.split()) < 4:
        return False

    return True
