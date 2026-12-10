# AI Development Log (`AI_LOG.md`)

## 5 Most Useful Prompts

1. **Combined pipeline runner:** Requested a single entry script (`run_pipeline.py`) that verifies Task 1 health on `127.0.0.1:8001` before running Task 2 triage and Task 3 scope extraction.
2. **Baseline evaluation harness:** Asked for a script (`evals/run_evals.py`) covering at least 20 test cases per task with latency, pass rate, and INR cost output saved to JSON.
3. **Honest unpaid-tier comparison:** Adapted the evaluation runner to compare retrieval score thresholds and keyword rule variants at `₹0.0` cost when no paid API key was available.
4. **Concise `README.md`:** Requested a short overview explaining Task 1–3 responsibilities, one-command execution, and unpaid-tier limitations.
5. **Failure & fallback review:** Asked how to surface offline/unknown-query fallbacks and human-review logging clearly without hiding limitations.

## One Rejected AI Suggestion and Why

* **Rejected suggestion:** Generating simulated or placeholder LLM accuracy, latency, and rupee cost numbers when no API key/credits were available.
* **Why it was rejected:** Fabricated benchmark numbers violate honesty rules and hide real system limitations. Instead, the harness records `₹0.0` local runs and explicitly notes the lack of paid API credits.
