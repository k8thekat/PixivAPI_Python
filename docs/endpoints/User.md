# User

19 paths. Shared parameters and pagination rules are in [README.md](README.md).

---

## `GET v1/user/detail`

Full profile for one user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `filter` | `Filter` | no | `for_ios` | |

**Returns** `UserDetailResponse` — `user`, `profile`, `profile_publicity`, `workspace`.

> [!NOTE]
> The only endpoint returning `UserProfile` and `Workspace`. Every other endpoint embeds the thin
> `User` object instead.

---

## `GET v1/user/illusts`

Works posted by a user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `type` | `ContentType` | no | `illust` | `illust` or `manga`. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `UserIllustsResponse`, the `IllustsResponse` keys plus the `user` whose works they are.

> [!WARNING]
> An empty `illusts` list comes with a placeholder `user`, with `id` 0 and an empty `name`. Read the
> artist's name from `v1/user/detail` when there are no works.

> [!NOTE]
> This, not `v1/manga/*`, is how you list a user's manga — pass `type=manga`.

---

## `GET v1/user/novels`

Novels posted by a user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `NovelsResponse`

---

## `GET v1/user/bookmarks/illust`

Illustrations a user has bookmarked.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `restrict` | `Restrict` | no | `public` | `private` only works for your own account. |
| `filter` | `Filter` | no | `for_ios` | |
| `max_bookmark_id` | `int` | no | `None` | Pagination cursor. |
| `tag` | `str` | no | `None` | Filter by one of the user's bookmark tags. |

**Returns** `IllustsResponse`

> [!WARNING]
> Pages on `max_bookmark_id`, **not** `offset`. Read the cursor out of `next_url`; passing `offset`
> returns page 1 indefinitely.

---

## `GET v1/user/bookmarks/novel`

Novels a user has bookmarked. Same parameters as `v1/user/bookmarks/illust`.

**Returns** `NovelsResponse`

> [!WARNING]
> Same `max_bookmark_id` cursor rule.

---

## `GET v1/user/bookmark-tags/illust`

The bookmark tags a user has defined for illustrations.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `restrict` | `Restrict` | no | `public` | |
| `offset` | `int` | no | `None` | |

**Returns** `BookmarkTagsResponse`

---

## `GET v1/user/bookmark-tags/novel`

Bookmark tags for novels. Same parameters as the illust variant.

**Returns** `BookmarkTagsResponse`

---

## `GET v1/user/following`

Users someone follows.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `restrict` | `Restrict` | no | `public` | Private follows are only visible on your own account. |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

---

## `GET v1/user/follower`

Users following someone.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

---

## `GET v1/user/mypixiv`

A user's myPixiv (mutual) list.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

---

## `GET v1/user/related`

Users similar to a given user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `seed_user_id` | `int` | yes | — | The user to find neighbours for. Note the parameter name. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

---

## `GET v1/user/recommended`

Users recommended to the authenticated account.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** `UserPreviewsResponse`

> [!NOTE]
> Personalised. Two accounts calling this get unrelated results.

---

## `POST v1/user/follow/add`

Follow a user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `restrict` | `Restrict` | no | `public` | `private` makes the follow invisible to others. |

**Returns** empty body on success.

---

## `POST v1/user/follow/delete`

Unfollow a user.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |

**Returns** empty body on success.

---

## `GET v1/user/follow/detail`

Whether the authenticated account follows a user, and under which restriction.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |

**Returns** UNK — no client types this response.

---

## `GET v1/user/list`

Muted users. Superseded by `v2/user/list`.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** UNK — no client types this response.

---

## `GET v2/user/list`

Muted users. Use this over `v1`.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `user_id` | `int` | yes | — | The user id. |
| `filter` | `Filter` | no | `for_ios` | |
| `offset` | `int` | no | `None` | |

**Returns** UNK — no client types this response.

---

## `GET v1/user/ai-show-settings`

Whether AI generated works are shown to the authenticated account.

No parameters.

**Returns** UNK — no client types this response.

---

## `POST v1/user/ai-show-settings/edit`

Toggle AI generated work visibility.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `show_ai` | `bool` | yes | — | `true` to show AI works. |

**Returns** empty body on success.

> [!WARNING]
> Changes a persistent account setting, not a per-request filter. Use `search_ai_type` on the search
> endpoints if you only want to exclude AI works from one query.
