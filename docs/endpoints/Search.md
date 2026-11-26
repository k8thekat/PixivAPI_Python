# Search

9 paths. Shared parameters and pagination rules are in [README.md](README.md).

---

## `GET v1/search/illust`

Search illustrations.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The query. |
| `search_target` | `SearchTarget` | no | `partial_match_for_tags` | How `word` is matched. |
| `sort` | `Sort` | no | `date_desc` | Result ordering. |
| `duration` | `Duration` | no | `None` | Relative date window. |
| `start_date` | `str` | no | `None` | `YYYY-MM-DD`. |
| `end_date` | `str` | no | `None` | `YYYY-MM-DD`. |
| `filter` | `Filter` | no | `for_ios` | |
| `search_ai_type` | `SearchAIType` | no | `None` | Exclude AI generated works. |
| `offset` | `int` | no | `None` | |

**Returns** `IllustsResponse`

> [!WARNING]
> `sort=popular_desc` is Premium only. Non-Premium accounts get date ordering back **silently** —
> no error, no flag. If you need popularity without Premium, use `v1/search/popular-preview/illust`.

> [!NOTE]
> `duration` and the `start_date`/`end_date` pair are mutually exclusive. Sending both makes the
> date pair win.

> [!NOTE]
> Tag matching is Japanese-first. `partial_match_for_tags` on an English word often finds far less
> than the Japanese tag would; `tags[].translated_name` on a known work is a good way to discover it.

---

## `GET v1/search/novel`

Search novels.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The query. |
| `search_target` | `SearchTarget` | no | `partial_match_for_tags` | Also accepts `text` and `keyword`. |
| `sort` | `Sort` | no | `date_desc` | |
| `merge_plain_keyword_results` | `bool` | no | `True` | Fold plain keyword hits into the results. |
| `include_translated_tag_results` | `bool` | no | `True` | Also match translated tags. |
| `start_date` | `str` | no | `None` | `YYYY-MM-DD`. |
| `end_date` | `str` | no | `None` | `YYYY-MM-DD`. |
| `filter` | `Filter` | no | `None` | |
| `search_ai_type` | `SearchAIType` | no | `None` | |
| `offset` | `int` | no | `None` | |

**Returns** `NovelsResponse`

---

## `GET v1/search/user`

Search users by name.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The query. |
| `sort` | `Sort` | no | `date_desc` | |
| `duration` | `Duration` | no | `None` | |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

---

## `GET v1/search/popular-preview/illust`

A small popularity-ordered sample, without Premium.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The query. |
| `search_target` | `SearchTarget` | no | `partial_match_for_tags` | |
| `filter` | `Filter` | no | `for_ios` | |
| `search_ai_type` | `SearchAIType` | no | `None` | |

**Returns** `IllustsResponse`

> [!NOTE]
> Returns roughly 30 works and does not paginate — `next_url` points at the paywall, not a page 2.
> This is the teaser Pixiv shows non-Premium accounts, and it is the honest way to get popularity
> ordering without a subscription.

---

## `GET v1/search/popular-preview/novel`

The novel equivalent. Same parameters.

**Returns** `NovelsResponse`

---

## `GET v1/search/bookmark-ranges/illust`

Bookmark-count buckets for a query, used to build the "500+ bookmarks" style filters.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The query. |
| `search_target` | `SearchTarget` | no | `partial_match_for_tags` | |
| `filter` | `Filter` | no | `for_ios` | |

**Returns** UNK — no client types this response.

> [!NOTE]
> Returns the bucket definitions, not works. To actually filter by bookmark count you append the
> resulting range to `word` as a Pixiv search operator.

---

## `GET v1/search/bookmark-ranges/novel`

The novel equivalent. Same parameters.

**Returns** UNK — no client types this response.

---

## `GET v1/search/autocomplete`

Tag suggestions for a partial query.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The partial query. |

**Returns** UNK — a bare `{"search_auto_complete_keywords": list[str]}`.

---

## `GET v2/search/autocomplete`

Tag suggestions, returning full tag objects rather than bare strings.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `word` | `str` | yes | — | The partial query. |
| `merge_plain_keyword_results` | `bool` | no | `True` | |

**Returns** `AutoCompleteResponse`

> [!NOTE]
> Prefer `v2`. It gives you `translated_name` alongside each tag, which is the main reason to call
> autocomplete at all when working in English.
