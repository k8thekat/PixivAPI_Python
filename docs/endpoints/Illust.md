# Illust

16 paths. Shared parameters and pagination rules are in [README.md](README.md).

---

## `GET v1/illust/detail`

One illustration, manga set or ugoira by id.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |

**Returns** `IllustResponse`

> [!WARNING]
> `meta_single_page` and `meta_pages` are mutually exclusive. `page_count == 1` populates
> `meta_single_page.original_image_url` and leaves `meta_pages` empty; more than one page does the
> reverse. The top level `image_urls` never carries an `original` key.

> [!WARNING]
> Deleted or restricted works return **HTTP 200** with `visible: false` and most fields blanked.
> Check the flag, not the status code.

> [!NOTE]
> Downloading anything from `i.pximg.net` needs `Referer: https://www.pixiv.net/`. Without it the
> image 403s while the metadata call succeeds.

---

## `GET v1/illust/new`

The site-wide newest works feed.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `content_type` | `ContentType` | no | `illust` | `illust` or `manga`. |
| `filter` | `Filter` | no | `for_ios` | |
| `max_illust_id` | `int` | no | `None` | Pagination cursor. |

**Returns** `IllustsResponse`

> [!WARNING]
> Pages on `max_illust_id`, not `offset`.

---

## `GET v1/illust/ranking`

A ranking board.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `mode` | `RankingMode` | no | `day` | Which board. |
| `filter` | `Filter` | no | `for_ios` | |
| `date` | `str` | no | `None` | `YYYY-MM-DD`. Omit for the latest board. |
| `offset` | `int` | no | `None` | |

**Returns** `IllustsResponse`

> [!NOTE]
> Boards settle roughly a day behind. Requesting today's date usually returns empty; yesterday is
> the safe default.

> [!WARNING]
> The `*_r18` modes need R-18 display enabled on the account, otherwise they return empty rather
> than erroring.

---

## `GET v1/illust/recommended`

The personalised home feed.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `content_type` | `ContentType` | no | `illust` | |
| `include_ranking_label` | `bool` | no | `True` | |
| `filter` | `Filter` | no | `for_ios` | |
| `max_bookmark_id_for_recommend` | `int` | no | `None` | Pagination cursor. |
| `min_bookmark_id_for_recent_illust` | `int` | no | `None` | |
| `offset` | `int` | no | `None` | |
| `include_ranking_illusts` | `bool` | no | `None` | Adds a `ranking_illusts` key to the response. |
| `bookmark_illust_ids` | `list[int]` | no | `None` | Seeds the recommendation. Comma joined. |
| `include_privacy_policy` | `bool` | no | `None` | |
| `viewed` | `list[int]` | no | `None` | Ids to suppress as already seen. |

**Returns** `IllustsResponse`

---

## `GET v1/illust/recommended-nologin`

The recommendation feed without an account.

Same parameters as `v1/illust/recommended`.

**Returns** `IllustsResponse`

> [!NOTE]
> Genuinely needs no `Authorization` header. Useful for smoke-testing headers before you have a
> refresh token.

---

## `GET v2/illust/related`

Works similar to a given work.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The seed work. |
| `filter` | `Filter` | no | `for_ios` | |
| `seed_illust_ids` | `list[int]` | no | `None` | Extra seeds. Comma joined. |
| `offset` | `int` | no | `None` | |
| `viewed` | `list[int]` | no | `None` | Ids to suppress as already seen. |

**Returns** `IllustsResponse`

---

## `GET v2/illust/follow`

Newest works from users you follow.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `restrict` | `Restrict` | no | `public` | Which follow list to draw from. |
| `offset` | `int` | no | `None` | |

**Returns** `IllustsResponse`

---

## `GET v2/illust/mypixiv`

Newest works from your myPixiv mutuals.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `offset` | `int` | no | `None` | |

**Returns** `IllustsResponse`

---

## `GET v1/illust/comments`

Comments on a work.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |
| `offset` | `int` | no | `None` | |
| `include_total_comments` | `bool` | no | `None` | Adds `total_comments` to the response. |

**Returns** `CommentsResponse`

---

## `GET v3/illust/comments`

Comments on a work. The current version.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |
| `offset` | `int` | no | `None` | |

**Returns** `CommentsResponse`

> [!NOTE]
> `v1` and `v3` both answer. `v2` does not exist for this path. `v3` is what the current app calls.

---

## `POST v1/illust/comment/add`

Post a comment, or a reply when `parent_comment_id` is set.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |
| `comment` | `str` | yes | — | The comment body. |
| `parent_comment_id` | `int` | no | `None` | Makes this a reply. |

**Returns** UNK — no client types this response.

> [!WARNING]
> Writes publicly under your account.

---

## `GET v1/illust/comment/replies`

Replies to a comment.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `comment_id` | `int` | yes | — | The parent comment id. |
| `offset` | `int` | no | `None` | |

**Returns** `CommentsResponse`

---

## `GET v2/illust/comment/replies`

Replies to a comment. Current version, same parameters as `v1`.

**Returns** `CommentsResponse`

---

## `GET v2/illust/bookmark/detail`

Your bookmark state for a work, including which bookmark tags you applied.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |

**Returns** `BookmarkDetailResponse`

---

## `POST v2/illust/bookmark/add`

Bookmark a work.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |
| `restrict` | `Restrict` | no | `public` | `private` hides the bookmark from others. |
| `tags` | `list[str]` | no | `None` | Bookmark tags. Sent as repeated `tags[]` fields. |

**Returns** empty body on success.

> [!NOTE]
> Re-bookmarking an already bookmarked work succeeds silently rather than erroring, and replaces
> the existing tags.

---

## `POST v1/illust/bookmark/delete`

Remove a bookmark.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `illust_id` | `int` | yes | — | The work id. |

**Returns** empty body on success.

> [!NOTE]
> Note the version asymmetry — `add` is `v2`, `delete` is `v1`.
