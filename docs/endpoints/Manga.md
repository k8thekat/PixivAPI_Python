# Manga

2 paths. Shared parameters and pagination rules are in [README.md](README.md).

> [!NOTE]
> Manga is not a separate resource. It is an illust with `type: "manga"`, and it comes back as an
> `Illust`. Most manga listing is done through the illust and user endpoints with
> `content_type`/`type` set to `manga` — see [`v1/user/illusts`](User.md) and
> [`v1/illust/new`](Illust.md).

---

## `GET v1/manga/recommended`

The personalised manga recommendation feed.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `include_ranking_label` | `bool` | no | `True` | |
| `filter` | `Filter` | no | `for_ios` | |
| `max_bookmark_id_for_recommend` | `int` | no | `None` | Pagination cursor. |
| `offset` | `int` | no | `None` | |
| `include_ranking_illusts` | `bool` | no | `None` | Adds a `ranking_illusts` key to the response. |

**Returns** `IllustsResponse`

---

## `GET v1/manga/new`

Newest manga.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filter` | `Filter` | no | `for_ios` | |
| `max_illust_id` | `int` | no | `None` | Pagination cursor. |

**Returns** `IllustsResponse`

> [!NOTE]
> Some clients hit `v1/illust/new?content_type=manga` instead of this path and get the same data.
> Prefer that form; it is the one the current app uses.
