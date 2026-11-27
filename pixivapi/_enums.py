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

from enum import Enum

__all__ = (
    "ContentType",
    "Filter",
)


class ContentType(Enum):
    """The kind of work, as the `type` key on an :class:`~pixivapi.Illust` and the `type` parameter of :meth:`~pixivapi.Pixiv.user_illusts`.

    - Manga is not its own resource. It's an illust with `type` set to `manga`.
    - :meth:`~pixivapi.Pixiv.user_illusts` takes `illust` or `manga`. `ugoira` is only ever a value of the `type` key.
    """

    illust = "illust"
    manga = "manga"
    ugoira = "ugoira"


class Filter(Enum):
    """The client a response is shaped for, as the `filter` parameter.

    - Leaving the parameter out returns fewer `image_urls` keys.
    """

    for_android = "for_android"
    for_ios = "for_ios"
