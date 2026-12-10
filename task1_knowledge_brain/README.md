# Task 1: Knowledge Brain API

FastAPI HTTP service exposing the Task 1 knowledge base for downstream modules (such as Task 2 Inbox Agent and Task 3 Meeting-to-Scope).

## Run the Server

## Incremental Sync

## Endpoints (`http://127.0.0.1:8001`)

- `GET /health` — Returns `{"status": "ok"}`.
- `GET /stats` — Returns `downloaded_articles` and `articles_with_images` counts.
- `GET /search?q=...&limit=5` — Whole-word search over downloaded articles.
- `GET /search-images?q=...&limit=5` — Search over image notes (`title` and `url`).
- `GET /search-all?q=...&limit=5` — Combined `text_results` and `image_results`.
- `GET /ask?q=...&limit=3&min_score=2` — Returns `answered`, `answer`, `citations`, `image_sources`, or logs an open task in `human_tasks.json` when no match meets score and term-coverage thresholds.
- `GET /human-tasks` — Lists logged human tasks and their status (`open` or `resolved`).
- `POST /human-tasks/{task_id}/resolve` — Body: `{"answer": "...", "title": null, "url": null}`. Marks the task `resolved` and appends the Q&A entry to `downloaded_articles.json`.
