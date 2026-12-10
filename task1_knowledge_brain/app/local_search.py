import json
import sys
from pathlib import Path

PROGRESS_FILE = Path(__file__).resolve().parents[2] / "data" / "task1" / "downloaded_articles.json"


def search_articles(query: str, limit: int = 5) -> None:
    if not PROGRESS_FILE.exists():
        print("No downloaded_articles.json found.")
        return

    state = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    terms = [t.lower() for t in query.strip().split() if t.strip()]
    matches: list[tuple[int, str, str, str]] = []

    for url, art in state.get("articles", {}).items():
        title = art.get("title", "")
        text = art.get("text", "")
        haystack = f"{title}\n{text}".lower()
        score = sum(haystack.count(term) for term in terms)
        if score > 0:
            snippet = " ".join(text.splitlines()[:4])[:220]
            matches.append((score, title, url, snippet))

    matches.sort(key=lambda item: item[0], reverse=True)
    print(f"Found {len(matches)} matching articles for '{query}':")
    for score, title, url, snippet in matches[:limit]:
        print(f"- [{score}] {title}\n  URL: {url}\n  Preview: {snippet}")


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "email"
    search_articles(q)
