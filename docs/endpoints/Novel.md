# Novel

20 paths. Shared parameters and pagination rules are in [README.md](README.md).

The novel tree mirrors the illust tree almost exactly. The one real difference is that reading a
novel's body needs a separate call — see `webview/v2/novel`.

---

## `GET v2/novel/detail`

Metadata for one novel.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |

**Returns** `NovelResponse`

> [!WARNING]
> Metadata only. This never returns the body text.

---

## `GET webview/v2/novel`

The novel body, as served to the app's in-app reader.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |
| `raw` | `bool` | no | `False` | Return the raw HTML rather than the extracted JSON. |

**Returns** UNK — an HTML document with a JSON blob embedded in a `<script>` tag. Clients regex the
blob out; `pixivpy` does this in `webview_novel()`.

> [!NOTE]
> The only working way to read a novel's text. Note the path has no `v1`/`v2` prefix in the usual
> position — it is `webview/v2/novel`.

> [!WARNING]
> The response is a webview page, not an API contract. It is the most likely thing in this
> reference to break without warning.

---

## `GET v1/novel/text`

Deprecated body text endpoint.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |

**Returns** UNK.

> [!WARNING]
> Deprecated and effectively dead — returns an empty or truncated body. Use `webview/v2/novel`.

---

## `GET v1/novel/new`

Newest novels site-wide.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filter` | `Filter` | no | `for_ios` | |
| `max_novel_id` | `int` | no | `None` | Pagination cursor. |

**Returns** `NovelsResponse`

---

## `GET v1/novel/ranking`

A novel ranking board.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `mode` | `RankingMode` | no | `day` | Which board. |
| `filter` | `Filter` | no | `for_ios` | |
| `date` | `str` | no | `None` | `YYYY-MM-DD`. |
| `offset` | `int` | no | `None` | |

**Returns** `NovelsResponse`

> [!NOTE]
> Not every `RankingMode` member has a novel board. Unsupported modes return empty rather than erroring.

---

## `GET v1/novel/recommended`

The personalised novel feed.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `include_ranking_label` | `bool` | no | `True` | |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |
| `include_ranking_novels` | `bool` | no | `None` | Adds a `ranking_novels` key to the response. |
| `already_recommended` | `list[int]` | no | `None` | Ids to suppress. Comma joined. |
| `max_bookmark_id_for_recommend` | `int` | no | `None` | Pagination cursor. |
| `include_privacy_policy` | `bool` | no | `None` | |

**Returns** `NovelsResponse`

---

## `GET v1/novel/recommended-nologin`

The novel recommendation feed without an account. Same parameters as above.

**Returns** `NovelsResponse`

---

## `GET v1/novel/follow`

Newest novels from users you follow.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `restrict` | `Restrict` | no | `public` | |
| `offset` | `int` | no | `None` | |

**Returns** `NovelsResponse`

---

## `GET v1/novel/mypixiv`

Newest novels from your myPixiv mutuals.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `offset` | `int` | no | `None` | |

**Returns** `NovelsResponse`

---

## `GET v2/novel/series`

A novel series and its instalments.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `series_id` | `int` | yes | — | The series id. |
| `filter` | `Filter` | no | `for_ios` | |
| `last_order` | `int` | no | `None` | Pagination cursor. |

**Returns** `NovelSeriesResponse` — `novel_series_detail`, `novel_series_first_novel`,
`novel_series_latest_novel`, `novels`, `next_url`.

> [!WARNING]
> Pages on `last_order`, not `offset`.

---

## `GET v1/novel/series`

Older series endpoint. Same parameters as `v2`.

**Returns** `NovelSeriesResponse`

> [!NOTE]
> Prefer `v2` — `v1` omits the `novel_series_first_novel`/`novel_series_latest_novel` blocks.

---

## `GET v1/novel/comments`

Comments on a novel.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |
| `offset` | `int` | no | `None` | |
| `include_total_comments` | `bool` | no | `None` | Adds `total_comments` to the response. |

**Returns** `CommentsResponse`

---

## `GET v2/novel/comments`

Comments on a novel.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |
| `offset` | `int` | no | `None` | |

**Returns** `CommentsResponse`

---

## `GET v3/novel/comments`

Comments on a novel. Current version, same parameters as `v2`.

**Returns** `CommentsResponse`

> [!NOTE]
> Unlike the illust side, all three versions exist here. `v3` is what the current app calls.

---

## `POST v1/novel/comment/add`

Post a comment, or a reply when `parent_comment_id` is set.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |
| `comment` | `str` | yes | — | The comment body. |
| `parent_comment_id` | `int` | no | `None` | Makes this a reply. |

**Returns** UNK — no client types this response.

> [!WARNING]
> Writes publicly under your account.

---

## `GET v1/novel/comment/replies`

Replies to a comment.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `comment_id` | `int` | yes | — | The parent comment id. |
| `offset` | `int` | no | `None` | |

**Returns** `CommentsResponse`

---

## `GET v2/novel/comment/replies`

Replies to a comment. Current version, same parameters as `v1`.

**Returns** `CommentsResponse`

---

## `GET v2/novel/bookmark/detail`

Your bookmark state for a novel.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |

**Returns** `BookmarkDetailResponse`

---

## `POST v2/novel/bookmark/add`

Bookmark a novel.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |
| `restrict` | `Restrict` | no | `public` | |
| `tags` | `list[str]` | no | `None` | Bookmark tags. Sent as repeated `tags[]` fields. |

**Returns** empty body on success.

---

## `POST v1/novel/bookmark/delete`

Remove a novel bookmark.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `novel_id` | `int` | yes | — | The novel id. |

**Returns** empty body on success.

> [!NOTE]
> Same version asymmetry as the illust side — `add` is `v2`, `delete` is `v1`.
