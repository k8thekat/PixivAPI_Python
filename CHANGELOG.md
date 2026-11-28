# Version - 0.2.0 - [77de4e4](https://github.com/k8thekat/PixivAPI_Python/commit/77de4e4)
## Release notes
- `Pixiv.user_illusts` returns `UserIllustsResponse`, which adds the user whose works are listed under `user`.
- `Illust` and `User` now type every key Pixiv sends in a live response.

## Live checked types
- *Claude AI-Assisted*

## pixivapi/_types.py
- Added `UserIllustsResponse` for `v1/user/illusts`.
- Added the new keys to `Illust` and `User`.
- Reordered `Illust` and `User` to match the JSON.
- Updated the `refresh_token` docstring.
- Kept only the types the four methods use.

## pixivapi/pixiv.py
- Changed `user_illusts` to return `UserIllustsResponse`.
- Removed the live capture TODOs.
- Updated the class warning about live checks.
- Added `Pixiv` with `user_detail`, `user_illusts`, `illust_detail` and `download`.

## pixivapi/base.py
- Updated the refresh token docstring and comment.
- Rewrote `Base` in the house style.
- Added a gap between requests and a retry on rate limits.
- Added a fresh login and retry on a refused token.

## pixivapi/modules.py
- Updated the refresh token docstrings.
- Rewrote `APIParams` and `AuthToken` in the house style.

## pixivapi/__init__.py
- Bumped the version to 0.2.0.
- Updated the exports and `version_info`.

## local.py
- Updated the `user_illusts` annotation.
- Added the template's dev script with live captures.

## README.md
- Updated the usage example.
- Reworded the refresh token behaviour.
- Rewrote for the rebuild.

## docs/index.rst
- Updated the usage example.

## docs/endpoints/User.md
- Updated the `v1/user/illusts` return type.

## docs/endpoints/Auth.md
- Reworded the refresh token warning.

## TODO.md
- Marked the checked endpoints done.
- Numbered the entries and added the live checks.

## NOTES.md
- Added the live check findings.
- Added layout, request and testing notes.

## Rebuild to the template
- *Claude AI-Assisted*
- Moved the original package to `.archive/pixivapi_original/`.
	- Kept unchanged until a decision on it.

## pixivapi/_enums.py
- Kept only `ContentType` and `Filter`.

## pixivapi/errors.py
- Added `status` and `url` to the errors.

## pixivapi/py.typed
- Added the typed marker.

## tests/test_requests.py
- Added offline tests for requests, retries and downloads.

## pyproject.toml
- Updated to the template's tool settings.
	- The hook's pyright and style rules skip `.archive/`, kept unchanged.

## .github/
- Added the build and changelog workflows.

## docs/
- Added the Sphinx docs.

## CLAUDE.md
- Added the repo's instructions.

## LICENSE
- Added the GPLv3 licence.

## CHANGELOG.md
- Added the changelog placeholder.

## Baseline
- *Claude AI-Assisted*
- Added the files as they were before the rebuild.

# Changelog
