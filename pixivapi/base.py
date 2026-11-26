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

import datetime
import hashlib
import logging
from configparser import ConfigParser
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal

import aiohttp

from .errors import PixivAPIAuthError, PixivAPINetworkError, PixivAPIResponseError
from .modules import (
    CLIENT_HASH_SECRET,
    DEFAULT_APP_OS,
    DEFAULT_APP_OS_VERSION,
    DEFAULT_LANGUAGE,
    DEFAULT_USER_AGENT,
    APIParams,
    AuthToken,
)

if TYPE_CHECKING:
    from types import TracebackType
    from typing import Self

__all__ = ("Base",)

LOGGER: logging.Logger = logging.getLogger("pixivapi.base")


class Base:
    """Handles credentials, the ``aiohttp`` session and the auth/request plumbing for the Pixiv app API.

    No endpoint methods live here. Subclass it, or hold one as an attribute, and build your
    endpoint groups on top of :meth:`request`.

    .. note::
        The access token lives for an hour. :meth:`request` refreshes it on demand, so you never
        need to call :meth:`login` yourself unless you want the token eagerly.


    .. warning::
        Pixiv returns a new refresh token with every grant. Read it back off :attr:`token` and
        persist it if you are running long lived.


    Parameters
    ----------
    params: :class:`APIParams`
        The prebuilt class holding the refresh token and client identity.
    session: :class:`aiohttp.ClientSession` | None, optional
        An existing session to use. The class creates and owns one when omitted, by default None.

    Attributes
    ----------
    token: :class:`AuthToken` | None
        The current access token, or ``None`` before the first :meth:`login`.

    """

    APP_HOST: ClassVar[str] = "https://app-api.pixiv.net"
    AUTH_URL: ClassVar[str] = "https://oauth.secure.pixiv.net/auth/token"

    _params: APIParams
    _session: aiohttp.ClientSession | None
    _owns_session: bool
    token: AuthToken | None

    def __init__(self, params: APIParams, session: aiohttp.ClientSession | None = None) -> None:
        self._params = params
        self._session = session
        self._owns_session = session is None
        self.token = None

    @classmethod
    def from_ini(cls, path: Path = Path("./local.ini"), section: str = "PIXIV", session: aiohttp.ClientSession | None = None) -> Self:
        """Create the class from a local ``.ini`` file.

        Only ``REFRESH_TOKEN`` is required. Every other option falls back to the shipped defaults.

        Parameters
        ----------
        path: :class:`Path`, optional
            The ``.ini`` to read, by default ``./local.ini``.
        section: :class:`str`, optional
            The section holding the credentials, by default "PIXIV".
        session: :class:`aiohttp.ClientSession` | None, optional
            An existing session to use, by default None.

        Raises
        ------
        :exc:`FileNotFoundError`
            If ``path`` does not exist.

        Returns
        -------
        :class:`Base`
            The populated class.

        """
        if path.is_file() is False:
            msg = f"Failed to load file. | Path: {path.as_posix()}"
            raise FileNotFoundError(msg)

        settings = ConfigParser(converters={"list": lambda setting: [value.strip() for value in setting.split(",")]})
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
        return cls(params=params, session=session)

    @staticmethod
    def get_auth_headers(params: APIParams | None = None, access_token: str | None = None) -> dict[str, str]:
        """Build the headers the app API expects, including the time sensitive ``X-Client-*`` pair.

        Standalone by design; ``Base.get_auth_headers()`` with no arguments returns a valid,
        unauthenticated header set.

        .. note::
            ``X-Client-Hash`` is an md5 of the timestamp concatenated with a static salt lifted from
            the iOS binary. It is an integrity check, not a secret, and has not rotated in years.


        Parameters
        ----------
        params: :class:`APIParams` | None, optional
            Supplies the client identity. Falls back to the shipped defaults, by default None.
        access_token: :class:`str` | None, optional
            Adds the ``Authorization`` header when given, by default None.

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

    async def login(self, *, force: bool = False) -> AuthToken:
        """Exchange the refresh token for an access token.

        Parameters
        ----------
        force: :class:`bool`, optional
            Re-authenticate even when the current token is still valid, by default False.

        Raises
        ------
        :exc:`PixivAPIAuthError`
            If Pixiv rejects the credentials.

        Returns
        -------
        :class:`AuthToken`
            The current token.

        """
        if force is False and self.token is not None and self.token.expired is False:
            return self.token

        payload: dict[str, str] = {
            "client_id": self._params.client_id,
            "client_secret": self._params.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self._params.refresh_token,
            "include_policy": "true",
        }
        session: aiohttp.ClientSession = self._get_session()
        async with session.post(url=self.AUTH_URL, data=payload, headers=self.get_auth_headers(params=self._params)) as res:
            if res.status != 200:  # noqa: PLR2004
                raise PixivAPIAuthError(status=res.status, reason=await res.text())
            data = await res.json()

        self.token = AuthToken.from_response(data=data)
        # Pixiv rotates the refresh token on every grant; keep the params in step.
        self._params.refresh_token = self.token.refresh_token
        LOGGER.debug("<%s.%s> | %r", type(self).__name__, "login", self.token)
        return self.token

    async def request(
        self,
        endpoint: str,
        method: Literal["GET", "POST"] = "GET",
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> Any:  # noqa: ANN401
        """Make an authenticated request and return the decoded JSON body.

        Parameters
        ----------
        endpoint: :class:`str`
            A path relative to :attr:`APP_HOST` (eg ``v1/illust/detail``), or a full URL. Passing a
            ``next_url`` straight back in is the intended way to paginate.
        method: :class:`Literal["GET", "POST"]`, optional
            The HTTP verb, by default "GET".
        params: dict[:class:`str`, :class:`Any`] | None, optional
            Query parameters. ``None`` values are dropped, by default None.
        data: dict[:class:`str`, :class:`Any`] | None, optional
            Form body for POST endpoints, by default None.

        Raises
        ------
        :exc:`PixivAPINetworkError`
            If the response status is not 2xx.
        :exc:`PixivAPIResponseError`
            If the body is not JSON, or carries a Pixiv level ``error`` object.

        Returns
        -------
        :class:`Any`
            The decoded JSON body. Cast it to the matching ``*Response`` from ``_types``.

        """
        token: AuthToken = await self.login()
        url: str = endpoint if endpoint.startswith("http") else f"{self.APP_HOST}/{endpoint.lstrip('/')}"
        session: aiohttp.ClientSession = self._get_session()

        async with session.request(
            method=method,
            url=url,
            params=self._clean_params(params),
            data=self._clean_params(data),
            headers=self.get_auth_headers(params=self._params, access_token=token.access_token),
        ) as res:
            body: str = await res.text()
            if res.ok is False:
                raise PixivAPINetworkError(status=res.status, url=url, reason=body)
            try:
                payload = await res.json(content_type=None)
            except ValueError as e:
                raise PixivAPIResponseError(url=url, reason=str(e)) from e

        # Pixiv returns `error` with a 200 as readily as with a 4xx, so this check cannot live above.
        if isinstance(payload, dict) and payload.get("error"):
            raise PixivAPIResponseError(url=url, reason=str(payload["error"]))
        return payload

    async def close(self) -> None:
        """Close the session, but only if this class created it."""
        if self._session is not None and self._owns_session:
            await self._session.close()
            self._session = None

    def _get_session(self) -> aiohttp.ClientSession:
        """Return the active session, creating one if this class owns it."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
            self._owns_session = True
        return self._session

    @staticmethod
    def _clean_params(params: dict[str, Any] | None) -> dict[str, str] | None:
        """Drop ``None`` entries and coerce the rest into what ``aiohttp`` accepts."""
        if params is None:
            return None
        cleaned: dict[str, str] = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, Enum):
                cleaned[key] = str(value.value)
            elif isinstance(value, bool):
                cleaned[key] = "true" if value else "false"
            else:
                cleaned[key] = str(value)
        return cleaned

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()
