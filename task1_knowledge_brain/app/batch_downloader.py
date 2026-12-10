import asyncio
import json
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import httpx

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
URLS_FILE = DATA_DIR / "sitemap_urls.json"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"


def load_progress() -> dict:
    if not PROGRESS_FILE.exists():
        return {"completed_urls": [], "articles": {}}
    return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))


def save_progress(state: dict) -> None:
    PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def extract_article_data(url: str, html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"
    container = soup.find("article") or soup.find("main") or soup.body

    lines = [
        line.strip()
        for line in (container.get_text("\n") if container else "").splitlines()
        if line.strip()
    ]
    text = "\n".join(lines)

    images: list[str] = []
    if container:
        for img in container.find_all("img"):
            src = img.get("src")
            if isinstance(src, str) and src.strip():
                full_url = urljoin(url, src.strip())
                if full_url not in images:
                    images.append(full_url)

    return {
        "url": url,
        "title": title,
        "text": text,
        "images": images,
    }


async def download_batch(batch_size: int = 5, delay_seconds: float = 1.5) -> None:
    all_urls: list[str] = json.loads(URLS_FILE.read_text(encoding="utf-8"))
    article_urls = [u for u in all_urls if "/support/solutions/articles/" in u]

    state = load_progress()
    completed_set = set(state["completed_urls"])
    remaining = [u for u in article_urls if u not in completed_set]

    batch = remaining[:batch_size]
    if not batch:
        print(f"All {len(article_urls)} article URLs already downloaded.")
        return

    headers = {"User-Agent": "AITechConsultantLearner/1.0"}
    async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True) as client:
        for url in batch:
            response = await client.get(url)
            response.raise_for_status()
            article = extract_article_data(url, response.text)
            state["articles"][url] = article
            state["completed_urls"].append(url)
            save_progress(state)
            print(f"Saved ({len(state['completed_urls'])}/{len(article_urls)}): {article['title']}")
            await asyncio.sleep(delay_seconds)


if __name__ == "__main__":
    asyncio.run(download_batch(batch_size=5, delay_seconds=1.5))
