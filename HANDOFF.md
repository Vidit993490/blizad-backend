# Website Builder: status and handoff

Last verified: 2026-11-23, on the developer laptop, against the **staging** Supabase project.

## What it is
A public tool at `/website-builder` on the Blizad site. A visitor types a short brief (up to 800 characters), watches five loading stages
(intake, plan, copy, review, render), then sees their generated **single-page** site in an iframe on the Blizad page.
There are no screenshots or screen recordings of generated sites anywhere in the product. Image slots show pre-downloaded stock photos,
each with a small "just example image" note.

## Run it locally (5 processes, all needed)
| # | Process | Folder | Command | Port |
|---|---|---|---|---|
| 1 | Blizad site | `blizad` | `npm run dev` | 5173 |
| 2 | API | `website-builder/api` | `.venv\Scripts\python -m uvicorn app.main:app --port 8000` | 8000 |
| 3 | Python worker (AI stages: intake to review) | `website-builder/api` | `.venv\Scripts\python worker.py` | none |
| 4 | Renderer preview server | `website-builder/renderer` | `node --env-file=.env.local server.js` | 8787 |
| 5 | **Renderer worker** (builds the site) | `website-builder/renderer` | `node --env-file=.env.local worker.js` | none |

`website-builder/dev-local.ps1` opens all five in separate windows.

**Symptom of a missing process 5:** the job reaches "render" and sits there. The page shows a calm "builder is busy" note after 60s.
Start the renderer worker and the job completes on its own.

## Health check (30 seconds)
- `http://localhost:5173/website-builder` returns 200
- `http://localhost:8000/health` returns 200
- `http://localhost:8787/health` returns 200
- Workers have no port. Check that `worker.py` and `node worker.js` appear in the process list.
- Real test: POST `/v1/guest/generations` with `{"request": "...", "turnstile_token": "XXXX.DUMMY.TOKEN.XXXX"}`, then poll
  `GET /v1/guest/jobs/{job_id}` until `succeeded`, then open `preview_url`. (The dummy token works only with the Cloudflare test keys.)
- Result on 2026-11-23: bakery brief succeeded and the preview returned 200. It takes about 60 to 90 seconds in total.

## Architecture
- **Blizad site**: Vite + React SSG. Files: `src/pages/WebsiteBuilder.tsx`, `src/lib/{builder,useGeneration}.ts`, `src/components/Turnstile.tsx`,
  copy in `src/content/websiteBuilder.ts`. The description text must never reach `track()`.
- **API**: FastAPI + asyncpg (pooler, `statement_cache_size=0`). Guest endpoints in `app/routers/guest.py`:
  `POST /v1/guest/generations`, `GET /v1/guest/jobs/{id}`, `POST /v1/guest/generations/{id}/restyle`.
  Turnstile check, then a per-IP daily cap and a global daily cap. IPs are stored only as HMAC hashes.
  The API returns 503 until `GUEST_OWNER_ID`, `GUEST_IP_SALT` and `TURNSTILE_SECRET` are set.
- **Python worker**: runs the AI pipeline through OpenRouter (`openai/gpt-4.1`). Stages go intake, plan, copy, review, then the job is handed to the renderer.
- **Renderer**: Node. The worker connects as DB role `wb_renderer` and runs a Vite build per site. The preview server serves with a strict CSP,
  `frame-ancestors APP_ORIGIN` and `X-Robots-Tag: noindex`. Median build is about 1.2s.
- **Database**: Supabase Postgres. Migrations in `supabase/migrations/`: `0001_init`, `0002_guest_usage`, `0003_refund_on_failure`. RLS is on.
- **Preview iframe**: `sandbox="allow-scripts allow-same-origin"`. The preview origin must list the Blizad origin in `APP_ORIGIN`.

