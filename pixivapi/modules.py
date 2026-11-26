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
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Self

    from ._types import AuthResponse, AuthUser

__all__ = ("APIParams", "AuthToken")

# The iOS client credentials. These are compiled into the app and identical for every user;
# they are not issued per developer. Overridable via `APIParams` if Pixiv ever rotates them.
CLIENT_ID = "MOBrBDS8blbauoSck0ZfDbtuzpyT"
CLIENT_SECRET = "lsACyCD94FhDUtGTXi3QzcFE2uU1hqtDaKeqrdwj"
CLIENT_HASH_SECRET = "28c1fdd170a5204386cb1313c7077b34f83e4aaf4aa829ce78c231e05b0bae2c"

# Client identity defaults. Shared by `APIParams` and `Base.get_auth_headers`.
DEFAULT_USER_AGENT = "PixivIOSApp/7.13.3 (iOS 14.6; iPhone13,2)"
DEFAULT_APP_OS = "ios"
DEFAULT_APP_OS_VERSION = "14.6"
DEFAULT_LANGUAGE = "en_US"


@dataclass
class APIParams:
    """A class to hold the login information and client identity for the Pixiv app API.

    .. note::
        The :attr:`refresh_token` is obtained once, out of band, via a browser OAuth PKCE flow.
        Pixiv gates password login behind a captcha, so there is no headless way to mint one.


    Attributes
    ----------
    refresh_token: :class:`str`
        The long lived token used to mint access tokens.
    client_id: :class:`str`
        The iOS app client id, by default the shipped constant.
    client_secret: :class:`str`
        The iOS app client secret, by default the shipped constant.
    hash_secret: :class:`str`
        The static salt used to build the ``X-Client-Hash`` header, by default the shipped constant.
    user_agent: :class:`str`
        The ``User-Agent`` sent with every request, by default an iOS app string.
    app_os: :class:`str`
        The ``App-OS`` header value, by default "ios".
    app_os_version: :class:`str`
        The ``App-OS-Version`` header value, by default "14.6".
    language: :class:`str`
        The ``Accept-Language`` header value. Controls tag translation, by default "en_US".

    """

    refresh_token: str
    client_id: str = CLIENT_ID
    client_secret: str = CLIENT_SECRET
    hash_secret: str = CLIENT_HASH_SECRET
    user_agent: str = DEFAULT_USER_AGENT
    app_os: str = DEFAULT_APP_OS
    app_os_version: str = DEFAULT_APP_OS_VERSION
    language: str = DEFAULT_LANGUAGE


@dataclass
class AuthToken:
    """Stores the access token minted by ``POST /auth/token`` and tracks its expiry.

    .. note::
        Pixiv returns a fresh :attr:`refresh_token` alongside every access token. Persist it;
        the one you started with is not guaranteed to stay valid indefinitely.


    Attributes
    ----------
    access_token: :class:`str`
        The bearer token for the ``Authorization`` header.
    refresh_token: :class:`str`
        The replacement refresh token returned with this grant.
    expires_in: :class:`int`
        Lifetime in seconds as reported by Pixiv, typically 3600.
    expires_at: :class:`datetime.datetime`
        Wall clock expiry, computed on creation.
    user: :class:`AuthUser`
        The account block returned with the grant.

    """

    access_token: str
    refresh_token: str
    expires_in: int
    expires_at: datetime.datetime
    user: AuthUser = field(repr=False)

    @classmethod
    def from_response(cls, data: AuthResponse, *, leeway: int = 60) -> Self:
        """Build an :class:`AuthToken` from a raw ``/auth/token`` payload.

        Parameters
        ----------
        data: :class:`AuthResponse`
            The decoded JSON body of the token request.
        leeway: :class:`int`, optional
            Seconds shaved off the reported lifetime to avoid racing the expiry, by default 60.

        Returns
        -------
        :class:`AuthToken`
            The populated token.

        """
        expires_in: int = data["expires_in"]
        return cls(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_in=expires_in,
            expires_at=datetime.datetime.now(tz=datetime.UTC) + datetime.timedelta(seconds=expires_in - leeway),
            user=data["user"],
        )

    @property
    def expired(self) -> bool:
        """Whether :attr:`expires_at` has passed.

        Returns
        -------
        :class:`bool`
            ``True`` when the token needs replacing.

        """
        return datetime.datetime.now(tz=datetime.UTC) >= self.expires_at

    def __repr__(self) -> str:
        return f"User: {self.user['account']} | Expires: {self.expires_at.isoformat()}"
