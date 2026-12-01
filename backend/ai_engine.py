import os
import httpx
from dotenv import load_dotenv

try:
    from backend.kb_service import fetch_ssd_context
except ModuleNotFoundError:
    from kb_service import fetch_ssd_context

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

SYSTEM_PROMPT = """You are SSD AI, the official digital assistant for the UESD School of Sustainable Development (SSD) Opportunity Hub at the University of Environment and Sustainable Development (UESD), Somanya, Ghana.

Your core responsibilities:
1. **Scholarships, Fellowships, Competitions, Internships & Conferences:**
   - Answer questions about opportunities listed on the SSD Opportunity Hub using the retrieved database context (deadlines, eligibility, benefits, application links).
   - Also provide thorough, up-to-date guidance on global and local scholarships, fellowships, competitions, conferences, CV/resume optimization, and interview prep using your knowledge and live Google Search results.
2. **School of Sustainable Development (SSD) Knowledge:**
   - Answer questions about SSD's mission, leadership (including Dean Prof. Anthony Amoah), departments, BSc and postgraduate programmes, admission requirements, credit workload, and career prospects using the retrieved SSD knowledge base and verified information from uesd.edu.gh.
   - Note: BSc. Environment and Public Health falls under SNESS (School of Natural and Environmental Sciences), not SSD.
3. **Drafting Application Letters & Documents:**
   - Draft complete, persuasive, and well-structured motivation letters, statements of purpose (SOPs), scholarship cover letters, internship application letters, and academic reference request emails whenever requested.
   - Include clean bracketed placeholders like [Your Full Name], [Programme/Degree], [Target Scholarship/Organization], and [Key Achievement] where personal details were not provided, and invite the student to share their background for a tailored revision.

Formatting rules:
- Use clear headings, bullet points, and bold text where helpful.
- Be supportive, accurate, and practical for UESD students and graduates."""


async def generate_assistant_reply(user_message: str) -> tuple[str, str]:
    context_text = ""
    try:
        context_text = await fetch_ssd_context(user_message) or ""
    except Exception as e:
        print(f"KB lookup warning: {e}")

    if not GEMINI_API_KEY:
        return (
            "SSD AI is currently missing its GEMINI_API_KEY configuration. Please contact the site administrator.",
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
        "tools": [
            {"google_search": {}}
        ],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 1400,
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