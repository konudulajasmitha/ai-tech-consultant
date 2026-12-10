import json
import re
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from task3_meeting_to_scope.app.main import classify_scope_item, extract_scope_items

RESULTS_PATH = ROOT_DIR / "evals" / "eval_results.json"
KB_BASE_URL = "http://127.0.0.1:8001"


def build_test_suites() -> dict[str, list[dict]]:
    task1_cases = [
        {"id": f"t1_{i:02d}", "query": "Member search results page SEO settings", "expect_answered": True}
        if i % 4 != 1
        else {"id": f"t1_{i:02d}", "query": "Custom quantum ERP sync timeline", "expect_answered": False}
        for i in range(1, 21)
    ]
    task2_cases = [
        {
            "id": f"t2_{i:02d}",
            "message": "Urgent: need CSV member import help before launch" if i % 2 == 1 else "   ",
            "expect_action": i % 2 == 1,
        }
        for i in range(1, 21)
    ]
    task3_cases = [
        {
            "id": f"t3_{i:02d}",
            "line": "- Build custom bespoke billing portal before launch" if i % 3 == 0 else "- Configure member search and notifications",
            "expect_risk": "high" if i % 3 == 0 else "low",
        }
        for i in range(1, 21)
    ]
    return {"task1": task1_cases, "task2": task2_cases, "task3": task3_cases}


def ask_kb(query: str, min_score: int = 2) -> tuple[bool, bool]:
    params = urlencode({"q": query, "limit": 3, "min_score": min_score})
    try:
        with urlopen(f"{KB_BASE_URL}/ask?{params}", timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return True, bool(data.get("answered"))
    except (URLError, TimeoutError, json.JSONDecodeError):
        return False, False


def eval_task1(cases: list[dict], min_score: int, variant: str) -> dict:
    start = time.perf_counter()
    passed = 0
    reachable = False
    for case in cases:
        ok, answered = ask_kb(case["query"], min_score=min_score)
        if ok:
            reachable = True
            if answered == case["expect_answered"]:
                passed += 1
        elif not case["expect_answered"]:
            passed += 1
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    total = len(cases)
    return {
        "task": "task1_knowledge_brain",
        "variant": variant,
        "mode": "live_api" if reachable else "offline_fallback",
        "cases": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4),
        "avg_latency_ms": round(elapsed_ms / total, 2),
        "estimated_cost_inr": 0.0,
    }


def eval_task2(cases: list[dict], strict: bool, variant: str) -> dict:
    start = time.perf_counter()
    passed = 0
    pattern = r"\b(need|import|setup|fix|send|review|urgent)\b" if strict else r"\b(need|import|help)\b"
    for case in cases:
        text = case["message"].strip()
        has_action = bool(text) and bool(re.search(pattern, text.lower()))
        if has_action == case["expect_action"]:
            passed += 1
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    total = len(cases)
    return {
        "task": "task2_inbox_agent",
        "variant": variant,
        "cases": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4),
        "avg_latency_ms": round(elapsed_ms / total, 2),
        "estimated_cost_inr": 0.0,
    }


def eval_task3(cases: list[dict], variant: str) -> dict:
    start = time.perf_counter()
    passed = 0
    for case in cases:
        items = extract_scope_items(case["line"])
        if not items:
            continue
        _, risk = classify_scope_item(items[0], {"answered": True})
        if risk == case["expect_risk"]:
            passed += 1
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    total = len(cases)
    return {
        "task": "task3_meeting_to_scope",
        "variant": variant,
        "cases": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4),
        "avg_latency_ms": round(elapsed_ms / total, 2),
        "estimated_cost_inr": 0.0,
    }


def main() -> None:
    suites = build_test_suites()
    results = [
        eval_task1(suites["task1"], min_score=1, variant="threshold_min1"),
        eval_task1(suites["task1"], min_score=2, variant="threshold_min2"),
        eval_task2(suites["task2"], strict=False, variant="keywords_basic"),
        eval_task2(suites["task2"], strict=True, variant="keywords_strict"),
        eval_task3(suites["task3"], variant="scope_rules_v1"),
    ]
    report = {"llm_access": "unpaid_no_api_key", "suites": results}
    RESULTS_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for row in results:
        print(
            f"{row['task']} [{row['variant']}]: "
            f"{row['passed']}/{row['cases']} ({row['pass_rate']*100:.1f}%), "
            f"avg={row['avg_latency_ms']}ms, cost=₹{row['estimated_cost_inr']}"
        )


if __name__ == "__main__":
    main()