## Decisions made
- Guests allowed, protected by Turnstile plus per-IP and global daily caps.
- Single main page only (multi-page was dropped).
- **Quota refund on every failure**: DB trigger `wb_jobs_refund_on_failure` (migration 0003) refunds the global and the IP slot exactly once,
  for the project's creation day, never below zero. Python no longer refunds. Proven live on staging.
- **Maps = option B**: the preview CSP stays strict. The contact section shows the address and an "Open in Google Maps" link instead of an iframe.
- **Stock photos**: 56 Pexels images (Pexels License, free for commercial use, no attribution required) in `renderer/stock/`, 17 dark, 25 light,
  14 any, about 6 MB, all under 250 KB. Sources and tags are in `stock/manifest.json`. None show readable brands or identifiable faces.
  - Matching rule (`render/stock.js`): at least 2 distinct root words matched, at least 1 specific word, evidence at least 0.6 x ln(library size).
    A wrong photo is worse than a gradient, so unmatched slots stay gradients.
  - **Fill-everything pass (2026-11-23):** after the confident pass, every slot still empty gets the closest image, repeating the least-used ones (`REPEAT_PENALTY`); coverage on the 10 real sample briefs is 122 of 122 slots. Avatars and slots with a src are never touched. Pass `fillAll:false` to `injectImages` for strict-only. Restart the renderer worker after changing `stock.js`.
  - Tools: `tools/{fetch_stock_candidates,optimize_stock,check_stock,stock_coverage}.mjs`. Run `node tools/check_stock.mjs` after changing the library.

- **Smooth scroll is compulsory (2026-11-23):** every generated site starts Lenis from `renderer/src/runtime/smoothScroll.ts`, imported in the entry template in `render/page.js`. A test in `test/stock.test.js` fails if the entry stops calling it. Visitors with "reduce motion" set keep native scrolling (accessibility). `window.__lenis` exposes the instance. Restart the renderer worker after changing `page.js`.

## Test status (2026-11-23)
- API: 466 pytest passed, ruff and mypy clean.
- Renderer: 41 tests passed. `check_stock` OK.
- Blizad: `npm run scan` 0 findings.

## Local-only settings (change before any deploy)
- `api/.env`: `GUEST_DAILY_PER_IP=30` is for testing. **Set it to 3 for real.**
- Turnstile uses Cloudflare **test keys**. Real site and secret keys are needed (`VITE_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET`).
- `api/.env` holds secrets and is gitignored. The DB password is URL-encoded (`@` becomes `%40`). `renderer/.env.local` holds the `wb_renderer` URL and is gitignored.
- The DB host must be the **pooler** (the direct host is IPv6 only and fails on this laptop).
- OpenRouter needs credit. A 402 shows as "Our AI provider is busy right now".

## Not done yet (needs a decision)
1. **Deploy**: `render.yaml` renderer service, production domain, CORS and `APP_ORIGIN`, real Turnstile keys.
2. **Cleanup job**: schedule `python tools/prune_guest.py 24 | node tools/prune_builds.mjs` every 24h. Retention is not enforced until this runs.
   `Privacy.tsx` carries a "Retention not yet enforced" tag until then.
3. **Legal review** of the Privacy text for the builder.
4. Python copy QA should flag `*em*` markup outside headlines.
5. Optional: more stock coverage (yoga, more people-free subjects).
6. Components key some lists by `href`, which gives duplicate-key warnings.

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| "We could not reach the builder" | API down, or `VITE_BUILDER_API_URL` is wrong | Start the API, check `.env` in `blizad` |
| Stuck at the last step (render) | Renderer worker not running | Start process 5 |
| "AI provider is busy" | OpenRouter credit gone or rate limit | Add credit, retry |
| `getaddrinfo failed` in the API | Using the direct DB host | Use the pooler URL |
| Preview blank in the iframe | `APP_ORIGIN` does not include the site origin | Fix the renderer env |
| Failed build still used a slot | Should not happen: the trigger refunds | Check migration 0003 is applied |
