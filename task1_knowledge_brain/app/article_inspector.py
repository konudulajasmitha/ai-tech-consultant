import asyncio
import json
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import httpx

URLS_FILE = Path(__file__).resolve().parents[2] / "data" / "task1" / "sitemap_urls.json"


async def inspect_first_article(delay_seconds: float = 1.0) -> None:
    urls = json.loads(URLS_FILE.read_text(encoding="utf-8"))
    if not urls:
        print("No URLs found in sitemap_urls.json")
        return

    target_url = urls[0]
    headers = {"User-Agent": "AITechConsultantLearner/1.0"}

    async with httpx.AsyncClient(headers=headers, timeout=30.0, follow_redirects=True) as client:
        response = await client.get(target_url)
        response.raise_for_status()
        await asyncio.sleep(delay_seconds)

    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"

    main_container = soup.find("article") or soup.find("main") or soup.body
    text_lines = [
        line.strip()
        for line in (main_container.get_text("\n") if main_container else "").splitlines()
        if line.strip()
    ]
    preview_text = " ".join(text_lines)[:400]

    images: list[str] = []
    if main_container:
        for img in main_container.find_all("img"):
            src = img.get("src")
            if isinstance(src, str) and src.strip():
                images.append(urljoin(target_url, src.strip()))

    print("URL:", target_url)
    print("Title:", title)
    print("Text preview:", preview_text)
    print(f"Images found ({len(images)}):", images[:5])


if __name__ == "__main__":
    asyncio.run(inspect_first_article())
