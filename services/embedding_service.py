from pinecone import Pinecone
from dotenv import load_dotenv
import os

load_dotenv()

pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

def generate_embedding(text: str):

    response = pc.inference.embed(
        model="llama-text-embed-v2",
        inputs=[text],
        parameters={
            "input_type": "passage",
            "truncate": "END"
        }
    )

    embedding = response[0]["values"]

    return embedding
