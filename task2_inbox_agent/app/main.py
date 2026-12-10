import json
import re
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_INBOX = BASE_DIR / "data" / "sample_inbox.json"
DEFAULT_OUTPUT = BASE_DIR / "data" / "triage_drafts.json"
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


def classify_message(subject: str, body: str) -> tuple[str, str]:
    text = f"{subject} {body}".lower()
    urgent_terms = ("urgent", "asap", "tomorrow", "immediately", "blocker", "critical")
    priority = "high" if any(re.search(rf"\b{w}\b", text) for w in urgent_terms) else "normal"

    if any(k in text for k in ("please check", "can you", "confirm", "review", "update", "send")):
        category = "action_required"
    elif "?" in body:
        category = "question"
    else:
        category = "informational"

    return category, priority


def extract_action_items(body: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", body.strip())
    items = []
    action_starters = ("please ", "check ", "confirm ", "review ", "add ", "update ", "send ", "verify ")
    for part in parts:
        clean = part.strip(" -•\t")
        if not clean:
            continue
        lower = clean.lower()
        if "?" in clean or lower.startswith(action_starters) or " can we " in f" {lower} ":
            items.append(clean)
    return items or [body.strip()]


def build_draft_reply(sender: str, subject: str, kb_result: dict) -> dict:
    first_name = sender.split("@")[0].split(".")[0].capitalize()
    if kb_result.get("answered"):
        citations = kb_result.get("citations", [])
        top_source = citations[0]["url"] if citations else "Knowledge Brain"
        body = (
            f"Hi {first_name},\n\n"
            f"Based on our knowledge base, here is what I found regarding \"{subject}\":\n"
            f"{kb_result.get('answer')}\n\n"
            f"Reference: {top_source}\n\n"
            f"Best,\nInbox Agent (Draft for Review)"
        )
        return {
            "status": "draft_ready",
            "requires_human_review": False,
            "body": body,
        }

    human_task = kb_result.get("human_task")
    task_id = human_task.get("id") if isinstance(human_task, dict) else "pending_review"
    body = (
        f"Hi {first_name},\n\n"
        f"Thanks for reaching out about \"{subject}\". I am checking this item with our team "
        f"and will follow up once confirmed.\n\n"
        f"Best,\nInbox Agent (Draft for Review)"
    )
    return {
        "status": "needs_human_review",
        "requires_human_review": True,
        "human_task_id": task_id,
        "body": body,
    }


def run_triage(
    inbox_path: Path = DEFAULT_INBOX,
    output_path: Path = DEFAULT_OUTPUT,
    kb_url: str = KNOWLEDGE_BRAIN_URL,
) -> list[dict]:
    messages = json.loads(inbox_path.read_text(encoding="utf-8-sig"))
    results = []

    for msg in messages:
        subject = msg.get("subject", "")
        body = msg.get("body", "")
        category, priority = classify_message(subject, body)
        action_items = extract_action_items(body)
        question = f"{subject}. {body}".strip()
        kb_result = query_knowledge_brain(question, base_url=kb_url)
        draft = build_draft_reply(msg.get("sender", "there"), subject, kb_result)

        results.append(
            {
                "message_id": msg.get("id"),
                "sender": msg.get("sender"),
                "subject": subject,
                "category": category,
                "priority": priority,
                "action_items": action_items,
                "knowledge_brain": {
                    "answered": bool(kb_result.get("answered")),
                    "citations": kb_result.get("citations", []),
                    "human_task": kb_result.get("human_task"),
                    "error": kb_result.get("error"),
                },
                "draft": draft,
            }
        )

    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    output = run_triage()
    print(f"Triaged {len(output)} messages -> {DEFAULT_OUTPUT}")
    for item in output:
        print(
            f"- {item['message_id']} [{item['priority']}/{item['category']}] "
            f"answered={item['knowledge_brain']['answered']} draft_status={item['draft']['status']}"
        )

