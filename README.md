# AI Tech Consultant Toolkit

Python toolkit connecting a Knowledge Brain API (**Task 1**) with an Inbox Triage Agent (**Task 2**) and a Meeting-to-Scope extractor (**Task 3**).

## What It Does

* **Task 1 (`task1_knowledge_brain/`):** FastAPI service on `http://127.0.0.1:8001` (`/health`, `/ask`, `/human-tasks`) with article indexing/sync and human-review task logging.
* **Task 2 (`task2_inbox_agent/`):** Reads `data/sample_inbox.json`, extracts action items, queries Task 1 `/ask`, writes drafts to `data/triage_drafts.json`, and logs unanswered items to `data/task1/human_tasks.json`.
* **Task 3 (`task3_meeting_to_scope/`):** Extracts scope items from `data/sample_meeting.txt`, checks Task 1 `/ask`, writes `data/scope_plan.json`, and logs unresolved/high-risk items to `data/task1/human_tasks.json`.
* **Pipeline & Evals (`run_pipeline.py`, `evals/run_evals.py`):** Runs Task 1 health check plus Tasks 2 and 3 in one command, and evaluates 20 test cases per task (`₹0.0` local cost).

## How to Run

1. Start Task 1 FastAPI on `127.0.0.1:8001` in your `(.venv)` environment.
2. Run the pipeline from the repo root:

```powershell
python run_pipeline.py
Run evaluations with:

PowerShell
python evals\run_evals.py
Limitations
Only unpaid access without API credits was available, so Tasks 2 and 3 use local retrieval/rule logic (₹0.0 cost) rather than paid LLM calls; unseen phrasing in hidden tests is a known limitation.
