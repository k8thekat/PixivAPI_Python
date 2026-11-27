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

import logging
from typing import Optional

__all__ = (
    "PixivAPIAuthError",
    "PixivAPIError",
    "PixivAPINetworkError",
    "PixivAPIResponseError",
)

LOGGER: logging.Logger = logging.getLogger(__name__)


class PixivAPIError(Exception):
    """The base of every error this library raises, so one `except` can catch them all."""


class PixivAPIAuthError(PixivAPIError):
    """Raised when `POST /auth/token` refuses the refresh token.

    - A refresh token that has expired or was revoked needs a new browser login, see the README.

    Attributes
    ----------
    status : :class:`int`
        The HTTP status of the token request.

    """

    status: int

    def __init__(self, status: int, reason: str) -> None:  # noqa: D107
        self.status = status
        message = "We failed to authenticate against the Pixiv OAuth endpoint. Reason: %s | Status: %s"
        super().__init__(message % (reason, status))
        LOGGER.error(message, reason, status)


class PixivAPINetworkError(PixivAPIError):
    """Raised when a request fails, or its response status is not 2xx.

    - A 429 is only raised after one wait and retry, see :meth:`~pixivapi.Base.request`.

    Attributes
    ----------
    status : Optional[:class:`int`]
        The HTTP status of the response.\n
        - `None` when no response arrived, eg. the connection dropped or timed out.
    url : :class:`str`
        The URL of the request.

    """

    status: Optional[int]
    url: str

    def __init__(self, status: Optional[int], url: str, reason: str) -> None:  # noqa: D107
        self.status = status
        self.url = url
        message = "We encountered an error during a request to a Pixiv endpoint. Reason: %s | URL: %r | Status: %s"
        super().__init__(message % (reason, url, status))
        LOGGER.error(message, reason, url, status)


class PixivAPIResponseError(PixivAPIError):
    """Raised when a response body is not JSON, or carries Pixiv's `error` object.

    - Pixiv sends its `error` object with a 200 as readily as with a 4xx.

    Attributes
    ----------
    url : :class:`str`
        The URL of the request.

    """

    url: str

    def __init__(self, url: str, reason: str) -> None:  # noqa: D107
        self.url = url
        message = "We encountered an error handling a response from a Pixiv endpoint. Reason: %s | URL: %r"
        super().__init__(message % (reason, url))
        LOGGER.error(message, reason, url)
