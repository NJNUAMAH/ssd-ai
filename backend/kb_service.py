import os
import httpx


async def fetch_ssd_context(query: str) -> str:
    supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    supabase_key = (
        os.getenv("SUPABASE_ANON_KEY", "").strip()
        or os.getenv("SUPABASE_KEY", "").strip()
    )

    if not supabase_url or not supabase_key:
        return ""

    headers = {
        "apikey": supabase_key,
        "Authorization": f"Bearer {supabase_key}",
    }

    chunks: list[str] = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for table in ("opportunities", "ssd_knowledge"):
            resp = await client.get(
                f"{supabase_url}/rest/v1/{table}",
                headers=headers,
                params={"select": "*", "limit": "20"},
            )
            if resp.status_code == 200:
                rows = resp.json()
                if isinstance(rows, list) and rows:
                    chunks.append(f"[{table}]\n" + "\n".join(str(r) for r in rows[:20]))

    return "\n\n".join(chunks)