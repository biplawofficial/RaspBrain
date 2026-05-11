from fastapi import APIRouter
from pydantic import BaseModel
from concurrent.futures import ThreadPoolExecutor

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

# thread pool for background tasks (keep it small for raspberry pi)
_executor = ThreadPoolExecutor(max_workers=2)


class ChatInput(BaseModel):
    message: str


SYSTEM_PROMPT = (
    "You are Raspberry.\n\n"
    "A persistent AI assistant running on a Raspberry Pi.\n\n"
    "You have:\n"
    "- short-term conversation memory\n"
    "- long-term semantic memory\n\n"
    "Speak naturally.\n"
    "Keep responses concise.\n"
    "Use memories naturally when relevant."
)


@router.post("/")
def chat(data: ChatInput):

    message = data.message.strip()

    # edge case: empty message
    if not message:
        return {"error": "Message cannot be empty"}

    memories = []
    memory_context = ""

    # SHORT-TERM MEMORY
    conversation_context = get_conversation_context()

    # LONG-TERM MEMORY RETRIEVAL
    print(f"\n[CHAT] message='{message[:80]}'")
    use_memory = should_retrieve_memory(message)
    print(f"[CHAT] should_retrieve={use_memory}")

    if use_memory:

        memories = search_memory(message)

        memory_context = "\n".join([
            memory["text"]
            for memory in memories
        ])

    # FINAL PROMPT
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Conversation History:\n{conversation_context}\n\n"
        f"Relevant Long-Term Memories:\n{memory_context}\n\n"
        f"User:\n{message}\n\n"
        f"Assistant:\n"
    )

    # STORE USER SHORT-TERM MEMORY
    add_message("User", message)

    # START the store check NOW, in parallel with streaming
    # by the time streaming finishes, this will already have the answer
    store_future = _executor.submit(should_store_memory, message)

    def generate():

        full_response = ""

        for chunk in stream_llm(prompt):

            full_response += chunk

            yield chunk

        # save assistant response to short-term memory
        if full_response:
            add_message("Assistant", full_response)

        # the classifier has been running in parallel, just grab the result
        try:
            should_store = store_future.result(timeout=30)
            print(f"[CHAT] should_store={should_store}")

            if should_store:
                # fire and forget — save in background so connection closes fast
                _executor.submit(_save_memory_safe, message)

        except Exception as e:
            print(f"[CHAT] post-stream error: {type(e).__name__}: {e}")

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )


def _save_memory_safe(text: str):
    """Wrapper to catch errors in background save."""
    try:
        save_memory(text)
    except Exception as e:
        print(f"[CHAT] background save error: {type(e).__name__}: {e}")
