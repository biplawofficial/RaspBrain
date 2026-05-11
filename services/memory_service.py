from services.embedding_service import generate_embedding
from services.vector_service import index
import uuid

def save_memory(text: str):

    try:
        memory_id = str(uuid.uuid4())

        embedding = generate_embedding(text)

        index.upsert(
            vectors=[
                {
                    "id": memory_id,
                    "values": embedding,
                    "metadata": {
                        "text": text
                    }
                }
            ]
        )

        print(f"[MEMORY SAVED] id={memory_id} | text='{text[:80]}'")

        return {"status": "saved", "id": memory_id}

    except Exception as e:
        print(f"[MEMORY SAVE ERROR] {type(e).__name__}: {e}")
        return {"status": "error", "error": str(e)}


def search_memory(query: str):

    try:
        query_embedding = generate_embedding(query)

        results = index.query(
            vector=query_embedding,
            top_k=3,
            include_metadata=True
        )

        memories = []

        for match in results["matches"]:

            memories.append({
                "score": match["score"],
                "text": match["metadata"]["text"]
            })

        print(f"[MEMORY SEARCH] query='{query[:80]}' | found={len(memories)}")

        return memories

    except Exception as e:
        print(f"[MEMORY SEARCH ERROR] {type(e).__name__}: {e}")
        return []
