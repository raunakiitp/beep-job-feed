# beep-job-feed (job-feed-starter)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed of 176 rows.

- Tests: `pip install pytest && pytest -q` (3 passed).
- API: `python app.py` -> `http://127.0.0.1:8000/jobs` (plus `/health`).
- Page: `python -m http.server 5500` -> `http://localhost:5500/index.html`.

See `ISSUE.md` for the task and `NOTES.md` for what changed.
