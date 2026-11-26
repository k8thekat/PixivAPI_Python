# TODO

## Decisions to make before endpoint work

- [ ] Module split — one class per doc file (`IllustModule`, `UserModule`, …) subclassing `Base`,
      or one flat client? The docs are grouped assuming the former.
- [ ] Whether `request()` should return raw `dict` or be typed per endpoint via `overload`.
- [ ] Whether to persist the rotated `refresh_token` back to the `.ini` automatically.

## Not implemented

- [ ] Endpoint methods. None, deliberately — see `docs/endpoints/`.
- [ ] Rate limiting / backoff. Pixiv publishes no budget; needs measuring before picking numbers.
- [ ] Image download helper (needs the `i.pximg.net` `Referer` header).
- [ ] Ugoira assembly from `zip_urls` + `frames`.
- [ ] `ByPassSniApi` equivalent for DNS/SNI-blocked regions.
- [ ] `LICENSE` file — `pyproject.toml` references one that does not exist yet.

## Unverified

Nothing in `docs/endpoints/` has been run against the live API — it is all read off client source.
Worth a pass with a real token to confirm:

- [ ] `UNK` return types: `v1/user/me/state`, `v1/user/follow/detail`, `v1/user/list`, `v2/user/list`,
      `v1/user/ai-show-settings`, the comment-add endpoints, `v1/search/bookmark-ranges/*`,
      `v1/search/autocomplete`.
- [ ] Whether `v1/novel/series` really omits the first/latest blocks.
- [ ] Whether `include_policy=true` on the token grant changes the response shape.
