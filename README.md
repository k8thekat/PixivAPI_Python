# PixivAPI_Python

An asynchronous Python wrapper for the un-official Pixiv app API (`app-api.pixiv.net`).

> [!WARNING]
> Pixiv publishes no public API. This wraps the endpoints the iOS app uses, read off other clients' source.
> Pixiv tolerates them, but its terms don't allow automated access. Personal tooling only.

## Table of Contents

- [Installation](#installation)
- [Setup](#setup)
- [Endpoints](#endpoints)
- [Usage](#usage)
- [Notable behaviour](#notable-behaviour)
- [Credits](#credits)
- [Issues]
- [Changelog]

## Installation

Python 3.12 or newer. The package isn't on PyPI yet, so install it from a checkout:

```bash
uv sync --no-dev
# or
pip install -e .
```

## Setup

Copy `local.ini.example` to `.local.ini` and fill in your refresh token:

```ini
[PIXIV]
REFRESH_TOKEN = your_token_here
```

Getting that token is a one time manual step. Pixiv puts a captcha on password login, so it has to come out of a
browser OAuth PKCE login. There is no way to get one without a browser.

`REQUEST_DELAY` sets the fewest seconds between two requests, 1.0 by default.

## Endpoints

> [!NOTE]
> The four `Pixiv` methods were each checked against a live response. What an expired token or a rate limit gets back hasn't been seen
> live yet. The types come from [`docs/endpoints/`](docs/endpoints/README.md).

- `Pixiv.user_detail(user_id)` - `GET v1/user/detail`, a user's profile.
- `Pixiv.user_illusts(user_id, content_type)` - `GET v1/user/illusts`, a user's works, newest first.
- `Pixiv.illust_detail(illust_id)` - `GET v1/illust/detail`, a single work.
- `Pixiv.download(url)` - an image from `i.pximg.net`.
- `Base.request(endpoint)` - any other app API path, or a `next_url` to get the next page.

The rest of the API is documented in [`docs/endpoints/`](docs/endpoints/README.md), with no methods for it yet.

## Usage

```python
import asyncio

from pixivapi import Pixiv, UserDetailResponse, UserIllustsResponse


async def main() -> None:
    async with Pixiv.from_ini() as pixiv:
        artist: UserDetailResponse = await pixiv.user_detail(user_id=11)
        print(artist["user"]["name"])

        works: UserIllustsResponse = await pixiv.user_illusts(user_id=11)
        for work in works["illusts"]:
            print(work["id"], work["title"], work["x_restrict"])

        # Images need Pixiv's `Referer`, which `download` sends for you.
        image: bytes = await pixiv.download(url=works["illusts"][0]["image_urls"]["medium"])

        # `next_url` is a full URL, pass it straight back in for the next page.
        if works["next_url"] is not None:
            works = await pixiv.request(endpoint=works["next_url"])


asyncio.run(main())
```

Pass your own `aiohttp.ClientSession` with `session=` to share one. `close()` only closes a session the class made.

## Notable behaviour

- **Logging in is automatic.** The first request logs in, and a refused access token logs in again and retries once.
- **The refresh token can change.** Pixiv sends a refresh token with every login. It may not be the token you sent.
  `login()` keeps it on `APIParams`, but never rewrites your `.ini`. Set `TOKEN_FILE` in the `.ini`, or pass
  `token_path`, and a new refresh token is saved to that file, readable by your user only. A new token you put in the
  `.ini` later still wins over the file.
- **Requests are spaced out.** Two requests start at least `request_delay` seconds apart, since Pixiv publishes no
  rate limit.
- **A rate limit is waited out once.** On a 429, or a 403 with Pixiv's "Rate Limit" message, the request waits for
  `Retry-After` (30 seconds without it, 300 at most) and goes again. A second rate limit raises `PixivAPINetworkError`.
- **Images 403 without a `Referer`.** `i.pximg.net` refuses a request without `Referer: https://www.pixiv.net/`, even
  when the metadata call worked.
- **Pixiv can send its `error` object with HTTP 200.** That raises `PixivAPIResponseError`.
- **Every error is a `PixivAPIError`**, so one `except` catches them all.

## Credits

The endpoint surface was read off [upbit/pixivpy](https://github.com/upbit/pixivpy),
[alphasp/pixiv-api-client](https://github.com/alphasp/pixiv-api-client),
[MarkPoloChina/pixiv.ts](https://github.com/MarkPoloChina/pixiv.ts) and
[akameco/pixiv-app-api](https://github.com/akameco/pixiv-app-api).

Need Help? -> Feel free to create an Issue~

[Issues]: https://github.com/k8thekat/PixivAPI_Python/issues
[Changelog]: CHANGELOG.md
