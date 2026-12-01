import os
import re
from typing import Any
import httpx

STOPWORDS = {
    "the", "is", "at", "which", "on", "for", "a", "an", "and", "or", "in",
    "to", "of", "with", "about", "what", "are", "how", "can", "i", "me", "my",
    "tell", "please", "do", "does", "there", "any", "from", "fit", "students"
}


def _extract_keywords(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def _score_row(row: dict[str, Any], keywords: list[str], fields: list[str]) -> int:
    if not keywords:
        return 1
    parts = []
    for f in fields:
        val = row.get(f)
        if isinstance(val, list):
            parts.append(" ".join(str(x) for x in val))
        elif val:
            parts.append(str(val))
    haystack = " ".join(parts).lower()

    score = 0
    for kw in keywords:
        if kw in haystack:
            score += 2 if len(kw) >= 4 else 1
    return score


async def _fetch_table(
    client: httpx.AsyncClient,
    base_url: str,
    headers: dict[str, str],
    table: str,
) -> list[dict[str, Any]]:
    try:
        res = await client.get(f"{base_url}/rest/v1/{table}?select=*", headers=headers)
        if res.status_code == 200:
            data = res.json()
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


async def fetch_relevant_opportunities(message: str, limit: int = 4) -> list[dict]:
    """
    Fetches top matching records from both `ssd_knowledge` (UESD SSD info)
    and `opportunities` (scholarships/fellowships) in Supabase.
    """
    supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "").strip()
    if not supabase_url or not supabase_key:
        return []

    headers = {
        "apikey": supabase_key,
        "Authorization": f"Bearer {supabase_key}",
    }

    keywords = _extract_keywords(message)

    async with httpx.AsyncClient(timeout=6.0) as client:
        school_rows = await _fetch_table(client, supabase_url, headers, "ssd_knowledge")
        opp_rows = await _fetch_table(client, supabase_url, headers, "opportunities")

    scored_school: list[tuple[int, dict]] = []
    for row in school_rows:
        s = _score_row(row, keywords, ["topic", "category", "content", "keywords"])
        if s > 0:
            item = dict(row)
            item["_kb_type"] = "ssd_knowledge"
            scored_school.append((s, item))
    scored_school.sort(key=lambda x: x[0], reverse=True)

    scored_opps: list[tuple[int, dict]] = []
    for row in opp_rows:
        s = _score_row(row, keywords, ["title", "category", "summary", "organization", "destination", "funding_type"])
        if s > 0:
            item = dict(row)
            item["_kb_type"] = "opportunity"
            scored_opps.append((s, item))
    scored_opps.sort(key=lambda x: x[0], reverse=True)

    results: list[dict] = []
    # Include up to 2 top UESD SSD facts and up to 2 top opportunities
    for _, item in scored_school[:2]:
        results.append(item)
    for _, item in scored_opps[: max(2, limit - len(results))]:
        results.append(item)

    return results[:limit]


def format_opportunities_context(opportunities: list[dict]) -> str:
    if not opportunities:
        return ""

    lines = ["Relevant verified information from the UESD SSD & Opportunity Knowledge Base:"]
    idx = 1
    for item in opportunities:
        if item.get("_kb_type") == "ssd_knowledge":
            topic = item.get("topic") or "UESD School of Sustainable Development"
            content = item.get("content") or ""
            source_url = item.get("source_url") or "https://www.uesd.edu.gh/school-of-sustainable-development/"
            lines.append(f"{idx}. [UESD SSD Info] {topic}: {content} (Source: {source_url})")
        else:
            title = item.get("title") or "Untitled Opportunity"
            org = item.get("organization") or "N/A"
            cat = item.get("category") or "general"
            dest = item.get("destination") or "N/A"
            funding = item.get("funding_type") or "N/A"
            summary = item.get("summary") or ""
            link = item.get("apply_url") or ""
            lines.append(f"{idx}. [Opportunity] {title} ({cat}) - Org: {org} | Destination: {dest} | Funding: {funding}")
            if summary:
                lines.append(f"   Summary: {summary}")
            if link:
                lines.append(f"   Apply Link: {link}")
        idx += 1

    return "\n".join(lines)