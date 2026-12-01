import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from backend.ai_engine import generate_assistant_reply
    from backend.kb_service import fetch_ssd_context
except ModuleNotFoundError:
    from ai_engine import generate_assistant_reply
    from kb_service import fetch_ssd_context

app = FastAPI(title="SSD AI Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat")
async def chat(payload: ChatRequest):
    context = await fetch_ssd_context(payload.message)
    reply, mode = await generate_assistant_reply(payload.message, context)
    return {"reply": reply, "mode": mode}