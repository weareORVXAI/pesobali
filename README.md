# pesobali.com

Static site for PESO, Bingin, Uluwatu. Files in `public/` are served by the Cloudflare Worker `peso-coming-soon`.

## Guestlist (Dec 2026)
- `/guestlist` public sign-up form (noindex). `?p=<promoter>` preselects, `?d=YYYY-MM-DD` preselects the night.
- `/door` live door list for hostesses (noindex). Opened with the private door link (`/door#k=...`); the key is stored hashed in D1 `config.door_key_sha256`, never in this repo.
- Worker `src/index.js` handles `/api/guestlist` and `/api/door/*`; data lives in D1 `peso-guestlist`.
- Promoters are listed in `src/index.js`, `public/guestlist.html` and `public/door.html`. Change all three to add one.
