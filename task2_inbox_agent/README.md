# Task 2: Inbox Agent

Triages incoming messages, extracts action items, queries the Task 1 Knowledge Brain API (`http://127.0.0.1:8001/ask`) for grounded answers and citations, and generates draft replies requiring human review when answers are missing.

## Run Triage
## Outputs
- `data/triage_drafts.json`: Structured classification, priority, extracted action items, Knowledge Brain citations/fallback status, and draft replies.
- Open questions are logged to the Task 1 human-in-the-loop queue (`GET /human-tasks`) without sending external messages automatically.
