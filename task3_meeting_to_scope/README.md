# Task 3: Meeting-to-Scope

Extracts candidate scope requirements from meeting notes or transcripts, checks each item against the Task 1 Knowledge Brain API (`http://127.0.0.1:8001/ask`), and assigns confirmation status and risk levels.

## Run Scope Extraction
## Outputs
- `data/scope_plan.json`: Structured list of extracted scope items (`confirmed_in_kb` vs. `needs_clarification`), risk ratings, and Knowledge Brain citations or human-task fallbacks.
