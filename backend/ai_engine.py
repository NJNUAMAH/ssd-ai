import os
from dotenv import load_dotenv
import httpx

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

SYSTEM_PROMPT = """
You are SSD AI, the helpful assistant for the School of Sustainable Development (SSD)
Opportunity Hub at the University of Environment and Sustainable Development (UESD).
Answer clearly, concisely, and accurately using the provided knowledge base context.
If something is not in the context, say so honestly instead of guessing.
""".strip()


async def generate_assistant_reply(user_message: str, kb_context: str = "") -> tuple[str, str]:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing in environment variables.")

    user_prompt = (
        f"Knowledge Base Context:\n{kb_context or 'No additional context provided.'}\n\n"
        f"User Question:\n{user_message}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "systemInstruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_prompt}],
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 280,
        },
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    candidates = data.get("candidates") or []
    if not candidates:
        return "I couldn't generate a response right now. Please try again.", "gemini"

    parts = ((candidates[0].get("content") or {}).get("parts")) or []
    reply = "".join(
        p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")
    ).strip()

    return (reply or "I couldn't generate a response right now. Please try again."), "gemini"