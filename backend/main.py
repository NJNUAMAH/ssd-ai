from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_engine import generate_assistant_reply

app = FastAPI(title="SSD AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "https://sites.google.com",
        "https://www.google.com",
    ],
    allow_origin_regex=r"https://.*\.googleusercontent\.com",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    reply, _mode = await generate_assistant_reply(req.message)
    return {"reply": reply}