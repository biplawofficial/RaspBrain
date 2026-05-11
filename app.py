from fastapi import FastAPI
from routes.memory import router as memory_router
from routes.chat import router as chat_router

app = FastAPI()

app.include_router(
    memory_router,
    prefix="/memory"
)
app.include_router(
    chat_router,
    prefix="/chat"
)

@app.get("/")
def root():
    return {"status": "Brain Online"}
