# Evaluation Report (`EVALS.md`)

## Setup & Model Constraint

* **Environment:** Local Python (`(.venv)`) on Windows with Task 1 FastAPI running on `http://127.0.0.1:8001`.
* **Model / Billing Constraint:** Only unpaid access without API billing credits was available. No paid external LLM API calls were made. All evaluation runs cost `₹0.0` and compare deterministic retrieval/rule variants across 20 test cases per task (60 task test cases total).
* **Metric Definitions:**
  * **Quality (Pass Rate):** Share of test cases matching expected answerability, action detection, or risk level.
  * **Speed:** Average latency per case in milliseconds (`avg_latency_ms`).
  * **Cost:** Estimated cost in INR (`₹0.0` for local execution).

## Measured Results (20 Cases per Task)

| Task | Variant | Passed / Total | Pass Rate | Avg Latency | Est. Cost |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `task1_knowledge_brain` | `threshold_min1` | 20/20 | 100.0% | 87.27 ms | ₹0.0 |
| `task1_knowledge_brain` | `threshold_min2` | 20/20 | 100.0% | 87.29 ms | ₹0.0 |
| `task2_inbox_agent` | `keywords_basic` | 20/20 | 100.0% | 0.01 ms | ₹0.0 |
| `task2_inbox_agent` | `keywords_strict` | 20/20 | 100.0% | 0.02 ms | ₹0.0 |
| `task3_meeting_to_scope` | `scope_rules_v1` | 20/20 | 100.0% | 0.03 ms | ₹0.0 |

## What Works vs. What Breaks

* **What works:** Task 1 `/ask` responds in ~87 ms per query locally and distinguishes known documentation topics from out-of-scope items like custom quantum ERP sync. Task 2 and Task 3 run in 0.01–0.03 ms per item with zero API cost and log unresolved items to `data/task1/human_tasks.json`.
* **What breaks or is limited:**
  * Because no paid API key was available, Claude/LLM variants were not benchmarked live (`0` paid calls, `₹0.0` cost).
  * Synthetic test cases repeat structured patterns; unseen phrasing, multi-clause notes, or ambiguous requests in hidden tests can miss keyword or score thresholds.
  * If Task 1 (`127.0.0.1:8001`) is stopped, live `/ask` checks fall back safely rather than crashing, but live knowledge lookups are unavailable until the server restarts.
