"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().lower(),
            j["title"].strip().lower(),
            normalize_city(j["city"]).strip().lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean(jobs, fresher_only):
    """Cleaned, city-normalised rows: fresher feed or the whole deduped feed."""
    if fresher_only:
        return fresher_feed(jobs)
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the feed and return it newest first.

    city: any spelling/alias, case-insensitive ("pune", "PUNE", "Bangalore").
    role_contains: case-insensitive substring of the title ("analyst").
    fresher_only: keep only posts accepting 0-1 years (default True).
    """
    rows = _clean(jobs, fresher_only)
    if city and city.strip():
        want = normalize_city(city)
        rows = [j for j in rows if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        rows = [j for j in rows if needle in j["title"].lower()]
    return sorted(rows, key=lambda j: (j["posted_on"], j["id"]), reverse=True)

def fresher_feed(jobs):
    freshers = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(freshers)]
