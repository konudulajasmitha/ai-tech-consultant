import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"
OUT_FILE = DATA_DIR / "free_image_notes.json"


def build_free_image_notes() -> None:
    if not PROGRESS_FILE.exists():
        print("No downloaded_articles.json found yet.")
        return

    state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    articles = state.get("articles", {})
    notes: dict = {}

    for url, art in articles.items():
        images = art.get("images", [])
        if not images:
            continue
        notes[url] = {
            "title": art.get("title", ""),
            "image_count": len(images),
            "sample_images": images[:10],
        }

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(notes, indent=2), encoding="utf-8")
    print(f"Saved free image notes for {len(notes)} articles to {OUT_FILE}")


if __name__ == "__main__":
    build_free_image_notes()
