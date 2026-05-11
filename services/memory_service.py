from database.db import conn, cursor
from services.embedding_service import generate_embedding
from services.vector_service import index
import uuid

def save_memory(text: str):

    memory_id = str(uuid.uuid4())

    cursor.execute(
        "INSERT INTO memories (content) VALUES (?)",
        (text,)
    )

    conn.commit()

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
    ])

    return {"status": "saved"}


def search_memory(query: str):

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

    return memories
