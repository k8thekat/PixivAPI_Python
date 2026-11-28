"""Copyright (C) 2026 Katelynn Cadwallader.

This file is part of PixivAPI_Python.

PixivAPI_Python is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3, or (at your option)
any later version.

PixivAPI_Python is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public
License for more details.

You should have received a copy of the GNU General Public License
along with PixivAPI_Python; see the file COPYING.  If not, write to the Free
Software Foundation, 51 Franklin Street - Fifth Floor, Boston, MA
02110-1301, USA.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, NotRequired, TypedDict

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pixivapi import APIParams, ContentType, Pixiv, PixivAPIAuthError, PixivAPINetworkError, PixivAPIResponseError

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

# Every test talks to a scripted server on 127.0.0.1, never to Pixiv.


class ScriptedReply(TypedDict):
    """One reply the test server gives, in the order it was queued."""

    status: int
    body: bytes
    headers: NotRequired[dict[str, str]]


class SeenRequest(TypedDict):
    """What the test server saw of one request."""

    method: str
    path: str
    headers: dict[str, str]
    query: dict[str, str]
    form: dict[str, str]
    time: float


class ScriptedServer:
    """A local server that answers `/auth/token` like Pixiv, and every other path from a queue of replies."""

    logins: int
    replies: dict[str, list[ScriptedReply]]
    seen: list[SeenRequest]
    server: TestServer

    def __init__(self) -> None:  # noqa: D107
        self.logins = 0
        self.replies = {}
        self.seen = []
        app = web.Application()
        app.router.add_route(method="*", path="/{tail:.*}", handler=self.handler)
        self.server = TestServer(app=app, host="127.0.0.1")

    def queue(self, path: str, status: int = 200, body: Any = None, headers: Any = None) -> None:
        """Queue a reply for `path`. A dict or list `body` is sent as JSON."""
        raw: bytes = body if isinstance(body, bytes) else json.dumps(body if body is not None else {}).encode()
        reply: ScriptedReply = {"status": status, "body": raw}
        if headers is not None:
            reply["headers"] = headers
        if path not in self.replies:
            self.replies[path] = []
        self.replies[path].append(reply)

    def url(self, path: str) -> str:
        """The full URL of `path` on this server."""
        return str(self.server.make_url(path))

    def requests_to(self, path: str) -> list[SeenRequest]:
        """The requests the server saw for `path`, oldest first."""
        return [entry for entry in self.seen if entry["path"] == path]

    async def handler(self, request: web.Request) -> web.Response:
        """Record the request, then answer it."""
        form: dict[str, str] = {}
        if request.method == "POST":
            for key, value in (await request.post()).items():
                form[key] = str(value)
        self.seen.append({
            "method": request.method,
            "path": request.path,
            "headers": dict(request.headers),
            "query": dict(request.query),
            "form": form,
            "time": time.monotonic(),
        })

        # The token grant hands out a new access and refresh token each time, the way Pixiv does.
        if request.path == "/auth/token" and len(self.replies.get("/auth/token", [])) == 0:
            self.logins += 1
            data: dict[str, Any] = {
                "access_token": f"access-{self.logins}",
                "expires_in": 3600,
                "token_type": "bearer",
                "scope": "",
                "refresh_token": f"refresh-{self.logins}",
                "user": {"account": "tester", "id": "1"},
            }
            return web.json_response(data=data)

        queued: list[ScriptedReply] = self.replies.get(request.path, [])
        if len(queued) == 0:
            return web.Response(status=500, text=f"Nothing queued for {request.path}")

        reply: ScriptedReply = queued.pop(0)
        return web.Response(status=reply["status"], body=reply["body"], headers=reply.get("headers"))


class LocalPixiv(Pixiv):
    """A :class:`Pixiv` pointed at the scripted server, with short rate limit waits."""

    _retry_after_default: ClassVar[float] = 0.2
    _retry_after_limit: ClassVar[float] = 0.3


@pytest.fixture
async def server() -> AsyncIterator[ScriptedServer]:
    """A running scripted server, closed after the test."""
    scripted = ScriptedServer()
    await scripted.server.start_server()
    LocalPixiv.APP_HOST = scripted.url("")
    LocalPixiv.AUTH_URL = scripted.url("/auth/token")
    yield scripted
    await scripted.server.close()


@pytest.fixture
async def pixiv(server: ScriptedServer) -> AsyncIterator[LocalPixiv]:  # noqa: ARG001 # The server has to be up first.
    """A client with no gap between requests, closed after the test."""
    client = LocalPixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0)
    yield client
    await client.close()


async def test_login_on_first_request(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """The first request logs in, sends the bearer token and keeps the new refresh token."""
    server.queue(path="/v1/illust/detail", body={"illust": {"id": 5}})
    res = await pixiv.illust_detail(illust_id=5)

    assert res["illust"]["id"] == 5
    grant: SeenRequest = server.requests_to("/auth/token")[0]
    assert grant["form"]["grant_type"] == "refresh_token"
    assert grant["form"]["refresh_token"] == "refresh-0"
    assert "Authorization" not in grant["headers"]
    assert server.requests_to("/v1/illust/detail")[0]["headers"]["Authorization"] == "Bearer access-1"
    assert server.requests_to("/v1/illust/detail")[0]["query"] == {"illust_id": "5"}
    assert pixiv._params.refresh_token == "refresh-1"  # pyright: ignore[reportPrivateUsage]


async def test_token_reused(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A valid access token is used again without a second login."""
    server.queue(path="/v1/illust/detail", body={"illust": {"id": 1}})
    server.queue(path="/v1/illust/detail", body={"illust": {"id": 2}})
    await pixiv.illust_detail(illust_id=1)
    await pixiv.illust_detail(illust_id=2)

    assert server.logins == 1


