# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **Always check every parent directory for additional `CLAUDE.md` files and defer to them for any conventions they
> define.** `~/gitHub/CLAUDE.md` holds the global rules (commit format, staging, TODO numbering, version bumps), and
> `~/gitHub/CODING_STYLE.md` is Kat's measured style. Read both before writing Python here.

## Purpose

`pixivapi` is an async wrapper for Pixiv's un-official app API (`app-api.pixiv.net`), the API the iOS app uses. Its
first user is the Kuma_Kuma Pixiv cog (`extensions/pixiv.py`), which follows artists and posts their new works.

- `Pixiv(Base)` in `pixivapi/pixiv.py` is the client: `user_detail`, `user_illusts`, `illust_detail`, `download`.
  The Kuma cog codes against these names and their TypedDicts, so keep them stable.
- `Base` in `pixivapi/base.py` owns the session, `login()`, `request()` and `_send()` (the request gap and the rate
  limit retry).
- The rest of the API is documented in `docs/endpoints/`, read off other clients' source and not yet run live.
- `.archive/pixivapi_original/` is the original package, unchanged, outside the package, Ruff, pyright, vulture and the
  build. Kat decides what happens to it. Port what a new method needs from it, never import it.

## Tooling

- **Package manager:** `uv`. `uv sync --inexact` installs the package and the `dev` group (neko_devkit, pyright, pytest,
  pytest-asyncio). The docs need `uv pip install -r docs/requirements.txt` as well, and a plain `uv sync` uninstalls
  those packages.
- **neko_devkit:** the shared dev helpers `local.py` imports, pinned to a tag in `pyproject.toml`. It's a private repo
  and a dev dependency only, so never import it in `pixivapi/`.
- **Build backend:** setuptools, with the version read from `pixivapi.__version__`. Version bumps are Kat's call, see
  the global `CLAUDE.md`.
- **Type checking:** pyright strict over `pixivapi/` and `tests/`, run with `npx --no-install pyright`.
- **Linting:** Ruff, `select = ["ALL"]`, line length 140, format in preview mode. The ignore list is append-only.
- **Tests:** `uv run pytest`. They run against a scripted `aiohttp` server on 127.0.0.1 and never reach Pixiv.
- **Live check:** `python local.py -local`, with a refresh token in `.local.ini` (git ignored). It saves each response
  to `.responses/` (git ignored too).

## Safety

- **No live calls to Pixiv without Kat.** The refresh token is her account's, and R-18 visibility comes from its
  settings. Tests stay on 127.0.0.1.
- Never commit `.local.ini`, `.pixiv_token.json`, a refresh token, or a capture from `.responses/`.

## Code style

Everything in `CODING_STYLE.md` applies. The points that come up most in this package:

- `Optional[X]` and `Union[A, B]`, never `X | None`, in signatures and TypedDicts alike.
- numpydoc with `name : :class:`Type``, a space either side of the colon, and `|coro|` on every coroutine, since the
  docs build with Sphinx.
- `Raises` entries in her format: `**429** - If ...` per line, with `\n` closing each line but the last.
- `LOGGER.debug("<%s.%s> | Reason. | Key: %s", __class__.__name__, "method", value)`, lazy `%s` only.
- `__all__` is a sorted tuple in every module.
- Errors subclass `PixivAPIError`, and each one logs itself in its `__init__`, as AMPAPI's do.
- An endpoint method not yet checked live carries `# TODO: Check against a live capture; typed from docs/endpoints/X.md
  alone (#N).` above its `def`, with `#N` its entry in `TODO.md`.
- No em dashes anywhere, in code, docstrings or markdown.

## Before reporting work as done

1. Run `python3 ~/.claude/hooks/land_check.py <base>`, where `<base>` is the commit the work started from. Every line
   must PASS. `[tool.land_check]` in `pyproject.toml` sets what it covers.
2. Read every WARN line. `dead-code` is vulture, `stale-name` a removed name something still uses, `her-line` a line
   of Kat's rewritten without a change in what it does.
3. Run `uv run pytest` and say how many passed.

## Housekeeping

- `CHANGELOG.md` is written by the changelog workflow from commit messages. Never edit it by hand.
- `TODO.md` entries are numbered (`#1`, `#1.1`) and never renumbered. A finished entry is marked `*DONE*`.
- `NOTES.md` holds developer context: the layout, the request handling, and the API's traps.
