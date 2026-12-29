# 012 — IndexNow: notify search engines after each deploy

> Status: **done**
> Branch: `moacyrricardo/spec-012-indexnow` · No Linear ticket.

## Context

After a deploy, Bing (and DuckDuckGo, which relies on Bing's index) only notice changed pages
when their crawlers come back. IndexNow (indexnow.org) lets a site tell Bing, Yandex, Seznam,
Naver and Yep which URLs changed, and one submission is shared among them all. It needs no
account: a key file served at the site root proves ownership. Google doesn't take part, so
Search Console stays the way to nudge Google.

## Decision

1. **Key:** a random 32-hex string committed as `INDEXNOW_KEY` in `build.py`. It's public by
   design, because the engines fetch it.
2. **Key file:** the build writes `dist/<key>.txt` containing only the key. It isn't in the
   sitemap.
3. **Payload:** `host`, `key`, `keyLocation` and **every sitemap URL**. The site is about 25
   URLs, so sending all of them is simpler and safer than diffing. The URL list comes from
   `sitemap_routes()`, which the sitemap also uses, so the two can't drift.
4. **Submission:** `python3 build.py --indexnow` POSTs once to `https://api.indexnow.org/indexnow`.
   `deploy.sh` runs it after the rsync. It is best effort: it checks first that the key file is
   live, and a failure only prints a warning, never fails the deploy.
5. **User-Agent:** requests send `iskeru-deploy/1.0 (+https://iskeru.com)`. Cloudflare's
   browser-integrity check rejects Python's default UA with 403, even for `llms.txt`.

## Owner steps

- After the first deploy, open Bing Webmaster Tools → IndexNow to confirm the URLs arrive.
  Importing the site from Google Search Console sets up the account in one step.

## Implementation notes

- Built as decided. Tests: `tests/test_indexnow.py`, which checks the key format, that the key
  file is served at the root with the exact key, and that the payload matches the sitemap. The
  tests make no network calls.
- A dry run before deploying correctly skipped with "key file not reachable … HTTP 404". That
  run first returned 403, which is how the Cloudflare UA block was found.
- Factoring out `sitemap_routes()` left `sitemap.xml` byte-identical.