async def test_401_logs_in_again(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 401 forces a new login, then the request is sent once more with the new token."""
    server.queue(path="/v1/user/detail", status=401, body={"error": {"message": "expired"}})
    server.queue(path="/v1/user/detail", body={"user": {"id": 11}})
    res = await pixiv.user_detail(user_id=11)

    assert res["user"]["id"] == 11
    assert server.logins == 2
    sent: list[SeenRequest] = server.requests_to("/v1/user/detail")
    assert [entry["headers"]["Authorization"] for entry in sent] == ["Bearer access-1", "Bearer access-2"]
    assert sent[0]["query"] == {"user_id": "11", "filter": "for_ios"}


async def test_invalid_grant_logs_in_again(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 400 carrying `invalid_grant` is handled like a 401."""
    message: str = "Error occurred at the OAuth process. Please check your Access Token to fix this. Error Message: invalid_grant"
    server.queue(path="/v1/user/detail", status=400, body={"error": {"message": message}})
    server.queue(path="/v1/user/detail", body={"user": {"id": 11}})
    await pixiv.user_detail(user_id=11)

    assert server.logins == 2


async def test_second_401_raises(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 401 after the new login is raised, so a bad token doesn't loop."""
    server.queue(path="/v1/user/detail", status=401)
    server.queue(path="/v1/user/detail", status=401)
    with pytest.raises(PixivAPINetworkError) as error:
        await pixiv.user_detail(user_id=11)

    assert error.value.status == 401
    assert server.logins == 2


async def test_refused_refresh_token(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A refused refresh token raises :class:`PixivAPIAuthError`."""
    server.queue(path="/auth/token", status=400, body={"has_error": True, "errors": {"system": {"message": "invalid_grant"}}})
    with pytest.raises(PixivAPIAuthError) as error:
        await pixiv.user_detail(user_id=11)

    assert error.value.status == 400


async def test_429_waits_for_retry_after(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 429 waits for `Retry-After`, capped by the limit, then sends the request again."""
    server.queue(path="/v1/user/illusts", status=429, headers={"Retry-After": "999"})
    server.queue(path="/v1/user/illusts", body={"illusts": [], "next_url": None})
    res = await pixiv.user_illusts(user_id=11, content_type=ContentType.manga)

    assert res["next_url"] is None
    sent: list[SeenRequest] = server.requests_to("/v1/user/illusts")
    assert len(sent) == 2
    assert sent[0]["query"] == {"user_id": "11", "type": "manga", "filter": "for_ios"}
    # The 999 second header is held to the 0.3 second limit.
    gap: float = sent[1]["time"] - sent[0]["time"]
    assert 0.3 <= gap < 2


async def test_429_without_retry_after(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 429 without `Retry-After` waits the default."""
    server.queue(path="/v1/user/illusts", status=429)
    server.queue(path="/v1/user/illusts", body={"illusts": [], "next_url": None})
    await pixiv.user_illusts(user_id=11)

    sent: list[SeenRequest] = server.requests_to("/v1/user/illusts")
    assert 0.2 <= sent[1]["time"] - sent[0]["time"] < 2


async def test_rate_limit_403(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A 403 with Pixiv's "Rate Limit" message is waited out like a 429."""
    server.queue(path="/v1/user/illusts", status=403, body={"error": {"message": "Rate Limit"}})
    server.queue(path="/v1/user/illusts", body={"illusts": [], "next_url": None})
    await pixiv.user_illusts(user_id=11)

    assert len(server.requests_to("/v1/user/illusts")) == 2


async def test_second_429_raises(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A second 429 is raised, with its status."""
    server.queue(path="/v1/user/illusts", status=429, headers={"Retry-After": "0"})
    server.queue(path="/v1/user/illusts", status=429, headers={"Retry-After": "0"})
    with pytest.raises(PixivAPINetworkError) as error:
        await pixiv.user_illusts(user_id=11)

    assert error.value.status == 429
    assert len(server.requests_to("/v1/user/illusts")) == 2


async def test_error_object_with_200(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """Pixiv's `error` object is raised even with a 200."""
    server.queue(path="/v1/illust/detail", body={"error": {"user_message": "Page not found", "message": ""}})
    with pytest.raises(PixivAPIResponseError):
        await pixiv.illust_detail(illust_id=1)


async def test_body_not_json(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A body that isn't JSON raises :class:`PixivAPIResponseError`."""
    server.queue(path="/v1/illust/detail", body=b"<html></html>")
    with pytest.raises(PixivAPIResponseError):
        await pixiv.illust_detail(illust_id=1)


async def test_next_url(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A full `next_url` is sent as it is."""
    server.queue(path="/v1/user/illusts", body={"illusts": [], "next_url": None})
    await pixiv.request(endpoint=server.url("/v1/user/illusts?user_id=11&type=illust&offset=30"))

    assert server.requests_to("/v1/user/illusts")[0]["query"]["offset"] == "30"


async def test_download_referer(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """An image is fetched with Pixiv's `Referer`, without a login or a bearer token."""
    server.queue(path="/img/1_p0.jpg", body=b"\xff\xd8image")
    image: bytes = await pixiv.download(url=server.url("/img/1_p0.jpg"))

    assert image == b"\xff\xd8image"
    sent: SeenRequest = server.requests_to("/img/1_p0.jpg")[0]
    assert sent["headers"]["Referer"] == "https://www.pixiv.net/"
    assert "Authorization" not in sent["headers"]
    assert server.logins == 0


async def test_download_refused(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """A refused image raises :class:`PixivAPINetworkError` with the status."""
    server.queue(path="/img/1_p0.jpg", status=403, body=b"Forbidden")
    with pytest.raises(PixivAPINetworkError) as error:
        await pixiv.download(url=server.url("/img/1_p0.jpg"))

    assert error.value.status == 403


async def test_request_delay(server: ScriptedServer, pixiv: LocalPixiv) -> None:
    """Two requests start at least `request_delay` apart."""
    pixiv.request_delay = 0.3
    server.queue(path="/img/a.jpg", body=b"a")
    server.queue(path="/img/b.jpg", body=b"b")
    await pixiv.download(url=server.url("/img/a.jpg"))
    await pixiv.download(url=server.url("/img/b.jpg"))

    gap: float = server.requests_to("/img/b.jpg")[0]["time"] - server.requests_to("/img/a.jpg")[0]["time"]
    assert gap >= 0.29


async def test_connection_error() -> None:
    """A connection that fails raises :class:`PixivAPINetworkError` with no status."""
    # Port 1 on 127.0.0.1 has nothing listening, so the connection is refused at once.
    async with Pixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0) as pixiv:
        with pytest.raises(PixivAPINetworkError) as error:
            await pixiv.download(url="http://127.0.0.1:1/img.jpg")

    assert error.value.status is None


async def test_close_own_session() -> None:
    """The session the client made is closed by :meth:`close`."""
    async with Pixiv(params=APIParams(refresh_token="refresh-0")) as pixiv:
        session: aiohttp.ClientSession = pixiv._get_session()  # pyright: ignore[reportPrivateUsage]

    assert session.closed is True


async def test_close_leaves_passed_session() -> None:
    """A session passed in stays open after :meth:`close`."""
    async with aiohttp.ClientSession() as session:
        async with Pixiv(params=APIParams(refresh_token="refresh-0"), session=session):
            pass

        assert session.closed is False


def test_from_ini() -> None:
    """`from_ini` reads the refresh token and `REQUEST_DELAY`, and falls back to the defaults."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        path: Path = Path(folder).joinpath("local.ini")
        path.write_text("[PIXIV]\nREFRESH_TOKEN = refresh-0\nREQUEST_DELAY = 2.5\n", encoding="utf-8")
        pixiv: Pixiv = Pixiv.from_ini(path=path)

    assert pixiv._params.refresh_token == "refresh-0"  # pyright: ignore[reportPrivateUsage]
    assert pixiv._params.client_id == APIParams.client_id  # pyright: ignore[reportPrivateUsage]
    assert pixiv.request_delay == 2.5


def test_from_ini_missing_file() -> None:
    """A missing `.ini` raises `FileNotFoundError`."""
    with pytest.raises(FileNotFoundError):
        Pixiv.from_ini(path=Path(__file__).parent.joinpath("missing.ini"))


async def test_token_file_saved(server: ScriptedServer) -> None:  # noqa: ARG001 # The server has to be up first.
    """A new refresh token is saved to `token_path`, readable by our user only, with the hash of the starting token."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        token_path: Path = Path(folder).joinpath(".pixiv_token.json")
        async with LocalPixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0, token_path=token_path) as pixiv:
            await pixiv.login()

        saved: dict[str, str] = json.loads(token_path.read_bytes())
        mode: int = token_path.stat().st_mode & 0o777
        leftover: bool = token_path.with_name(token_path.name + ".tmp").exists()

    assert saved["refresh_token"] == "refresh-1"
    assert saved["seed_hash"] == hashlib.sha256(b"refresh-0").hexdigest()
    assert mode == 0o600
    assert leftover is False


async def test_token_file_loaded(server: ScriptedServer) -> None:
    """A file saved from the same starting refresh token is used for the login, and the next save keeps its hash."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        token_path: Path = Path(folder).joinpath(".pixiv_token.json")
        seed_hash: str = hashlib.sha256(b"refresh-0").hexdigest()
        token_path.write_text(json.dumps({"seed_hash": seed_hash, "refresh_token": "refresh-9"}), encoding="utf-8")
        async with LocalPixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0, token_path=token_path) as pixiv:
            await pixiv.login()

        saved: dict[str, str] = json.loads(token_path.read_bytes())

    assert server.requests_to("/auth/token")[0]["form"]["refresh_token"] == "refresh-9"
    assert saved == {"seed_hash": seed_hash, "refresh_token": "refresh-1"}


async def test_token_file_other_seed(server: ScriptedServer) -> None:
    """A file saved from another starting refresh token is ignored, and the login sends `params` instead."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        token_path: Path = Path(folder).joinpath(".pixiv_token.json")
        seed_hash: str = hashlib.sha256(b"refresh-old").hexdigest()
        token_path.write_text(json.dumps({"seed_hash": seed_hash, "refresh_token": "refresh-9"}), encoding="utf-8")
        async with LocalPixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0, token_path=token_path) as pixiv:
            await pixiv.login()

        saved: dict[str, str] = json.loads(token_path.read_bytes())

    assert server.requests_to("/auth/token")[0]["form"]["refresh_token"] == "refresh-0"
    assert saved["seed_hash"] == hashlib.sha256(b"refresh-0").hexdigest()


def test_token_file_broken() -> None:
    """A token file that isn't JSON, or holds no refresh token, is ignored."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        token_path: Path = Path(folder).joinpath(".pixiv_token.json")
        token_path.write_text("not json", encoding="utf-8")
        not_json: Pixiv = Pixiv(params=APIParams(refresh_token="refresh-0"), token_path=token_path)
        token_path.write_text(json.dumps({"seed_hash": hashlib.sha256(b"refresh-0").hexdigest()}), encoding="utf-8")
        no_token: Pixiv = Pixiv(params=APIParams(refresh_token="refresh-0"), token_path=token_path)

    assert not_json._params.refresh_token == "refresh-0"  # pyright: ignore[reportPrivateUsage]
    assert no_token._params.refresh_token == "refresh-0"  # pyright: ignore[reportPrivateUsage]


def test_from_ini_token_file() -> None:
    """`TOKEN_FILE` in the `.ini` sets `token_path`, relative to the `.ini` file's folder."""
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        path: Path = Path(folder).joinpath("local.ini")
        path.write_text("[PIXIV]\nREFRESH_TOKEN = refresh-0\nTOKEN_FILE = .pixiv_token.json\n", encoding="utf-8")
        pixiv: Pixiv = Pixiv.from_ini(path=path)

    assert pixiv.token_path == Path(folder).joinpath(".pixiv_token.json")


async def test_token_file_save_fails(server: ScriptedServer) -> None:  # noqa: ARG001 # The server has to be up first.
    """A token file that can't be written is logged, and the login still keeps the new refresh token."""
    token_path: Path = Path(__file__).parent.joinpath("missing_folder", ".pixiv_token.json")
    async with LocalPixiv(params=APIParams(refresh_token="refresh-0"), request_delay=0, token_path=token_path) as pixiv:
        token = await pixiv.login()

    assert token.refresh_token == "refresh-1"
    assert pixiv._params.refresh_token == "refresh-1"  # pyright: ignore[reportPrivateUsage]
    assert token_path.parent.exists() is False
