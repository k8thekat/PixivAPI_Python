# PixivAPI_Python

An asynchronous Python wrapper for the un-official Pixiv app API (`app-api.pixiv.net`).

> [!WARNING]
> Pixiv publishes no public API. This wraps the reverse-engineered endpoints the iOS app uses.
> They are tolerated, not sanctioned, and Pixiv's terms do not grant automated access. Personal
> tooling only.

## Status

Base layer only. **No endpoint methods are implemented yet** — the endpoint surface is documented
in [`docs/endpoints/`](docs/endpoints/README.md) and the types are in place to build on.

- `pixivapi/base.py` — credentials, session, auth, generic request
- `pixivapi/modules.py` — `APIParams`, `AuthToken`
- `pixivapi/_types.py` — response `TypedDict`s
- `pixivapi/_enums.py` — parameter enums
- `pixivapi/errors.py` — exception hierarchy

## Setup

Copy `local.ini.example` to `local.ini` and fill in your refresh token:

```ini
[PIXIV]
REFRESH_TOKEN = your_token_here
```

Getting that token is a one-time manual step. Pixiv captcha-gates password login, so it has to come
out of a browser OAuth PKCE flow — there is no headless path.

## Usage

```python
import asyncio

from pixivapi import Base


async def main() -> None:
    async with Base.from_ini() as api:
        # Endpoint methods do not exist yet; call `request` directly.
        data = await api.request("v1/illust/detail", params={"illust_id": 12345678})
        print(data["illust"]["title"])

        # `next_url` is prebuilt -- pass it straight back in to paginate.
        page = await api.request("v1/user/illusts", params={"user_id": 11, "type": "illust"})
        while page["next_url"]:
            page = await api.request(page["next_url"])


asyncio.run(main())
```

`get_auth_headers` is a static method and works with no instance and no credentials:

```python
from pixivapi import Base

Base.get_auth_headers()                       # unauthenticated header set
Base.get_auth_headers(access_token="...")     # adds `Authorization`
```

## Building an endpoint group

`Base` deliberately holds no endpoint methods. Add them per resource, matching the doc file split:

```python
from pixivapi import Base
from pixivapi._types import IllustResponse


class IllustModule(Base):
    async def illust_detail(self, illust_id: int) -> IllustResponse:
        """Fetch a single illustration."""
        return await self.request("v1/illust/detail", params={"illust_id": illust_id})
```

## Notable behaviour

- **Images 403 without a `Referer`.** `i.pximg.net` is hotlink-protected; send
  `Referer: https://www.pixiv.net/`. The metadata call succeeding tells you nothing about this.
- **Pixiv returns `error` with HTTP 200.** Status codes alone are not a success check.
- **`refresh_token` rotates on every grant.** `Base.login()` updates `APIParams`, but does not
  rewrite your `.ini`.
- **Bookmark endpoints ignore `offset`** — they page on `max_bookmark_id`.

See [`docs/endpoints/README.md`](docs/endpoints/README.md) for the full set.

## Requirements

Python 3.12+, `aiohttp`.
