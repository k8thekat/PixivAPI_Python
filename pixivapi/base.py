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

import asyncio
import datetime
import hashlib
import json
import logging
import time
from configparser import ConfigParser
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, Optional, TypedDict, cast

import aiohttp

from .errors import PixivAPIAuthError, PixivAPINetworkError, PixivAPIResponseError
from .modules import (
    CLIENT_HASH_SECRET,
    DEFAULT_APP_OS,
    DEFAULT_APP_OS_VERSION,
    DEFAULT_LANGUAGE,
    DEFAULT_REQUEST_DELAY,
    DEFAULT_USER_AGENT,
    APIParams,
    AuthToken,
)

if TYPE_CHECKING:
    from types import TracebackType
    from typing import Self

    from ._types import AuthResponse

__all__ = ("Base",)

LOGGER: logging.Logger = logging.getLogger(__name__)


class _TokenFileData(TypedDict):
    """The JSON structure of the file at :attr:`Base.token_path`."""

    seed_hash: str
    "The sha256 of the refresh token the client was made with. A client made with a different refresh token ignores the file."
    refresh_token: str
    "The latest refresh token Pixiv sent."


class Base:
    """The credentials, the `aiohttp` session, and the login and request handling for the Pixiv app API.

    The endpoint methods live on :class:`~pixivapi.Pixiv`, which is the class to use.

    - Logs in on the first request, and again whenever the access token runs out.
    - Leaves `request_delay` seconds between two requests, as Pixiv publishes no rate limit.
    - On a rate limit waits once, for the `Retry-After` header or 30 seconds, then sends the request again.
    - Pixiv's rate limit is a 429, or a 403 with its "Rate Limit" message.

    .. warning::
        Pixiv may send a new refresh token with a login. :meth:`login` stores it on :class:`APIParams`, but never writes
        it back to your `.ini`. Set `token_path` to save it to a file.

    Parameters
    ----------
    params : :class:`APIParams`
        The refresh token and client identity.
    session : Optional[:class:`aiohttp.ClientSession`], optional
        An existing session to send the requests with, by default None.\n
        - When None, the class makes its own session and :meth:`close` closes it.
        - A session passed in is left open by :meth:`close`.
    request_delay : :class:`float`, optional
        The fewest seconds between the start of two requests, by default 1.0.
    token_path : Optional[:class:`Path`], optional
        The file to keep the latest refresh token in, by default None to keep it in memory only.\n
        - :meth:`login` writes a new refresh token there, readable by your user only.
        - A saved token replaces the one on `params`, unless `params` holds a different token than when the file was
          written, eg. after a new browser login.

    Attributes
    ----------
    request_delay : :class:`float`
        The fewest seconds between the start of two requests.
    token : Optional[:class:`AuthToken`]
        The current access token, or `None` before the first :meth:`login`.
    token_path : Optional[:class:`Path`]
        The file the latest refresh token is kept in, or `None` to keep it in memory only.

    """

    APP_HOST: ClassVar[str] = "https://app-api.pixiv.net"
    AUTH_URL: ClassVar[str] = "https://oauth.secure.pixiv.net/auth/token"
    # How long we wait on a 429 without a `Retry-After` header, and the longest wait we take from that header.
    _retry_after_default: ClassVar[float] = 30.0
    _retry_after_limit: ClassVar[float] = 300.0

    _last_request: float
    _owns_session: bool
    _params: APIParams
    _request_lock: asyncio.Lock
    _seed_hash: str
    _session: Optional[aiohttp.ClientSession]
    request_delay: float
    token: Optional[AuthToken]
    token_path: Optional[Path]

    def __init__(  # noqa: D107
        self,
        params: APIParams,
        session: Optional[aiohttp.ClientSession] = None,
        *,
        request_delay: float = DEFAULT_REQUEST_DELAY,
        token_path: Optional[Path] = None,
    ) -> None:
        self._params = params
        self._session = session
        self._owns_session = session is None
        self._last_request = 0.0
        self._request_lock = asyncio.Lock()
        self._seed_hash = hashlib.sha256(params.refresh_token.encode()).hexdigest()
        self.request_delay = request_delay
        self.token = None
        self.token_path = token_path

        if token_path is not None:
            self._load_refresh_token(path=token_path)

    async def __aenter__(self) -> Self:  # noqa: D105
        return self

    async def __aexit__(  # noqa: D105
        self,
        exc_type: Optional[type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        await self.close()

    @classmethod
    def from_ini(
        cls,
        # path: Path = Path("./local.ini"),
        path: Path = Path("./.local.ini"),
        section: str = "PIXIV",
        session: Optional[aiohttp.ClientSession] = None,
        token_path: Optional[Path] = None,
    ) -> Self:
        """Create the class from a local `.ini` file.

        Only `REFRESH_TOKEN` is required. Every other option falls back to the defaults on :class:`APIParams`, and
        `REQUEST_DELAY` to 1.0 seconds.

        - `TOKEN_FILE` sets `token_path`, relative to the `.ini` file's folder.

        Parameters
        ----------
        path : :class:`Path`, optional
            The `.ini` file to read, by default `./.local.ini`.
        section : :class:`str`, optional
            The section holding the options, by default "PIXIV".
        session : Optional[:class:`aiohttp.ClientSession`], optional
            An existing session to send the requests with, by default None.
        token_path : Optional[:class:`Path`], optional
            The file to keep the latest refresh token in, by default None to use `TOKEN_FILE` from the `.ini`.\n
            - See `token_path` on :class:`Base`.

        Returns
        -------
        Self
            The class, ready to send requests.

        Raises
        ------
        FileNotFoundError
            If the `path` does not exist.
        configparser.NoSectionError
            If the file has no `section`.
        configparser.NoOptionError
            If the `section` has no `REFRESH_TOKEN`.

        """
        if path.is_file() is False:
            msg = f"Failed to load file. | Path: {path.as_posix()}"
            raise FileNotFoundError(msg)

        settings = ConfigParser()
        settings.read(filenames=path.as_posix())
        params = APIParams(
            refresh_token=settings.get(section=section, option="REFRESH_TOKEN"),
            client_id=settings.get(section=section, option="CLIENT_ID", fallback=APIParams.client_id),
            client_secret=settings.get(section=section, option="CLIENT_SECRET", fallback=APIParams.client_secret),
            hash_secret=settings.get(section=section, option="HASH_SECRET", fallback=APIParams.hash_secret),
            user_agent=settings.get(section=section, option="USER_AGENT", fallback=APIParams.user_agent),
            app_os=settings.get(section=section, option="APP_OS", fallback=APIParams.app_os),
            app_os_version=settings.get(section=section, option="APP_OS_VERSION", fallback=APIParams.app_os_version),
            language=settings.get(section=section, option="LANGUAGE", fallback=APIParams.language),
        )
        request_delay: float = settings.getfloat(section=section, option="REQUEST_DELAY", fallback=DEFAULT_REQUEST_DELAY)
        token_file: str = settings.get(section=section, option="TOKEN_FILE", fallback="")
        if token_path is None and token_file:
            token_path = path.parent.joinpath(token_file)
        return cls(params=params, session=session, request_delay=request_delay, token_path=token_path)

    @staticmethod
    def get_auth_headers(params: Optional[APIParams] = None, access_token: Optional[str] = None) -> dict[str, str]:
        """Build the headers the app API expects, with the time based `X-Client-Time` and `X-Client-Hash` pair.

        Works with no instance and no credentials, `Base.get_auth_headers()` returns the headers for a request without a
        login.

        .. note::
            `X-Client-Hash` is an md5 of `X-Client-Time` plus a fixed salt from the iOS app. The salt is an integrity
            check that ships inside the app. It hasn't changed in years.

        Parameters
        ----------
        params : Optional[:class:`APIParams`], optional
            The client identity to send, by default None for the defaults on :class:`APIParams`.
        access_token : Optional[:class:`str`], optional
            The token for the `Authorization` header, by default None to leave the header out.

        Returns
        -------
        dict[:class:`str`, :class:`str`]
            The headers, valid at the moment of the call.

        """
        client_time: str = datetime.datetime.now(tz=datetime.UTC).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        hash_secret: str = CLIENT_HASH_SECRET if params is None else params.hash_secret
        headers: dict[str, str] = {
            "User-Agent": DEFAULT_USER_AGENT if params is None else params.user_agent,
            "App-OS": DEFAULT_APP_OS if params is None else params.app_os,
            "App-OS-Version": DEFAULT_APP_OS_VERSION if params is None else params.app_os_version,
            "Accept-Language": DEFAULT_LANGUAGE if params is None else params.language,
            "Referer": "https://app-api.pixiv.net/",
            "X-Client-Time": client_time,
            "X-Client-Hash": hashlib.md5((client_time + hash_secret).encode(), usedforsecurity=False).hexdigest(),
        }
        if access_token is not None:
            headers["Authorization"] = f"Bearer {access_token}"
        return headers

    async def close(self) -> None:
        """Close the session, if this class made it.

        |coro|

        """
        if self._session is not None and self._owns_session is True:
            await self._session.close()
            self._session = None

    async def login(self, *, force: bool = False) -> AuthToken:
        """Exchange the refresh token for an access token.

        |coro|

        :meth:`request` calls this by itself, so there's no need to call it first.

        - A new refresh token is saved to :attr:`token_path`, when it's set.
        - A failed save is only logged. The client keeps the new refresh token in memory.

        Parameters
        ----------
        force : :class:`bool`, optional
            If `True`, log in again even when the current access token is still valid, by default False.

        Returns
        -------
        :class:`AuthToken`
            The current access token.

        Raises
        ------
        PixivAPIAuthError
            If Pixiv refuses the refresh token.
        PixivAPIResponseError
            If the token response is not JSON.
        PixivAPINetworkError
            If no response arrived, eg. the connection dropped or timed out.

        """
        if force is False and self.token is not None and self.token.expired is False:
            return self.token

        data: dict[str, str] = {
            "client_id": self._params.client_id,
            "client_secret": self._params.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self._params.refresh_token,
            "include_policy": "true",
        }
        status, body = await self._send(url=self.AUTH_URL, headers=self.get_auth_headers(params=self._params), method="POST", data=data)
        if not 200 <= status < 300:
            raise PixivAPIAuthError(status=status, reason=body.decode(errors="replace"))

        try:
            res: AuthResponse = json.loads(body)
        except ValueError as e:
            raise PixivAPIResponseError(url=self.AUTH_URL, reason=str(e)) from e

        self.token = AuthToken.from_response(data=res)
        # Pixiv may send a new refresh token with a login, so we keep our params in step.
        previous_token: str = self._params.refresh_token
        self._params.refresh_token = self.token.refresh_token
        LOGGER.debug("<%s.%s> | Logged in. | Token: %r", __class__.__name__, "login", self.token)
        if self.token_path is not None and self.token.refresh_token != previous_token:
            self._save_refresh_token(path=self.token_path)
        return self.token

    def _load_refresh_token(self, path: Path) -> None:
        """Swap in the refresh token saved at `path`, if the file was saved from the refresh token `params` holds.

        A file saved from a different refresh token is ignored, eg. after a new browser login.
        """
        if path.is_file() is False:
            return
        try:
            res: Any = json.loads(path.read_bytes())
        except ValueError:
            LOGGER.warning("<%s.%s> | Token file is not JSON, ignoring it. | Path: %s", __class__.__name__, "_load_refresh_token", path)
            return

        # We check the shape first, in case the file was edited by hand.
        data: dict[str, Any] = cast("dict[str, Any]", res) if isinstance(res, dict) else {}
        refresh_token: Any = data.get("refresh_token")
        if isinstance(refresh_token, str) is False or len(refresh_token) == 0:
            LOGGER.warning(
                "<%s.%s> | Token file has no refresh token, ignoring it. | Path: %s", __class__.__name__, "_load_refresh_token", path
            )
            return
        if data.get("seed_hash") != self._seed_hash:
            LOGGER.info(
                "<%s.%s> | Token file was saved from another refresh token, ignoring it. | Path: %s",
                __class__.__name__,
                "_load_refresh_token",
                path,
            )
            return
        self._params.refresh_token = refresh_token
        LOGGER.debug("<%s.%s> | Loaded the refresh token. | Path: %s", __class__.__name__, "_load_refresh_token", path)

    def _save_refresh_token(self, path: Path) -> None:
        data: _TokenFileData = {"seed_hash": self._seed_hash, "refresh_token": self._params.refresh_token}
        # We write a temp file only our user can read, then move it over the old one.
        # That way a crash never leaves half a token.
        temp: Path = path.with_name(path.name + ".tmp")
        try:
            temp.unlink(missing_ok=True)
            temp.touch(mode=0o600, exist_ok=False)
            with temp.open(mode="w", encoding="utf-8") as file:
                file.write(json.dumps(data, indent=4))
            temp.replace(path)
        except OSError as e:
            LOGGER.error(
                "<%s.%s> | Failed to save the refresh token. | Path: %s | Error: %s",
                __class__.__name__,
                "_save_refresh_token",
                path,
                repr(e),
            )
            return
        LOGGER.debug("<%s.%s> | Saved the refresh token. | Path: %s", __class__.__name__, "_save_refresh_token", path)

    async def request(
        self,
        endpoint: str,
        method: Literal["GET", "POST"] = "GET",
        params: Optional[dict[str, Any]] = None,
        data: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Send a request to the app API and return the decoded JSON body.

        |coro|

        - Logs in first when there's no access token, or it has run out.
        - When Pixiv refuses the access token, logs in again and sends the request once more.
        - On a 429 waits once, then sends the request again, see :class:`Base`.

        Parameters
        ----------
        endpoint : :class:`str`
            A path on :attr:`APP_HOST`, eg. `v1/illust/detail`, or a full URL.\n
            - A `next_url` from a list response is a full URL, and passing it here gets the next page.
        method : Literal["GET", "POST"], optional
            The HTTP method, by default "GET".
        params : Optional[dict[:class:`str`, :class:`Any`]], optional
            The query parameters, by default None.\n
            - A `None` value leaves its parameter out.
        data : Optional[dict[:class:`str`, :class:`Any`]], optional
            The form body for a POST endpoint, by default None.

        Returns
        -------
        :class:`Any`
            The decoded JSON body, or `None` when the body is empty.\n
            - Pixiv answers some POST endpoints with an empty body, eg. `v1/user/follow/add`.

        Raises
        ------
        PixivAPINetworkError
            **403** - If Pixiv still answers with its "Rate Limit" message after one wait and retry.\n
            **429** - If Pixiv is still rate limiting after one wait and retry.\n
            If the response status is not 2xx.\n
            If no response arrived, eg. the connection dropped or timed out.
        PixivAPIResponseError
            If the body is not JSON.\n
            If the body carries Pixiv's `error` object.
        PixivAPIAuthError
            If Pixiv refuses the refresh token on a login.

        """
        url: str = endpoint if endpoint.startswith("http") else f"{self.APP_HOST}/{endpoint.lstrip('/')}"
        token: AuthToken = await self.login()
        status, body = await self._send(
            url=url,
            headers=self.get_auth_headers(params=self._params, access_token=token.access_token),
            method=method,
            params=self._clean_params(params=params),
            data=self._clean_params(params=data),
        )

        # Pixiv no longer takes our access token, so we log in again and send it once more.
        if status == 401 or (status == 400 and b"invalid_grant" in body):
            LOGGER.debug("<%s.%s> | Access token refused, logging in again. | Status: %s", __class__.__name__, "request", status)
            token = await self.login(force=True)
            status, body = await self._send(
                url=url,
                headers=self.get_auth_headers(params=self._params, access_token=token.access_token),
                method=method,
                params=self._clean_params(params=params),
                data=self._clean_params(params=data),
            )

        if not 200 <= status < 300:
            raise PixivAPINetworkError(status=status, url=url, reason=body.decode(errors="replace"))
        if len(body.strip()) == 0:
            return None

        try:
            res: Any = json.loads(body)
        except ValueError as e:
            raise PixivAPIResponseError(url=url, reason=str(e)) from e

        # Pixiv sends its `error` object with a 200 as readily as with a 4xx, so the status alone isn't enough.
        error: Any = cast("dict[str, Any]", res).get("error") if isinstance(res, dict) else None
        if error:
            raise PixivAPIResponseError(url=url, reason=str(error))
        # The `isinstance` above leaves pyright reading `res` as a partly unknown dict.
        return cast("Any", res)

    @staticmethod
    def _clean_params(params: Optional[dict[str, Any]]) -> Optional[dict[str, str]]:
        """Drop the `None` values and turn the rest into the strings `aiohttp` sends."""
        if params is None:
            return None

        cleaned: dict[str, str] = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, Enum):
                cleaned[key] = str(value.value)
            elif isinstance(value, bool):
                cleaned[key] = "true" if value is True else "false"
            else:
                cleaned[key] = str(value)
        return cleaned

    def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
            self._owns_session = True
        return self._session

    async def _send(
        self,
        url: str,
        *,
        headers: dict[str, str],
        method: Literal["GET", "POST"] = "GET",
        params: Optional[dict[str, str]] = None,
        data: Optional[dict[str, str]] = None,
    ) -> tuple[int, bytes]:
        """Send a request, keeping to `request_delay`, with a single wait and retry on a rate limit.

        Only a rate limit is handled here. Every other status goes back to the caller to check.

        Returns
        -------
        tuple[:class:`int`, :class:`bytes`]
            The response status and the raw body.

        Raises
        ------
        PixivAPINetworkError
            If no response arrived, eg. the connection dropped or timed out.

        """
        session: aiohttp.ClientSession = self._get_session()
        status: int = 0
        body: bytes = b""
        # The first try, then one more after a rate limit.
        for attempt in range(2):
            # We hold the lock while we wait, so requests sent together still go out `request_delay` apart.
            async with self._request_lock:
                wait: float = self._last_request + self.request_delay - time.monotonic()
                if wait > 0:
                    await asyncio.sleep(wait)
                self._last_request = time.monotonic()

            try:
                async with session.request(method=method, url=url, params=params, data=data, headers=headers) as res:
                    status = res.status
                    body = await res.read()
                    retry_after: Optional[str] = res.headers.get("Retry-After")
            except (aiohttp.ClientError, TimeoutError) as e:
                raise PixivAPINetworkError(status=None, url=url, reason=repr(e)) from e

            # Other clients report Pixiv answering a rate limit with a 403 and a "Rate Limit" message, besides a 429.
            rate_limited: bool = status == 429 or (status == 403 and b"Rate Limit" in body)
            if rate_limited is False or attempt == 1:
                break

            # `Retry-After` may also be an HTTP date, which we don't read, so that gets our default.
            delay: float = self._retry_after_default
            if retry_after is not None and retry_after.isdigit():
                delay = min(float(retry_after), self._retry_after_limit)
            LOGGER.warning("<%s.%s> | Rate limited, waiting to retry. | Status: %s | Wait: %s", __class__.__name__, "_send", status, delay)
            await asyncio.sleep(delay)
        return status, body
