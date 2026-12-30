# Notes

Working notes on the API itself. Endpoint specifics live in `docs/endpoints/`.

## Package layout

Rebuilt fresh on 2026-11-26, with only what the Kuma_Kuma Pixiv cog needs.

- `pixivapi/pixiv.py` - `Pixiv(Base)`, with `user_detail`, `user_illusts`, `illust_detail` and `download`.
- `pixivapi/base.py` - the session, `login()`, `request()`, and `_send()` for the request gap and the rate limit retry.
- `pixivapi/modules.py` - `APIParams`, `AuthToken` and the iOS client constants.
- `pixivapi/_types.py`, `pixivapi/_enums.py` - only the TypedDicts and enums the methods above use.
- `pixivapi/errors.py` - `PixivAPIError` and its subclasses, each logs itself when raised.
- `.archive/pixivapi_original/` - the original package, unchanged. Ruff, pyright, vulture and the build all skip it.
  Its `_types.py` and `_enums.py` cover the whole of `docs/endpoints/`, so a new method ports what it needs from there.

## Requests

- **The gap.** Two requests start at least `request_delay` seconds apart, 1.0 by default or `REQUEST_DELAY` in the
  `.ini`. A lock holds the wait, so requests sent together still queue. It covers the token grant and `i.pximg.net`
  too.
- **Rate limit.** A 429, or a 403 with "Rate Limit" in the body, waits once and retries.
    - The wait is `Retry-After` in seconds, else 30 seconds, and never more than 300.
    - A second rate limit is raised as `PixivAPINetworkError` with its status.
    - The 403 form comes from pixivpy users' reports. It hasn't been seen in a capture here.
- **Token refused.** A 401, or a 400 with `invalid_grant` in the body, logs in again and retries once.
    - The 400 form is what pixivpy users report for an expired access token. Neither is seen live yet.
- **Retries reuse their headers.** So `X-Client-Time` can be up to 5 minutes old on a retry after a rate limit. Unknown
  if Pixiv checks how old it is.
- **No response.** A dropped connection or a timeout is raised as `PixivAPINetworkError` with `status` set to `None`.

## Testing

- `uv run pytest` runs `tests/test_requests.py` against a scripted `aiohttp` server on 127.0.0.1. Nothing reaches Pixiv.
- `python local.py -local` is the live check. It needs `.local.ini`, and saves each response to `.responses/`. That
  folder is git ignored, since a capture holds the account's own data.
    - It reads user 11, Pixiv's own account. That account posts no R-18 work, so it can't show R-18 visibility.
- `docs/requirements.txt` pins Sphinx below 9, as `enum_tools` fails to import on Sphinx 9.

## Where the endpoint list came from

Union of what four clients wrap, read from source rather than from their docs:
`upbit/pixivpy` (`aapi.py`), `alphasp/pixiv-api-client`, `MarkPoloChina/pixiv.ts`,
`akameco/pixiv-app-api`.

That is the **observed** surface, not the real one. The iOS app also drives notifications, live
streaming, browsing history, requests/commissions and Sketch. No client wraps any of it, so those
paths are unmapped. If more surface is ever needed, proxying the app is the only way to find it.

## Auth

- `client_id` / `client_secret` are compiled into the app, identical for everyone, not registered for.
- `X-Client-Hash` is `md5(X-Client-Time + static_salt)`. The salt came out of the binary and has not
  rotated in years. Integrity check, not a secret.
- `grant_type=password` is dead, it's captcha-gated. The initial refresh token has to come from a
  browser PKCE flow.
- Access token lives 3600s. `Base` refreshes on demand with 60s of leeway.
- A grant can give back the same refresh token it was sent, as it did on 2026-11-27 (TODO #1.7a).
- `token_path` (`TOKEN_FILE` in the `.ini`) keeps a new refresh token in its own JSON file, mode 600.
    - It holds the sha256 of the token the client started with. A different token in the `.ini` means a new browser
      login, and the file is ignored until the next save.
    - Written to `<name>.tmp` first, then moved over the file.

## Things that will bite

- `meta_single_page` vs `meta_pages` are mutually exclusive, and top-level `image_urls` has no
  `original` key. Single page → `meta_single_page.original_image_url`; multi page → iterate
  `meta_pages[].image_urls.original`.
- `i.pximg.net` needs `Referer: https://www.pixiv.net/`. Separate host, no bearer token.
- Deleted/restricted works are 200 + `visible: false`, not 404.
- `v1/user/illusts` with no works sends a placeholder `user`, with `id` 0 and an empty `name`.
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
`Host` header, for regions where Pixiv is DNS/SNI-blocked. Not implemented here, noted in case it
is ever needed.
