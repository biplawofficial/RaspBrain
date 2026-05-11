from fastapi import APIRouter
from pydantic import BaseModel

from services.memory_service import (
    search_memory,
    save_memory
)

from fastapi.responses import StreamingResponse
from services.llm_service import (
    stream_llm,
    should_retrieve_memory,
    should_store_memory
)

from services.conversation_service import (
    add_message,
    get_conversation_context
)

router = APIRouter()


class ChatInput(BaseModel):
    message: str


SYSTEM_PROMPT = """
You are Raspberry.

A persistent AI assistant running on a Raspberry Pi.

You have:
- short-term conversation memory
- long-term semantic memory

Speak naturally.
Keep responses concise.
Use memories naturally when relevant.
"""


@router.post("/")
def chat(data: ChatInput):

    memories = []
    memory_context = ""

    # SHORT-TERM MEMORY
    conversation_context = get_conversation_context()

    # LONG-TERM MEMORY RETRIEVAL
    use_memory = should_retrieve_memory(data.message)

    if use_memory:

        memories = search_memory(data.message)

        memory_context = "\n".join([
            memory["text"]
            for memory in memories
        ])

    # FINAL PROMPT
    prompt = f"""
{SYSTEM_PROMPT}

Conversation History:
{conversation_context}

Relevant Long-Term Memories:
{memory_context}

User:
{data.message}

Assistant:
"""

    # STORE USER SHORT-TERM MEMORY
    add_message("User", data.message)

    full_response = ""

    def generate():

        full_response = ""

        for chunk in stream_llm(prompt):

            full_response += chunk

            yield chunk

        add_message("Assistant", full_response)
    # SAVE LONG-TERM MEMORY
    if should_store_memory(data.message):

        save_memory(data.message)

    return StreamingResponse(
    generate(),
    media_type="text/plain"
)
