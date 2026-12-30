# Version - 0.4.0 - [aa9a1d2](https://github.com/k8thekat/PixivAPI_Python/commit/aa9a1d2)
- *Claude AI-Assisted*

## Release notes
- BREAKING: `Pixiv.from_ini()` reads `./.local.ini` by default. Rename your `local.ini`, or pass its `path`.

## Default ini is .local.ini

### pixivapi/base.py
- Changed `from_ini()`'s default `path` to `./.local.ini`.

### local.ini.example
- Updated the file name to copy to.

### local.py
- Updated the file name in the refresh token warning.

### .gitignore
- Changed the ignored ini to `.local.ini`.

### README.md
- Updated the setup step for `.local.ini`.

### CLAUDE.md
- Updated the ini's name.

### NOTES.md
- Updated the ini's name.

### TODO.md
- Updated the ini's name.

### pixivapi/__init__.py
- Bumped the version to `0.4.0`.

## Moved onto neko_devkit

### local.py
- Replaced the copied helpers with the neko_devkit imports.
- Removed `write_response`, `write_data_to_file` replaces it.
- Moved `uv build` into a `build()` function.
- Moved the captures to `.responses/`.

### pyproject.toml
- Added `neko-devkit` as a dev dependency, pinned to v0.5.0.
- Added ruff's numpy docstring convention.
	- Removed the D203 and D213 ignores, the convention covers both.
- Updated pyright's log folder exclude.
- Removed a comment about the old changelog script.

### uv.lock
- Updated for the new dev dependency.

### .gitignore
- Changed the ignored names to the `.` prefix.
	- `local.ini` keeps its name, `Pixiv.from_ini()` reads it by default.

### .vscode/tasks.json
- Added the docstring attribute and parameter check tasks.

### README.md
- Changed the install command to `uv sync --no-dev`.
	- The dev group needs access to a private repo.

### CLAUDE.md
- Added neko_devkit to the tooling notes.
- Updated the captures folder name.

### NOTES.md
- Updated the captures folder name.

### TODO.md
- Updated the captures folder name.

## neko_devkit 0.5.0

### .github/workflows/changelog.yml
- Moved the neko_devkit pin to v0.5.0.

## Storybloq cleanup
- Removed the leftovers of Storybloq, which is no longer used.

### .gitignore
- Removed the `.story/` entry.

## License metadata

### pyproject.toml
- Updated `license` to the SPDX string `GPL-3.0-or-later`.
	- setuptools drops the table form on 2027-02-18.
- Added `license-files`.
- Removed the license classifier.
- Raised the `setuptools` minimum to `77.0`.

## neko_devkit pin

### .github/workflows/changelog.yml
- Moved the neko_devkit pin to v0.3.1.
	- It writes the subject line as the theme for a commit with no theme line.

## neko_devkit changelog

### .github/workflows/changelog.yml
- Replaced with the neko_devkit workflow, pinned to v0.2.0.

### .github/scripts/gen_changelog.py
- Removed, `neko-changelog` replaces it.

### pyproject.toml
- Removed the old script from Ruff's excludes.

# Version - 0.3.0 - [bb7b995](https://github.com/k8thekat/PixivAPI_Python/commit/bb7b995)
## Release notes
- `Pixiv` and `Pixiv.from_ini` take a `token_path`, and `from_ini` reads `TOKEN_FILE` from the `.ini`. A new refresh token from a login is saved to that file, readable by your user only.
- A refresh token saved to `token_path` is used over the `.ini` token, until a different token is put in the `.ini`.
- `Pixiv.user_illusts` returns a placeholder `user`, with `id` 0, when the list of works is empty.

## Token file
- *Claude AI-Assisted*

## pixivapi/base.py
- Added `token_path` to `Base` and `from_ini`.
- Added `TOKEN_FILE` to the `.ini` options.
- Added saving and loading of the refresh token file.

## pixivapi/_types.py
- Documented the placeholder `user` on an empty list.

## pixivapi/__init__.py
- Bumped the version to 0.3.0.

## tests/test_requests.py
- Added tests for the token file and `TOKEN_FILE`.

## local.py
- Updated the new refresh token warning.

## local.ini.example
- Added `TOKEN_FILE`.

## .gitignore
- Added the token file.

## README.md
- Added the token file to the refresh token behaviour.

## docs/endpoints/Auth.md
- Added the token file to the refresh token warning.

## docs/endpoints/User.md
- Added a warning about the placeholder `user`.

## NOTES.md
- Added the token file and the placeholder `user`.

## TODO.md
- Marked the R-18 check, the token file and the errors module done.
- Dropped the refresh token rotation check.

## CLAUDE.md
- Added the token file to the never commit list.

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
