import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "task1"
PROGRESS_FILE = DATA_DIR / "downloaded_articles.json"
NOTES_FILE = DATA_DIR / "free_image_notes.json"
TASKS_FILE = DATA_DIR / "human_tasks.json"

app = FastAPI(title="Task 1 Free Knowledge Brain")


class ResolveTaskRequest(BaseModel):
    answer: str
    title: str | None = None
    url: str | None = None


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _save_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _tokenize(query: str) -> list[str]:
    raw_tokens = re.findall(r"[a-z0-9]+", query.lower())
    return [t for t in raw_tokens if len(t) >= 2]


def _count_whole_word(haystack_lower: str, term: str) -> int:
    return len(re.findall(rf"\b{re.escape(term)}\b", haystack_lower))


def _required_matched_terms(term_count: int) -> int:
    if term_count <= 1:
        return term_count
    return max(2, (term_count + 1) // 2)


def _score_articles(terms: list[str], articles: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    scored = []
    for url, art in articles.items():
        title = art.get("title", "")
        text = art.get("text", "")
        haystack = f"{title}\n{text}".lower()
        per_term = {term: _count_whole_word(haystack, term) for term in terms}
        score = sum(per_term.values())
        matched_terms = sum(1 for count in per_term.values() if count > 0)
        if score > 0:
            scored.append({
                "score": score,
                "matched_terms": matched_terms,
                "title": title,
                "url": url,
                "preview": " ".join(text.splitlines()[:5])[:300],
            })
    scored.sort(key=lambda x: (x["matched_terms"], x["score"]), reverse=True)
    return scored


def _score_image_notes(terms: list[str], notes: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    matches = []
    for url, info in notes.items():
        if not isinstance(info, dict):
            continue
        title = info.get("title", "")
        haystack = f"{title}\n{url}".lower()
        per_term = {term: _count_whole_word(haystack, term) for term in terms}
        score = sum(per_term.values())
        matched_terms = sum(1 for count in per_term.values() if count > 0)
        if score > 0:
            matches.append({
                "score": score,
                "matched_terms": matched_terms,
                "title": title,
                "url": url,
                "image_count": info.get("image_count", 0),
                "sample_images": info.get("sample_images", []),
            })
    matches.sort(key=lambda x: (x["matched_terms"], x["score"]), reverse=True)
    return matches


def _log_human_task(question: str) -> dict[str, Any]:
    tasks_payload = _load_json(TASKS_FILE, {"tasks": []})
    tasks = tasks_payload.get("tasks", []) if isinstance(tasks_payload, dict) else []
    entry = {
        "id": f"task_{len(tasks) + 1:04d}",
        "question": question,
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "answer": None,
    }
    tasks.append(entry)
    _save_json(TASKS_FILE, {"tasks": tasks})
    return entry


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
    if not PROGRESS_FILE.exists() or not q.strip() or limit <= 0:
        return {"query": q, "results": []}

    state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    terms = _tokenize(q)
    scored = _score_articles(terms, state.get("articles", {}))
    return {"query": q, "results": scored[:limit]}


@app.get("/search-images")
def search_images(q: str = "", limit: int = 5) -> dict:
    if not NOTES_FILE.exists() or not q.strip() or limit <= 0:
        return {"query": q, "results": []}

    notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    terms = _tokenize(q)
    matches = _score_image_notes(terms, notes)
    return {"query": q, "results": matches[:limit]}


@app.get("/search-all")
def search_all(q: str = "", limit: int = 5) -> dict:
    if not q.strip() or limit <= 0:
        return {"query": q, "text_results": [], "image_results": []}

    terms = _tokenize(q)
    text_results = []
    image_results = []

    if PROGRESS_FILE.exists():
        state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        text_results = _score_articles(terms, state.get("articles", {}))

    if NOTES_FILE.exists():
        notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        image_results = _score_image_notes(terms, notes)

    return {
        "query": q,
        "text_results": text_results[:limit],
        "image_results": image_results[:limit],
    }


@app.get("/ask")
def ask(q: str = "", limit: int = 3, min_score: int = 2) -> dict[str, Any]:
    question = q.strip()
    if not question:
        return {
            "question": q,
            "answered": False,
            "answer": "Please provide a question.",
            "citations": [],
            "human_task": None,
        }

    terms = _tokenize(question)
    needed_terms = _required_matched_terms(len(terms))
    articles = _load_json(PROGRESS_FILE, {"articles": {}}).get("articles", {})
    notes = _load_json(NOTES_FILE, {})

    text_matches = [
        item
        for item in _score_articles(terms, articles)
        if item["score"] >= min_score and item["matched_terms"] >= needed_terms
    ][: max(1, limit)]

    image_matches = [
        item
        for item in _score_image_notes(terms, notes)
        if item["score"] >= min_score and item["matched_terms"] >= needed_terms
    ][: max(1, limit)]

    if not text_matches and not image_matches:
        task = _log_human_task(question)
        return {
            "question": question,
            "answered": False,
            "answer": "I do not know the answer based on the current knowledge base. I have logged a task for a human expert.",
            "citations": [],
            "human_task": task,
        }

    citations = [
        {"title": item["title"], "url": item["url"], "score": item["score"]}
        for item in text_matches
        if item.get("url")
    ]
    summary_parts = [f"{item['title']}: {item['preview']}" for item in text_matches]
    if not summary_parts and image_matches:
        summary_parts = [f"{img['title']} ({img['image_count']} images)" for img in image_matches]

    return {
        "question": question,
        "answered": True,
        "answer": " | ".join(summary_parts),
        "citations": citations,
        "image_sources": image_matches,
        "human_task": None,
    }


@app.get("/human-tasks")
def list_human_tasks() -> dict[str, Any]:
    return _load_json(TASKS_FILE, {"tasks": []})


@app.post("/human-tasks/{task_id}/resolve")
def resolve_human_task(task_id: str, body: ResolveTaskRequest) -> dict[str, Any]:
    tasks_payload = _load_json(TASKS_FILE, {"tasks": []})
    tasks = tasks_payload.get("tasks", []) if isinstance(tasks_payload, dict) else []

    target = next((t for t in tasks if t.get("id") == task_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Human task not found")

    target["status"] = "resolved"
    target["answer"] = body.answer
    target["resolved_at"] = datetime.now(timezone.utc).isoformat()
    _save_json(TASKS_FILE, {"tasks": tasks})

    state = _load_json(PROGRESS_FILE, {"articles": {}})
    articles = state.get("articles", {}) if isinstance(state, dict) else {}
    doc_url = body.url or f"https://expert-note.local/tasks/{task_id}"
    doc_title = body.title or f"Expert Resolution: {target.get('question', task_id)}"
    articles[doc_url] = {
        "title": doc_title,
        "text": f"Question: {target.get('question', '')}\nAnswer: {body.answer}",
    }
    state["articles"] = articles
    _save_json(PROGRESS_FILE, state)

    return {"resolved_task": target, "added_article_url": doc_url}