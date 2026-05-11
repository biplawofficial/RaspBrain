from fastapi import APIRouter
from pydantic import BaseModel
from services.memory_service import save_memory, search_memory

router = APIRouter()

class MemoryInput(BaseModel):
    text: str

@router.post("/save")
def save(memory: MemoryInput):
    return save_memory(memory.text)

@router.post("/search")
def search(memory: MemoryInput):
    return search_memory(memory.text)
