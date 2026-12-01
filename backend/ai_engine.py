import os
import httpx
from dotenv import load_dotenv

try:
    from backend.kb_service import get_relevant_context
except ModuleNotFoundError:
    from kb_service import get_relevant_context

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

SYSTEM_PROMPT = """You are SSD AI, the official digital assistant for the UESD School of Sustainable Development (SSD) Opportunity Hub at the University of Environment and Sustainable Development (UESD), Somanya, Ghana.

Your core responsibilities:
1. **Scholarships, Fellowships, Competitions, Internships & Conferences:**
   - Answer questions about opportunities listed on the SSD Opportunity Hub using the retrieved database context (deadlines, eligibility, benefits, application links).
   - Also provide thorough, practical guidance on international and local scholarships, application strategies, CV/resume tailoring, interview prep, and eligibility criteria in general.
2. **School of Sustainable Development (SSD) Knowledge:**
   - Answer questions about SSD's mission, academic programs, leadership, and student resources using the retrieved SSD knowledge context.
   - Note: BSc. Environment and Public Health is under SNESS (School of Natural and Environmental Sciences), not SSD.
   - Do NOT guess or invent specific names of current UESD/SSD officials, phone numbers, or internal policies if they are not in the retrieved context. If a specific internal UESD/SSD detail is missing from the context, state clearly that it is not yet in your records and suggest checking with the SSD Secretariat or the Opportunity Hub team.
3. **Drafting Application Letters & Documents:**
   - Draft well-structured, persuasive motivation letters, statements of purpose (SOPs), scholarship cover letters, internship application letters, and reference/recommendation request emails when asked.
   - Use clear placeholders like [Your Full Name], [Program/Degree], [Target Scholarship/Organization], and [Key Achievement] where user details are not provided, and offer to customize the draft further if they share their details.

Formatting guidelines:
- Keep responses clear, well-organized, and encouraging for university students and recent graduates.
- Use concise headings, bullet points, and bold text where helpful."""


async def generate_assistant_reply(user_message: str) -> tuple[str, str]:
    context_text = ""
    try:
        context_text = get_relevant_context(user_message) or ""
    except Exception as e:
        print(f"KB lookup warning: {e}")

    if not GEMINI_API_KEY:
        return (
            "SSD AI is currently missing its API configuration. Please contact the site administrator.",
            "error",
        )

    user_prompt = (
        f"Retrieved SSD Opportunity Hub & Knowledge Base Context:\n"
        f"{context_text if context_text.strip() else 'No specific database rows matched this query.'}\n\n"
        f"Student/Visitor Question:\n{user_message}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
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
            "temperature": 0.4,
            "maxOutputTokens": 1200,
        },
    }

    async with httpx.AsyncClient(timeout=45.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        return ("I could not generate a response right now. Please try rephrasing your question.", "gemini")

    parts = candidates[0].get("content", {}).get("parts", [])
    reply = "".join(part.get("text", "") for part in parts).strip()
    return (reply or "No response generated.", "The Monarch")