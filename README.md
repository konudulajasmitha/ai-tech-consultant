# AI Tech Consultant Toolkit

An end-to-end toolkit combining a central Knowledge Brain API with an Inbox Triage Agent and a Meeting-to-Scope extractor.

## Architecture

- **`task1_knowledge_brain/`**: FastAPI service (`http://127.0.0.1:8001`) indexing documentation, serving `/health` and `/ask`, running incremental syncs, and tracking open/resolved `/human-tasks`.
- **`task2_inbox_agent/`**: Reads incoming messages (`data/sample_inbox.json`), classifies priority/category, extracts action items, queries Task 1 `/ask`, and writes draft replies to `data/triage_drafts.json` (flagging unresolved items for human review).
- **`task3_meeting_to_scope/`**: Extracts scope items from meeting notes (`data/sample_meeting.txt`), checks items against Task 1 `/ask`, and writes confirmation status and risk ratings to `data/scope_plan.json`.

## Running the System

1. Start the Knowledge Brain server on port `8001` (Task 1).
2. Run Task 2 and Task 3 via the combined runner:
