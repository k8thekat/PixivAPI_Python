# Pixiv app API — endpoint reference

Host: `https://app-api.pixiv.net` · Auth host: `https://oauth.secure.pixiv.net`

Pixiv publishes no API documentation. Everything here was read off the community clients listed at
the bottom, so treat it as *observed behaviour*, not a contract. Pixiv changes it without notice.

## Index

| File | Paths | Covers |
|---|---|---|
| [Auth.md](Auth.md) | 3 | Token grant, required headers, account state |
| [User.md](User.md) | 19 | Profiles, works, bookmarks, follows, mutes |
| [Illust.md](Illust.md) | 16 | Detail, feeds, rankings, comments, bookmarks |
| [Manga.md](Manga.md) | 2 | The two manga-specific paths |
| [Novel.md](Novel.md) | 20 | Detail, body text, series, feeds, comments, bookmarks |
| [Search.md](Search.md) | 9 | Illust/novel/user search, autocomplete, popularity previews |
| [Misc.md](Misc.md) | 4 | Trending tags, walkthrough, ugoira metadata |

**73 paths documented** — 72 on `app-api`, plus the token grant on the OAuth host.

## Reading these files

- **Type** is the Python type to pass. Enum columns name the enum.
- **Returns** names the `TypedDict`. `UNK` means no public client types that response and it has
  not been verified here.
- The package ports only the enums and TypedDicts its endpoint methods use, into
  [`_enums.py`](../../pixivapi/_enums.py) and [`_types.py`](../../pixivapi/_types.py). The rest are
  in the original package, [`.archive/pixivapi_original/`](../../.archive/pixivapi_original/).
- Endpoints are grouped by resource, matching how the client modules should be split.

## Parameters shared across most endpoints

| Parameter | Type | Default | Description |
|---|---|---|---|
| `filter` | `Filter` | `for_ios` | Shapes the response for a client. Omitting it returns fewer `image_urls` keys. |
| `restrict` | `Restrict` | `public` | Visibility scope. `private` only ever returns your own entries. |
| `offset` | `int` | `None` | Page offset. Prefer following `next_url`. |

## Pagination

List responses carry a prebuilt `next_url`, or `null` on the last page. `Base.request()` takes a
full URL, so pass `next_url` straight back into it to get the next page.

> [!WARNING]
> **Several endpoints ignore `offset` entirely.** Bookmarks page on `max_bookmark_id`, the new-work
> feeds on `max_illust_id`/`max_novel_id`, and novel series on `last_order`. All are opaque cursors
> read out of `next_url`. Passing `offset` to them is silently ignored and returns page 1 forever.

## Version drift

Pixiv adds a version to a path and leaves the old one live and half-working. `v1` and `v3` illust
comments both answer; `v2` never existed. All three novel comment versions answer. If a response
looks wrong-shaped, try the neighbouring version before assuming a bug — each file notes which
version the current app calls.

## Errors

A failed request returns `{"error": {"user_message", "message", "reason", "user_message_details"}}`.
Pixiv returns this with HTTP 200 as readily as with a 4xx, so the status code alone is not a
success check. `Base.request()` raises `PixivAPIResponseError` for the error with a 200, and
`PixivAPINetworkError` for any status that isn't 2xx.

## Content the API hides rather than refuses

- **R-18 / R-18G** requires an authenticated account with the display setting enabled. Anonymous or
  unconfigured requests simply do not see those works — no error is raised.
- **`sort=popular_desc`** silently degrades to date ordering without Premium.
- Deleted or restricted works return 200 with `visible: false` and most fields blanked.
- Muted users and tags are filtered server-side; affected entries carry `is_muted: true`.

## Images

Image URLs are on `i.pximg.net`, which is hotlink-protected and outside the app API. Every download
needs `Referer: https://www.pixiv.net/`, or it 403s while the metadata call succeeds. No bearer
token is needed or accepted there.

## Known to exist, not documented here

The iOS app also drives notifications, live streaming, browsing history, requests/commissions and
Sketch. No public client wraps them, so their paths and shapes are unmapped.

## Sources

- [upbit/pixivpy](https://github.com/upbit/pixivpy) — `pixivpy3/aapi.py`, `pixivpy3/api.py`
- [alphasp/pixiv-api-client](https://github.com/alphasp/pixiv-api-client)
- [MarkPoloChina/pixiv.ts](https://github.com/MarkPoloChina/pixiv.ts)
- [akameco/pixiv-app-api](https://github.com/akameco/pixiv-app-api)
- [azuline/pixiv-api](https://pixiv-api.readthedocs.io/en/latest/)
