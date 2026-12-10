import json
from pathlib import Path
from fastapi import FastAPI

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"
NOTES_FILE = DATA_DIR / "free_image_notes.json"

app = FastAPI(title="Task 1 Free Knowledge Brain")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/stats")
def stats() -> dict:
    articles_count = 0
    if PROGRESS_FILE.exists():
        state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        articles_count = len(state.get("articles", {}))
    notes_count = 0
    if NOTES_FILE.exists():
        notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        notes_count = len(notes)
    return {"downloaded_articles": articles_count, "articles_with_images": notes_count}


@app.get("/search")
def search(q: str = "", limit: int = 5) -> dict:
    if not PROGRESS_FILE.exists() or not q.strip():
        return {"query": q, "results": []}

    state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    terms = [t.lower() for t in q.strip().split() if t.strip()]
    scored = []

    for url, art in state.get("articles", {}).items():
        title = art.get("title", "")
        text = art.get("text", "")
        haystack = f"{title}\n{text}".lower()
        score = sum(haystack.count(term) for term in terms)
        if score > 0:
            scored.append({
                "score": score,
                "title": title,
                "url": url,
                "preview": " ".join(text.splitlines()[:5])[:300],
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return {"query": q, "results": scored[:limit]}


@app.get("/search-images")
def search_images(q: str = "", limit: int = 5) -> dict:
    if not NOTES_FILE.exists() or not q.strip():
        return {"query": q, "results": []}

    notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    terms = [t.lower() for t in q.strip().split() if t.strip()]
    matches = []

    for url, info in notes.items():
        title = info.get("title", "")
        haystack = f"{title}\n{url}".lower()
        score = sum(haystack.count(term) for term in terms)
        if score > 0:
            matches.append({
                "score": score,
                "title": title,
                "url": url,
                "image_count": info.get("image_count", 0),
                "sample_images": info.get("sample_images", []),
            })

    matches.sort(key=lambda x: x["score"], reverse=True)
    return {"query": q, "results": matches[:limit]}


@app.get("/search-all")
def search_all(q: str = "", limit: int = 5) -> dict:
    if not q.strip():
        return {"query": q, "text_results": [], "image_results": []}

    terms = [t.lower() for t in q.strip().split() if t.strip()]
    text_results = []
    image_results = []

    if PROGRESS_FILE.exists():
        state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        for url, art in state.get("articles", {}).items():
            title = art.get("title", "")
            text = art.get("text", "")
            haystack = f"{title}\n{text}".lower()
            score = sum(haystack.count(term) for term in terms)
            if score > 0:
                text_results.append({
                    "score": score,
                    "title": title,
                    "url": url,
                    "preview": " ".join(text.splitlines()[:5])[:300],
                })
        text_results.sort(key=lambda x: x["score"], reverse=True)

    if NOTES_FILE.exists():
        notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        for url, info in notes.items():
            title = info.get("title", "")
            haystack = f"{title}\n{url}".lower()
            score = sum(haystack.count(term) for term in terms)
            if score > 0:
                image_results.append({
                    "score": score,
                    "title": title,
                    "url": url,
                    "image_count": info.get("image_count", 0),
                    "sample_images": info.get("sample_images", []),
                })
        image_results.sort(key=lambda x: x["score"], reverse=True)

    return {
        "query": q,
        "text_results": text_results[:limit],
        "image_results": image_results[:limit],
    }