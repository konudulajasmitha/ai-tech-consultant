# Design Document (`DESIGN.md`)

## 1. Problem in Plain Words

Consulting and client-delivery teams lose time across three repetitive loops: answering recurring product/process questions from scattered notes, triaging incoming client messages into actionable next steps, and turning messy meeting notes into a scoped plan with clear risks.

This toolkit connects a central knowledge service (**Task 1**) with an inbox triage runner (**Task 2**) and a meeting-to-scope extractor (**Task 3**), routing unanswered or risky items to a human-review log (`data/task1/human_tasks.json`) instead of guessing silently.

## 2. Architecture Diagram (How the Three Tasks Connect)

```text
+---------------------------------------------------------------+
|                    run_pipeline.py (Root)                     |
|  1. Checks GET [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health)                   |
|  2. Runs Task 2 triage          3. Runs Task 3 scope plan     |
+-------------------------------+-------------------------------+
                                |
          +---------------------+---------------------+
          |                                           |
          v                                           v
+-------------------+                       +-------------------+
| Task 2: Inbox     |                       | Task 3: Meeting   |
| Triage Agent      |                       | to Scope          |
| (sample_inbox.json|                       | (sample_meeting.txt|
+---------+---------+                       +---------+---------+
          |                                           |
          | GET /ask?q=...                            | GET /ask?q=...
          +---------------------+---------------------+
                                |
                                v
               +---------------------------------+
               | Task 1: Knowledge Brain (8001)  |
               | /health | /ask | /human-tasks   |
               +----------------+----------------+
                                |
                                v
               +---------------------------------+
               | data/task1/human_tasks.json     |
               | (Unanswered / High-Risk Queue)  |
               +---------------------------------+
3. Features Chosen and Why
Central /ask endpoint on Task 1 (127.0.0.1:8001): Gives both Task 2 and Task 3 one source of truth for grounded answers rather than duplicating article lookup logic across scripts.

Explicit human-review queue (data/task1/human_tasks.json): Captures unknown questions and risky scope items so a human reviews them rather than shipping unverified assumptions.

Single-command runner (run_pipeline.py): Verifies service health before running Tasks 2 and 3, avoiding partial runs against a stopped server.

Local 20-case-per-task evaluation runner (evals/run_evals.py): Measures pass rate, latency, and ₹0.0 cost without paid LLM calls.

4. Features Dropped and Why
Paid external LLM calls (including live Claude model routing): Only unpaid access without API billing credits was available. Skipping paid API calls was chosen over faking credentials or synthetic benchmark numbers.

Autonomous outbound actions (sending emails or mutating production tickets): Client messages and scope commitments need human review first to prevent wrong promises.

Heavy external infrastructure (vector databases, message brokers, containers): Unnecessary complexity for a 4-day local capstone and adds demo failure points.

5. Model Choices & Unpaid-Access Trade-Offs
Current choice: Local retrieval scoring in Task 1 and rule/keyword logic in Tasks 2 and 3, at ₹0.0 cost and 0.01–87.29 ms average latency per eval case.

Trade-off: Zero cost and fast local execution, but weaker semantic generalization on unseen phrasing in hidden test cases. If paid Claude API credits were available, Claude would serve as the structured extraction/synthesis layer behind schema validation and human fallbacks.

6. What Breaks & Failure Modes
Task 1 server stopped (127.0.0.1:8001 unreachable): run_pipeline.py exits with status 1 after reporting the health check error; eval checks fall back safely without crashing.

Unseen phrasing, empty lines, or ambiguous inputs: Keyword rules or score thresholds may miss non-obvious wording or yield low-signal matches.

Unresolved entries in human_tasks.json: Items stay queued for human resolution until reviewed.

7. What We Would Build Next
Add a reversible feedback step that applies resolved human_tasks.json items to future lookups/classifications and can undo them cleanly.

Add unit tests covering empty inputs, malformed records, and offline endpoints.

Wire a structured Claude client once API credits are available while keeping schema checks, retries, and human fallback in place.
