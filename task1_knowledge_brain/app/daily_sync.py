import asyncio
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import httpx

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
URLS_FILE = DATA_DIR / "sitemap_urls.json"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


async def sync_sitemap_state() -> None:
    headers = {"User-Agent": "AITechConsultantLearner/1.0"}
    async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
        response = await client.get(SITEMAP_URL)
        response.raise_for_status()

    root = ET.fromstring(response.text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    live_urls = [
        loc.text.strip()
        for loc in root.findall(".//sm:url/sm:loc", ns)
        if loc.text and loc.text.strip()
    ]
    live_article_urls = [u for u in live_urls if "/support/solutions/articles/" in u]
    live_set = set(live_article_urls)

    state = load_json(PROGRESS_FILE, {"completed_urls": [], "articles": {}})
    saved_articles: dict = state.get("articles", {})

    removed_urls = [u for u in list(saved_articles.keys()) if u not in live_set]
    for u in removed_urls:
        del saved_articles[u]

    state["articles"] = saved_articles
    state["completed_urls"] = [u for u in state.get("completed_urls", []) if u in live_set]

    new_urls = [u for u in live_article_urls if u not in set(state["completed_urls"])]
    save_json(URLS_FILE, live_urls)
    save_json(PROGRESS_FILE, state)

    print(f"Live articles: {len(live_article_urls)}")
    print(f"Removed deleted articles: {len(removed_urls)}")
    print(f"New articles waiting to download: {len(new_urls)}")


if __name__ == "__main__":
    asyncio.run(sync_sitemap_state())
