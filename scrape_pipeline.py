import os
import re
from pathlib import Path
from dotenv import load_dotenv
import requests

# Always load the .env file next to this script.
load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=True)

api_key = os.getenv("FIRECRAWL_API_KEY")
if not api_key:
    raise ValueError(
        "FIRECRAWL_API_KEY is not loaded. Save it in .env as FIRECRAWL_API_KEY=fc-..."
    )

# --- Step 01: Search + scrape with Firecrawl ---

api_url = "https://api.firecrawl.dev/v2/search"

headers = {
    "Authorization": f"Bearer {api_key}"
}

payload = {
    "query": "Chipotle investor relations press releases",
    "limit": 5,
    "scrapeOptions": {"formats": ["markdown"]}
}
session = requests.Session()

try:
    # First try default networking (including proxy env settings).
    response = session.post(api_url, headers=headers, json=payload, timeout=30)
except requests.exceptions.ProxyError:
    # If the configured proxy blocks traffic, retry once without env proxies.
    try:
        session.trust_env = False
        response = session.post(api_url, headers=headers, json=payload, timeout=30)
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Request to Firecrawl failed: {exc}") from exc
except requests.exceptions.RequestException as exc:
    raise RuntimeError(f"Request to Firecrawl failed: {exc}") from exc

response.raise_for_status()
data = response.json()
results = data["data"]["web"]
print(f"Firecrawl returned {len(results)} results")

for r in results:
    print(f"  - {r['title']}")
    print(f"    {r['url']}")
    print(f"    markdown length: {len(r.get('markdown') or '')} chars")

# --- Step 02: Save results as markdown files ---

def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[\s_]+", "-", text).strip("-")

out_dir = Path(__file__).resolve().parent / "knowledge" / "raw"
out_dir.mkdir(parents=True, exist_ok=True)

saved = 0
for idx, r in enumerate(results, start=1):
    markdown = r.get("markdown") or ""
    if not markdown:
        continue
    slug = slugify(r.get("title") or "untitled")
    filename = f"{idx:02d}-{slug}.md"
    (out_dir / filename).write_text(markdown, encoding="utf-8")
    saved += 1

print(f"Saved {saved} markdown files to {out_dir}")
