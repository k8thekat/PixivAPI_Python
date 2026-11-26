# Misc

4 paths that do not belong to a resource group. Shared parameters and pagination rules are in
[README.md](README.md).

---

## `GET v1/trending-tags/illust`

Currently trending illustration tags, each with a representative work.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filter` | `Filter` | no | `for_ios` | |

**Returns** `TrendingTagsResponse`

> [!NOTE]
> Not paginated. Returns a fixed set in one response.

---

## `GET v1/trending-tags/novel`

Trending novel tags.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filter` | `Filter` | no | `for_ios` | |

**Returns** `TrendingTagsResponse`

---

## `GET v1/walkthrough/illusts`

The onboarding feed shown before sign-in.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `offset` | `int` | no | `None` | |

**Returns** `IllustsResponse`

> [!NOTE]
> Needs no `Authorization` header. The cheapest way to verify your `X-Client-*` headers are being
> built correctly before you have a refresh token.

---

## `GET v1/ugoira/metadata`

Frame timings and the frame archive URL for an ugoira.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id, where `type == "ugoira"`. |

**Returns** `UgoiraMetadataResponse` — `zip_urls.medium`, `frames[].file`, `frames[].delay`.

> [!WARNING]
> Pixiv serves no assembled video. You get a zip of individual frames plus a per-frame delay in
> milliseconds, and you assemble it yourself.

> [!NOTE]
> `zip_urls.medium` is on `i.pximg.net`, so it needs `Referer: https://www.pixiv.net/` like any
> other image download. Calling this on a non-ugoira work returns an error object.
