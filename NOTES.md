# NOTES
- `normalize_city` lowercases before the alias lookup, so `bangalore`, `Bangalore` and `PUNE` map to one canonical city (7 cities out of 12 raw spellings).
- `min_years` takes `min()` of the numbers, not the last: `"0-2 yrs"` is 0, not 2. That alone restores the 64 fresher-accepting rows the old code dropped.
- `dedupe` keys on stripped, lowercased company + title + normalized city, so `Data Analyst`/`DATA ANALYST` and `Pune`/`pune` collapse.
- `fresher_feed` filters by `is_fresher` **before** dedupe, so a senior twin listed first can no longer delete the fresher row (10 groups were affected).
- `search(jobs, city=None, role_contains=None, fresher_only=True)` reuses that same path; city is normalized, `q` is a case-insensitive title substring, output is newest first.
- `app.py` is stdlib-only: `GET /jobs?city=&q=&fresher_only=` returns `{jobs, count}`, plus `GET /health`. Filtering is server-side only.
- `index.html` fetches `http://127.0.0.1:8000/jobs` and never filters locally; 12 cards per page, Load more appends the next 12.
- "View role" opens `job.url` in a new tab (`target="_blank" rel="noopener noreferrer"`) and is omitted entirely when the record has no `http(s)` URL.
- Feed is 176 rows from 325 raw records; `python -m pytest -q` → 3 passed.
