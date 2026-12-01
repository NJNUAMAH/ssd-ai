import os
import httpx

try:
    from backend.kb_service import fetch_ssd_context
except ModuleNotFoundError:
    from kb_service import fetch_ssd_context


GEMINI_API_URL_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)

SYSTEM_INSTRUCTION = """You are SSD AI, a helpful assistant for students, applicants, and graduates
connected to the School of Sustainable Development (SSD) at the University of Environment and
Sustainable Development (UESD) and the UESD SSD Opportunity Hub.

Guidelines:
- Prioritize accurate information from the provided SSD & Opportunity context.
- Note that BSc. Environment and Public Health falls under SNESS rather than SSD.
- When drafting application letters, personal statements, or scholarship/competition responses,
  keep them clear, structured, and easy to customize.
- Format responses cleanly using Markdown (headings, bold text, and bullet lists) so they render
  well in the chat widget.
"""


def _extract_reply_text(data: dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        return ""

    content = candidates[0].get("content") or {}
    parts = content.get("parts") or []
    text_chunks = [part.get("text", "") for part in parts if isinstance(part, dict) and part.get("text")]
    return "\n".join(text_chunks).strip()


async def generate_assistant_reply(user_message: str) -> tuple[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return (
            "SSD AI is not configured with a Gemini API key yet. Please check the server environment settings.",
            "config_error",
        )

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    url = GEMINI_API_URL_TEMPLATE.format(model=model)

    context_text = ""
    try:
        context_text = await fetch_ssd_context(user_message)
    except Exception:
        context_text = ""

    prompt_sections = []
    if context_text:
        prompt_sections.append(f"Relevant SSD & Opportunity Context:\n{context_text}")
    prompt_sections.append(f"User Question / Request:\n{user_message}")
    combined_prompt = "\n\n".join(prompt_sections)

    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": combined_prompt}],
            }
        ],
        "tools": [{"google_search": {}}],
    }

    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as e:
        status_code = e.response.status_code
        if status_code == 429:
            return (
                "SSD AI has reached its temporary free-tier request limit right now. Please wait about a minute and try your question again.",
                "rate_limited",
            )
        return (
            f"SSD AI encountered a service error (HTTP {status_code}). Please try again shortly.",
            "error",
        )
    except httpx.RequestError:
        return (
            "SSD AI could not reach the AI service right now. Please check your connection and try again.",
            "network_error",
        )

    reply_text = _extract_reply_text(data)
    if not reply_text:
        return (
            "I couldn't generate a response for that request. Please try rephrasing your question.",
            "empty_response",
        )

    mode = "grounded_search" if data.get("candidates", [{}])[0].get("groundingMetadata") else "assistant"
    return reply_text, mode