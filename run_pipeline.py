import json
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from task2_inbox_agent.app.main import run_triage
from task3_meeting_to_scope.app.main import run_scope_extraction

HEALTH_URL = "http://127.0.0.1:8001/health"


def check_knowledge_brain(url: str = HEALTH_URL) -> dict:
    with urlopen(url, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    try:
        health = check_knowledge_brain()
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Knowledge Brain check failed ({HEALTH_URL}): {exc}")
        return 1

    print(f"Knowledge Brain status: {health}")
    triage_results = run_triage()
    print(f"Task 2 complete: {len(triage_results)} messages triaged")

    scope_plan = run_scope_extraction()
    print(f"Task 3 complete: {scope_plan['total_items']} scope items extracted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
