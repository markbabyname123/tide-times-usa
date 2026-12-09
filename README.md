# Tide Times USA

Live: https://tide-times-usa.pages.dev

Owned by Daniel Vahab. Free, no registration, no paid APIs.

How it updates: `.github/workflows/refresh.yml` rebuilds the site from free public data on a schedule and publishes it as the release asset `current/site.zip`. `markbabyname123/civic-sites` > `.github/workflows/daily-data-sites-deploy.yml` (which holds the Cloudflare token) deploys that snapshot to the Cloudflare Pages project `tide-times-usa` every day. No secrets live in this repo.

## Generator notes

# Tide tables (NOAA CO-OPS API)
Run: `python build.py`. `MAX_STATIONS=20 python build.py` for a quick test. Runs ~3,000 API calls (8 parallel); the workflow rebuilds daily.
Untested vs live API. If station JSON fields differ, edit `stations()` / `build()`. Consider also adding: next-7-day chart, nearby stations, sunrise/sunset.

