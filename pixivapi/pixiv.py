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
from typing import TYPE_CHECKING, ClassVar

from ._enums import ContentType, Filter
from .base import Base
from .errors import PixivAPINetworkError

if TYPE_CHECKING:
    from ._types import IllustResponse, IllustsResponse, UserDetailResponse

__all__ = ("Pixiv",)

LOGGER: logging.Logger = logging.getLogger(__name__)


class Pixiv(Base):
    """The Pixiv app API client.

    .. code-block:: python

        async with Pixiv.from_ini() as pixiv:
            artist: UserDetailResponse = await pixiv.user_detail(user_id=11)
            works: IllustsResponse = await pixiv.user_illusts(user_id=11)
            image: bytes = await pixiv.download(url=works["illusts"][0]["image_urls"]["large"])

    - Each method returns the decoded JSON, typed as the TypedDict it names.
    - Logs in, keeps a gap between requests and waits out a rate limit by itself, see :class:`Base`.
    - Every error it raises is a :class:`PixivAPIError`.

    .. warning::
        Pixiv publishes no API. These endpoints are the ones the iOS app uses, read off other clients and not yet
        checked against a live response.

    """

    # `i.pximg.net` answers 403 to a request without this `Referer`.
    IMAGE_REFERER: ClassVar[str] = "https://www.pixiv.net/"

    async def download(self, url: str) -> bytes:
        """Download an image from `i.pximg.net`.

        |coro|

        Sent with Pixiv's `Referer` and without the access token, which `i.pximg.net` doesn't take.

        Parameters
        ----------
        url : :class:`str`
            The image URL, eg. from an :class:`Illust`'s `image_urls` or `meta_pages`.

        Returns
        -------
        :class:`bytes`
            The image file.

        Raises
        ------
        PixivAPINetworkError
            **403** - If `i.pximg.net` refuses the request.\n
            **429** - If `i.pximg.net` is still rate limiting after one wait and retry.\n
            If the response status is not 2xx.\n
            If no response arrived, eg. the connection dropped or timed out.

        """
        headers: dict[str, str] = {"Referer": self.IMAGE_REFERER, "User-Agent": self._params.user_agent}
        status, body = await self._send(url=url, headers=headers)
        if not 200 <= status < 300:
            raise PixivAPINetworkError(status=status, url=url, reason="Failed to download the image.")
        LOGGER.debug("<%s.%s> | Downloaded. | Size: %s | URL: %s", __class__.__name__, "download", len(body), url)
        return body

    # TODO: Check against a live capture; typed from docs/endpoints/Illust.md alone (#1.3).
    async def illust_detail(self, illust_id: int) -> IllustResponse:
        """Get a single work by its ID.

        |coro|

        Endpoint: ``GET v1/illust/detail``

        .. note::
            A deleted or restricted work still comes back, with `visible` set to `False` and most other fields blanked.

        Parameters
        ----------
        illust_id : :class:`int`
            The work ID, as in `pixiv.net/artworks/<illust_id>`.

        Returns
        -------
        :class:`IllustResponse`
            The work under the `illust` key.

        Raises
        ------
        PixivAPIResponseError
            If Pixiv answers with its `error` object, eg. no work has that ID.

        """
        return await self.request(endpoint="v1/illust/detail", params={"illust_id": illust_id})

    # TODO: Check against a live capture; typed from docs/endpoints/User.md alone (#1.1).
    async def user_detail(self, user_id: int) -> UserDetailResponse:
        """Get a user's profile.

        |coro|

        Endpoint: ``GET v1/user/detail``

        Parameters
        ----------
        user_id : :class:`int`
            The user ID, as in `pixiv.net/users/<user_id>`.

        Returns
        -------
        :class:`UserDetailResponse`
            The user, their profile and its privacy settings, and their workspace.

        Raises
        ------
        PixivAPIResponseError
            If Pixiv answers with its `error` object, eg. no user has that ID.

        """
        return await self.request(endpoint="v1/user/detail", params={"user_id": user_id, "filter": Filter.for_ios})

    # TODO: Check against a live capture; typed from docs/endpoints/User.md alone (#1.2).
    async def user_illusts(self, user_id: int, content_type: ContentType = ContentType.illust) -> IllustsResponse:
        """Get the first page of a user's works, newest first.

        |coro|

        Endpoint: ``GET v1/user/illusts``

        - Pass the response's `next_url` to :meth:`~Base.request` for the next page.
        - An R-18 work is only listed when the logged in account has R-18 turned on in its Pixiv settings.

        Parameters
        ----------
        user_id : :class:`int`
            The user ID, as in `pixiv.net/users/<user_id>`.
        content_type : :class:`ContentType`, optional
            The kind of work to list, by default :attr:`ContentType.illust`.\n
            - Only :attr:`ContentType.illust` and :attr:`ContentType.manga` are listed this way.

        Returns
        -------
        :class:`IllustsResponse`
            The works under the `illusts` key, and the next page under `next_url`.

        Raises
        ------
        PixivAPIResponseError
            If Pixiv answers with its `error` object, eg. no user has that ID.

        """
        return await self.request(
            endpoint="v1/user/illusts",
            params={"user_id": user_id, "type": content_type, "filter": Filter.for_ios},
        )
