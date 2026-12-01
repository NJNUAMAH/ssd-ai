import os
import httpx


async def generate_assistant_reply(message: str, context: str = "") -> tuple[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

    if not api_key:
        return "Service configuration is missing the Gemini API key.", "error"

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (
        "You are the SSD AI assistant for the UESD School of Sustainable Development Opportunity Hub. "
        "Answer clearly and concisely using the provided context when relevant.\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{message}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, params={"key": api_key}, json=payload)
        response.raise_for_status()
        data = response.json()

    candidates = data.get("candidates") or []
    parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
    reply = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")).strip()

    if not reply:
        return "I couldn't generate a response right now. Please try again.", "gemini"

    return reply, "gemini"