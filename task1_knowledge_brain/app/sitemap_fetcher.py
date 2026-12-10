import asyncio
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import httpx

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
OUTPUT_FILE = Path(__file__).resolve().parents[2] / "data" / "task1" / "sitemap_urls.json"


async def fetch_urls(delay_seconds: float = 0.5) -> list[str]:
    headers = {"User-Agent": "AITechConsultantLearner/1.0"}
    async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
        response = await client.get(SITEMAP_URL)
        response.raise_for_status()
        await asyncio.sleep(delay_seconds)

    root = ET.fromstring(response.text)
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [
        loc.text.strip()
        for loc in root.findall(".//sm:url/sm:loc", namespace)
        if loc.text and loc.text.strip()
    ]
    return urls


async def main() -> None:
    urls = await fetch_urls()
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(urls, indent=2), encoding="utf-8")
    print(f"Saved {len(urls)} URLs to {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
