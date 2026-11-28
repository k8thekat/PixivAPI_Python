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

__all__ = (
    "APIParams",
    "AuthToken",
)

# The iOS app's client credentials. They are compiled into the app and are the same for every user,
# so there is nothing to register for. `APIParams` overrides them if Pixiv ever rotates them.
CLIENT_ID = "MOBrBDS8blbauoSck0ZfDbtuzpyT"
CLIENT_SECRET = "lsACyCD94FhDUtGTXi3QzcFE2uU1hqtDaKeqrdwj"  # noqa: S105 # Public, it ships inside the app.
CLIENT_HASH_SECRET = "28c1fdd170a5204386cb1313c7077b34f83e4aaf4aa829ce78c231e05b0bae2c"  # noqa: S105 # Public, it ships inside the app.

# The client identity we send, shared by `APIParams` and `Base.get_auth_headers`.
DEFAULT_USER_AGENT = "PixivIOSApp/7.13.3 (iOS 14.6; iPhone13,2)"
DEFAULT_APP_OS = "ios"
DEFAULT_APP_OS_VERSION = "14.6"
DEFAULT_LANGUAGE = "en_US"

# The seconds we leave between two requests, since Pixiv publishes no rate limit.
DEFAULT_REQUEST_DELAY = 1.0


@dataclass
class APIParams:
    """The login information and client identity for the Pixiv app API.

    .. note::
        The `refresh_token` comes from a one time browser OAuth PKCE login. Pixiv puts a captcha on password login,
        so there is no way to get a refresh token without a browser.

    Attributes
    ----------
    refresh_token : :class:`str`
        The long lived token that access tokens are made from.\n
        - Pixiv may send a new refresh token with a login, and :meth:`~pixivapi.Base.login` stores it here.
    client_id : :class:`str`
        The iOS app's client ID, by default the one built into the app.
    client_secret : :class:`str`
        The iOS app's client secret, by default the one built into the app.
    hash_secret : :class:`str`
        The salt for the `X-Client-Hash` header, by default the one built into the app.
    user_agent : :class:`str`
        The `User-Agent` header sent with every request, by default an iOS app string.
    app_os : :class:`str`
        The `App-OS` header, by default "ios".
    app_os_version : :class:`str`
        The `App-OS-Version` header, by default "14.6".
    language : :class:`str`
        The `Accept-Language` header, by default "en_US".\n
        - Pixiv fills in each tag's `translated_name` in this language.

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
    """The access token from `POST /auth/token` and when it expires.

    Attributes
    ----------
    access_token : :class:`str`
        The bearer token for the `Authorization` header.
    refresh_token : :class:`str`
        The refresh token Pixiv sent with this access token. It may be the same token the login was made with.
    expires_in : :class:`int`
        The lifetime Pixiv reported in seconds, usually 3600.
    expires_at : :class:`datetime.datetime`
        When the token should be replaced, in UTC.
    user : :class:`AuthUser`
        The account the token belongs to.

    """

    access_token: str
    refresh_token: str
    expires_in: int
    expires_at: datetime.datetime
    user: AuthUser = field(repr=False)

    @classmethod
    def from_response(cls, data: AuthResponse, *, leeway: int = 60) -> Self:
        """Build an :class:`AuthToken` from the JSON of `POST /auth/token`.

        Parameters
        ----------
        data : :class:`AuthResponse`
            The decoded JSON body of the token request.
        leeway : :class:`int`, optional
            The seconds taken off the reported lifetime, so the token is replaced before Pixiv stops taking it,
            by default 60.

        Returns
        -------
        :class:`AuthToken`
            The token, with `expires_at` worked out from now.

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
        """If `expires_at` has passed or not.

        Returns
        -------
        :class:`bool`
            `True` when the token needs replacing.

        """
        return datetime.datetime.now(tz=datetime.UTC) >= self.expires_at

    def __repr__(self) -> str:  # noqa: D105
        return f"User: {self.user['account']} | Expires: {self.expires_at.isoformat()}"
