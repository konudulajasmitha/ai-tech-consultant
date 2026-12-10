import json
import re
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MEETING = BASE_DIR / "data" / "sample_meeting.txt"
DEFAULT_OUTPUT = BASE_DIR / "data" / "scope_plan.json"
KNOWLEDGE_BRAIN_URL = "http://127.0.0.1:8001"


def query_knowledge_brain(question: str, base_url: str = KNOWLEDGE_BRAIN_URL) -> dict:
    params = urlencode({"q": question, "limit": 3, "min_score": 2})
    url = f"{base_url}/ask?{params}"
    try:
        with urlopen(url, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "question": question,
            "answered": False,
            "answer": None,
            "citations": [],
            "image_sources": [],
            "human_task": None,
            "error": f"Knowledge Brain unavailable: {exc}",
        }


def extract_scope_items(transcript: str) -> list[str]:
    items = []
    for raw_line in transcript.splitlines():
        line = raw_line.strip()
        if not line or line.endswith(":"):
            continue
        cleaned = re.sub(r"^[-*•\d.)]+\s*", "", line).strip()
        if cleaned:
            items.append(cleaned)
    return items


def classify_scope_item(item: str, kb_result: dict) -> tuple[str, str]:
    lower = item.lower()
    if any(k in lower for k in ("custom ", "quantum", "bespoke", "unconfirmed")):
        risk = "high"
    elif any(k in lower for k in ("deadline", "by next week", "before launch", "urgent")):
        risk = "medium"
    else:
        risk = "low"

    status = "confirmed_in_kb" if kb_result.get("answered") else "needs_clarification"
    return status, risk


def run_scope_extraction(
    meeting_path: Path = DEFAULT_MEETING,
    output_path: Path = DEFAULT_OUTPUT,
    kb_url: str = KNOWLEDGE_BRAIN_URL,
) -> dict:
    transcript = meeting_path.read_text(encoding="utf-8-sig")
    raw_items = extract_scope_items(transcript)
    scope_items = []

    for idx, item in enumerate(raw_items, start=1):
        kb_result = query_knowledge_brain(item, base_url=kb_url)
        status, risk = classify_scope_item(item, kb_result)
        scope_items.append(
            {
                "id": f"scope_{idx:02d}",
                "requirement": item,
                "status": status,
                "risk": risk,
                "knowledge_brain": {
                    "answered": bool(kb_result.get("answered")),
                    "citations": kb_result.get("citations", []),
                    "human_task": kb_result.get("human_task"),
                    "error": kb_result.get("error"),
                },
            }
        )

    plan = {
        "source_file": str(meeting_path),
        "total_items": len(scope_items),
        "items": scope_items,
    }
    output_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    return plan


if __name__ == "__main__":
    result = run_scope_extraction()
    print(f"Extracted {result['total_items']} scope items -> {DEFAULT_OUTPUT}")
    for entry in result["items"]:
        print(
            f"- {entry['id']} [{entry['status']}/risk={entry['risk']}] "
            f"answered={entry['knowledge_brain']['answered']}"
        )
