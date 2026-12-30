# TODO

Items carry a stable number (#N) for reference. A finished item is marked *DONE* and keeps its number.

## Live verification

- (#1) Check the endpoint methods against a live capture, once a refresh token is in `.local.ini`. `python local.py -local`
  saves each response to `.responses/`.
    - (#1.1) `Pixiv.user_detail`, against `UserDetailResponse`. *DONE*
    - (#1.2) `Pixiv.user_illusts`, against `IllustsResponse`. Confirm it lists newest first and an R-18 work shows up.
      *DONE* - Lists newest first. The R-18 check moved to #1.8.
        - (#1.2a) It sends the user under `user` as well, so it returns `UserIllustsResponse` now.
    - (#1.3) `Pixiv.illust_detail`, against `IllustResponse`. Confirm `illust_ai_type` is sent. *DONE*
    - (#1.4) `Pixiv.download`, with the `Referer` and no bearer token. *DONE*
    - (#1.5) What an expired access token gets back: a 401, a 400 with `invalid_grant`, or both.
    - (#1.6) What a rate limit looks like: a 429 with `Retry-After`, or a 403 with the "Rate Limit" message.
    <!-- - (#1.7) If the refresh token really changes on every login. Dropped, #6 saves it either way.
        - (#1.7a) The grant on 2026-11-27 gave back the same refresh token it was sent. -->
    - (#1.8) Confirm an R-18 work shows up in `Pixiv.user_illusts`, once there's an R-18 artist to check against.
      *DONE* - Checked against an artist picked from the `R-18` tag search, R-18 and R-18G works both listed.
        - (#1.8a) An artist with no works of that type gets a placeholder `user`, with `id` 0.
- (#2) The `UNK` return types in `docs/endpoints/`: `v1/user/me/state`, `v1/user/follow/detail`, `v1/user/list`,
  `v2/user/list`, `v1/user/ai-show-settings`, the comment-add endpoints, `v1/search/bookmark-ranges/*`,
  `v1/search/autocomplete`.
- (#3) If `v1/novel/series` really leaves out the first and latest novel blocks.
- (#4) If `include_policy=true` on the token grant changes the response.

## Decisions to make

- (#5) What happens to `.archive/pixivapi_original/`.
- (#6) Write the new refresh token back to the `.ini` after a login?
  *DONE* - Saved to a file of its own instead, `token_path` or `TOKEN_FILE` in the `.ini`.
- (#7) Name the errors module `_error.py`, as `CODING_STYLE.md` section 4 has it, or keep `errors.py` like AMPAPI?
  *DONE* - Keep `errors.py`.
- (#8) Type `request()` per endpoint with `@overload`, or keep `Any` for the paths with no method?
    - *DONE* for the four endpoint methods, each returns its TypedDict.
- (#9) Module split: a class per doc file, or a single flat client?
    - *DONE* - One flat `Pixiv(Base)` for now, with the four methods the Kuma cog needs.

## Not implemented

- (#10) Endpoint methods for the rest of `docs/endpoints/`. Port the enums and TypedDicts each one needs from
  `.archive/pixivapi_original/`.
- (#11) Rate limiting and backoff. *DONE* - A gap between requests and a single wait on a rate limit, see `Base`.
    - Pixiv publishes no budget, so the 1 second gap is a guess until it's measured.
- (#12) Image download helper. *DONE* - `Pixiv.download`.
- (#13) Ugoira assembly from `zip_urls` and `frames`.
- (#14) A `ByPassSniApi` equivalent for regions where Pixiv is DNS or SNI blocked.
- (#15) `LICENSE` file. *DONE*
