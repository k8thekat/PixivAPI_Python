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

from enum import Enum

__all__ = (
    "ContentType",
    "Duration",
    "Filter",
    "RankingMode",
    "Restrict",
    "SearchAIType",
    "SearchTarget",
    "Sort",
    "XRestrict",
)


class Filter(Enum):
    """Selects which client the response is shaped for.

    - Controls which keys appear under ``image_urls``. Omitting it entirely returns a thinner object.
    """

    for_ios = "for_ios"
    for_android = "for_android"


class Restrict(Enum):
    """Visibility scope for bookmarks and follows.

    - ``private`` only ever returns entries belonging to the authenticated user.
    """

    public = "public"
    private = "private"


class ContentType(Enum):
    """The ``type`` key on an illust, and the ``type``/``content_type`` query parameter.

    - ``manga`` is not a separate resource; it is an illust with this type set.
    """

    illust = "illust"
    manga = "manga"
    ugoira = "ugoira"
    novel = "novel"


class XRestrict(Enum):
    """The age rating of a work, from the ``x_restrict`` key."""

    all_ages = 0
    r18 = 1
    r18g = 2


class RankingMode(Enum):
    """Ranking board selector for the ``mode`` parameter.

    - The ``r18`` members require the authenticated account to have R-18 display enabled.
    """

    day = "day"
    week = "week"
    month = "month"
    day_male = "day_male"
    day_female = "day_female"
    week_original = "week_original"
    week_rookie = "week_rookie"
    day_manga = "day_manga"
    day_r18 = "day_r18"
    day_male_r18 = "day_male_r18"
    day_female_r18 = "day_female_r18"
    week_r18 = "week_r18"
    week_r18g = "week_r18g"


class SearchTarget(Enum):
    """How the search ``word`` is matched.

    - The novel endpoints additionally accept ``text`` and ``keyword``; the illust endpoints do not.
    """

    partial_match_for_tags = "partial_match_for_tags"
    exact_match_for_tags = "exact_match_for_tags"
    title_and_caption = "title_and_caption"
    text = "text"
    keyword = "keyword"


class Sort(Enum):
    """Result ordering for the search endpoints.

    - ``popular_desc`` is Premium only. Non-Premium accounts silently receive date ordering instead.
    """

    date_desc = "date_desc"
    date_asc = "date_asc"
    popular_desc = "popular_desc"


class Duration(Enum):
    """Relative date window for the search endpoints.

    - Mutually exclusive with the ``start_date``/``end_date`` parameters.
    """

    within_last_day = "within_last_day"
    within_last_week = "within_last_week"
    within_last_month = "within_last_month"


class SearchAIType(Enum):
    """Whether AI generated works are included in search results."""

    show_ai = 0
    hide_ai = 1
