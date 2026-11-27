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

import logging

__all__ = ("PixivAPIAuthError", "PixivAPIError", "PixivAPIKeyError", "PixivAPINetworkError", "PixivAPIResponseError")

LOGGER: logging.Logger = logging.getLogger("pixivapi.errors")


class PixivAPIError(Exception):
    """Base exception for every error this library raises."""


class PixivAPIAuthError(PixivAPIError):
    """Raised when ``/auth/token`` rejects the credentials or the refresh token has expired."""

    def __init__(self, status: int, reason: str) -> None:  # noqa: D107
        message = "We failed to authenticate against the Pixiv OAuth endpoint. Reason: %s | Status: %s"
        super().__init__(message % (reason, status))
        LOGGER.error(message, reason, status)


class PixivAPINetworkError(PixivAPIError):
    """Raised when an app-api request returns a non 2xx status."""

    def __init__(self, status: int, url: str, reason: str) -> None:  # noqa: D107
        message = "We encountered an error during a request to a Pixiv API endpoint. Reason: %s | URL: %r | Status: %s"
        super().__init__(message % (reason, url, status))
        LOGGER.error(message, reason, url, status)


class PixivAPIResponseError(PixivAPIError):
    """Raised when a response is not JSON or carries a Pixiv level ``error`` object."""

    def __init__(self, url: str, reason: str) -> None:  # noqa: D107
        message = "We encountered an error handling a response from a Pixiv API endpoint. Reason: %s | URL: %r"
        super().__init__(message % (reason, url))
        LOGGER.error(message, reason, url)


class PixivAPIKeyError(PixivAPIError):
    """Raised when an expected key is missing from a response payload."""

    def __init__(self, key_name: str, func: str) -> None:  # noqa: D107
        message = "We encountered a KeyError in our response data from Pixiv in %s. | Missing Key Name: %s"
        super().__init__(message % (func, key_name))
        LOGGER.error(message, func, key_name)
