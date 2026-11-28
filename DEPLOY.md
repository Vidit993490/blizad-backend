# Deploying the website builder

Three Render services come from `render.yaml` (New > Blueprint): `wb-api`, `wb-worker`, `wb-renderer`.

1. **Supabase**: create a project (staging first). Run `supabase/migrations/0000_preflight` (read-only check), then `0001`, `0002`, `0003` in order. Never run the `.down.sql` files. After 0001, set the `wb_renderer` password: `alter role wb_renderer password '...';`. Create a user in
   Authentication > Users; its id is `GUEST_OWNER_ID`. Create the `wb_renderer` DB role as described in the migrations.
2. **Cloudflare Turnstile**: create a widget for the Blizad domain. Secret key goes to `TURNSTILE_SECRET`, site key to the frontend.
3. **Render**: apply the blueprint and fill every `sync: false` value (see `api/.env.example`).
   - `ALLOWED_ORIGINS` = the Blizad site origin(s).
   - `APP_ORIGIN` (renderer) = the same Blizad origin. `PREVIEW_BASE_URL` = the `wb-renderer` public URL.
   - Use the Supabase **pooler** host for both database URLs.
4. **Frontend** (separate repo `blizad_frontend`, Vercel or any static host): set `VITE_BUILDER_API_URL` to the `wb-api` URL and
   `VITE_TURNSTILE_SITE_KEY` to the Turnstile site key, then build.
5. **Check**: `<api>/health`, `<renderer>/health`, then submit a brief on `/website-builder`. A job stuck on "render" means the
   renderer worker is not running.
6. Schedule `python tools/prune_guest.py 24 | node tools/prune_builds.mjs` every 24h (retention is not enforced until then).
