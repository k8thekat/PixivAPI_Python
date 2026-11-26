# Notes

Working notes on the API itself. Endpoint specifics live in `docs/endpoints/`.

## Where the endpoint list came from

Union of what four clients wrap, read from source rather than from their docs:
`upbit/pixivpy` (`aapi.py`), `alphasp/pixiv-api-client`, `MarkPoloChina/pixiv.ts`,
`akameco/pixiv-app-api`.

That is the **observed** surface, not the real one. The iOS app also drives notifications, live
streaming, browsing history, requests/commissions and Sketch — no client wraps any of it, so those
paths are unmapped. If more surface is ever needed, proxying the app is the only way to find it.

## Auth

- `client_id` / `client_secret` are compiled into the app, identical for everyone, not registered for.
- `X-Client-Hash` is `md5(X-Client-Time + static_salt)`. The salt came out of the binary and has not
  rotated in years. Integrity check, not a secret.
- `grant_type=password` is dead — captcha-gated. The initial refresh token has to come from a
  browser PKCE flow.
- Access token lives 3600s. `Base` refreshes on demand with 60s of leeway.

## Things that will bite

- `meta_single_page` vs `meta_pages` are mutually exclusive, and top-level `image_urls` has no
  `original` key. Single page → `meta_single_page.original_image_url`; multi page → iterate
  `meta_pages[].image_urls.original`.
- `i.pximg.net` needs `Referer: https://www.pixiv.net/`. Separate host, no bearer token.
- Deleted/restricted works are 200 + `visible: false`, not 404.
- `sort=popular_desc` silently degrades to date order without Premium. No error, no flag.
- Ugoira is a zip of frames plus a delay manifest. No video anywhere in the API.
- `AuthUser.id` is a **string**; every other `id` in the API is an int.
- Tag search is Japanese-first. English `partial_match_for_tags` under-returns badly.

## Version drift

Pixiv adds a version and leaves the old one live and half-working:

- Illust comments: `v1` and `v3` both answer, `v2` never existed.
- Novel comments: `v1`, `v2` and `v3` all answer.
- Bookmarks: `add` is `v2`, `delete` is `v1`, on both illust and novel.
- Novel series: `v1` omits the first/latest novel blocks that `v2` includes.

Per-endpoint notes in `docs/endpoints/` record which version the current app calls.

## Blocked regions

`pixivpy` ships a `ByPassSniApi` that resolves `app-api.secure.pixiv.net` over DoH and pins the
`Host` header, for regions where Pixiv is DNS/SNI-blocked. Not implemented here — noted in case it
is ever needed.
