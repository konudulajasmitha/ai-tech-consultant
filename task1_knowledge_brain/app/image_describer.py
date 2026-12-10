import asyncio
import json
import os
from pathlib import Path
import anthropic
import httpx

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"
DESCRIPTIONS_FILE = DATA_DIR / "image_descriptions.json"


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


async def describe_image_url(
    client: anthropic.AsyncAnthropic,
    http_client: httpx.AsyncClient,
    image_url: str,
    article_title: str,
) -> str:
    resp = await http_client.get(image_url)
    resp.raise_for_status()
    content_type = resp.headers.get("content-type", "").split(";")[0].strip().lower()
    if content_type not in {"image/png", "image/jpeg", "image/webp", "image/gif"}:
        return f"Skipped non-standard image type ({content_type or 'unknown'}) at {image_url}"

    import base64
    b64_data = base64.standard_b64encode(resp.content).decode("ascii")
    msg = await client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=200,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": content_type,
                            "data": b64_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": (
                            f"This image is from the help-center article '{article_title}'. "
                            "Describe any UI screens, buttons, settings, or steps shown in 1-2 short sentences."
                        ),
                    },
                ],
            }
        ],
    )
    texts = [block.text.strip() for block in msg.content if getattr(block, "text", None)]
    return " ".join(texts) or "No description returned."


async def run_image_descriptions(max_images: int = 3) -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY first, e.g.: ='sk-ant-...'")
        return

    downloaded = load_json(PROGRESS_FILE, {"completed_urls": [], "articles": {}})
    descriptions = load_json(DESCRIPTIONS_FILE, {"images": {}})
    claude = anthropic.AsyncAnthropic()
    processed = 0

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as http_client:
        for article_url, article in downloaded.get("articles", {}).items():
            for img_url in article.get("images", []):
                if img_url in descriptions["images"]:
                    continue
                try:
                    desc = await describe_image_url(
                        claude,
                        http_client,
                        img_url,
                        article.get("title", "Help Article"),
                    )
                except Exception as exc:
                    desc = f"Failed to inspect image ({exc})"

                descriptions["images"][img_url] = {
                    "article_url": article_url,
                    "description": desc,
                }
                save_json(DESCRIPTIONS_FILE, descriptions)
                print(f"[{processed + 1}/{max_images}] {img_url} -> {desc}")
                processed += 1
                if processed >= max_images:
                    return
                await asyncio.sleep(1.0)

    print("No new images to process.")


if __name__ == "__main__":
    asyncio.run(run_image_descriptions(max_images=3))
