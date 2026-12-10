import asyncio
import json
from pathlib import Path
from bs4 import BeautifulSoup
import httpx

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
URLS_FILE = DATA_DIR / "sitemap_urls.json"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"


async def fetch_batch(batch_size: int = 25) -> None:
    if not URLS_FILE.exists():
        print("Run daily_sync.py first to create sitemap_urls.json.")
        return

    all_urls = json.loads(URLS_FILE.read_text(encoding="utf-8"))
    article_urls = [u for u in all_urls if "/support/solutions/articles/" in u]

    state = {"completed_urls": [], "articles": {}}
    if PROGRESS_FILE.exists():
        state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))

    done = set(state.get("completed_urls", []))
    todo = [u for u in article_urls if u not in done][:batch_size]

    if not todo:
        print("No remaining articles to download.")
        return

    headers = {"User-Agent": "AITechConsultantLearner/1.0"}
    async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True) as client:
        for idx, url in enumerate(todo, start=1):
            try:
                resp = await client.get(url)
                resp.raise_for_status()
                soup = BeautifulSoup(resp.text, "html.parser")
                title = soup.title.string.strip() if soup.title and soup.title.string else url
                main = soup.select_one(".article-body, .article-content, main, article") or soup
                text = "\n".join(line.strip() for line in main.get_text("\n").splitlines() if line.strip())
                images = [img.get("src") for img in main.find_all("img") if img.get("src")]
                state["articles"][url] = {"title": title, "text": text, "images": images}
                state["completed_urls"].append(url)
                print(f"[{idx}/{len(todo)}] Saved: {title[:70]}")
            except Exception as exc:
                print(f"[{idx}/{len(todo)}] Failed {url}: {exc}")

    PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"Total downloaded articles: {len(state['articles'])}")


if __name__ == "__main__":
    asyncio.run(fetch_batch(25))
