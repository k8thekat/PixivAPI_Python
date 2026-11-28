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

from typing import Any, Literal, NotRequired, Optional, TypedDict

__all__ = (
    "AuthResponse",
    "AuthUser",
    "Illust",
    "IllustResponse",
    "IllustsResponse",
    "ImageURLs",
    "MetaPage",
    "MetaSinglePage",
    "ProfileImageURLs",
    "ProfilePublicity",
    "Series",
    "Tag",
    "User",
    "UserDetailResponse",
    "UserIllustsResponse",
    "UserProfile",
    "Workspace",
)

# The `Response` suffix is saved for the top level JSON structure an endpoint returns.


class AuthResponse(TypedDict):
    """The JSON structure from `POST /auth/token`.

    - Older app versions nested this under a `response` key. The current endpoint returns it flat.
    """

    access_token: str
    expires_in: int
    "The lifetime of `access_token` in seconds, usually 3600."
    token_type: str
    scope: str
    refresh_token: str
    "The refresh token for the next login. Pixiv may send back the same token the grant was made with."
    user: AuthUser


class AuthUser(TypedDict):
    """The account block returned with an OAuth token."""

    profile_image_urls: dict[str, str]
    id: str
    "Sent as a string here. Every other `id` in the API is an int."
    name: str
    account: str
    mail_address: str
    is_premium: bool
    x_restrict: int
    is_mail_authorized: bool
    require_policy_agreement: NotRequired[bool]


class Illust(TypedDict):
    """A single illustration, manga or ugoira.

    .. warning::
        `meta_single_page` and `meta_pages` are mutually exclusive.\n
        - A single page work fills `meta_single_page` and leaves `meta_pages` empty.
        - A multi page work fills `meta_pages` and leaves `meta_single_page` empty.
        - The top level `image_urls` never carries an `original` key.

    .. note::
        A deleted or restricted work still comes back with HTTP 200, `visible` set to `False` and most other fields blanked.
    """

    id: int
    "The work ID. A newer work always has a higher ID."
    title: str
    type: Literal["illust", "manga", "ugoira"]
    "Matches the values of :class:`~pixivapi.ContentType`."
    image_urls: ImageURLs
    caption: str
    "The description, as HTML."
    restrict: int
    user: User
    tags: list[Tag]
    tools: list[str]
    create_date: str
    "ISO 8601 in Japan's time zone, eg. ``2026-11-26T12:00:00+09:00``."
    page_count: int
    width: int
    height: int
    sanity_level: int
    x_restrict: int
    "The age rating, 0 for all ages, 1 for R-18 and 2 for R-18G."
    series: Optional[Series]
    meta_single_page: MetaSinglePage
    meta_pages: list[MetaPage]
    total_view: int
    total_bookmarks: int
    is_bookmarked: bool
    visible: bool
    is_muted: bool
    is_tag_full_lock: NotRequired[bool]
    "UNK, seen as both `True` and `False`."
    seasonal_effect_animation_urls: NotRequired[Optional[list[str]]]
    "UNK, `None` on every work seen so far."
    event_banners: NotRequired[Optional[list[dict[str, Any]]]]
    "UNK, `None` on every work seen so far."
    total_comments: NotRequired[int]
    illust_ai_type: NotRequired[int]
    "Pixiv's own AI flag, 1 for not AI generated and 2 for AI generated."
    illust_book_style: NotRequired[int]
    request: NotRequired[Optional[dict[str, Any]]]
    "UNK, `None` on every work seen so far."
    comment_access_control: NotRequired[int]
    "UNK, seen as 1. Only sent by `v1/illust/detail`."


class IllustResponse(TypedDict):
    """The JSON structure from `v1/illust/detail`."""

    illust: Illust


class IllustsResponse(TypedDict):
    """The JSON structure from an endpoint returning a list of illusts, eg. `v1/user/illusts`.

    - `next_url` is a complete URL for the next page. Pass it to :meth:`~pixivapi.Base.request` to page.
    """

    illusts: list[Illust]
    next_url: Optional[str]
    "The next page, or `None` on the last page."


class ImageURLs(TypedDict):
    """The size variants of an image.

    - `original` is only sent inside :class:`MetaPage`, never on the top level of an :class:`Illust`.
    """

    square_medium: str
    medium: str
    large: NotRequired[str]
    original: NotRequired[str]


class MetaPage(TypedDict):
    """One page of a multi page :class:`Illust`."""

    image_urls: ImageURLs


class MetaSinglePage(TypedDict):
    """The original image of a single page :class:`Illust`.

    - An empty dict when `page_count` is above 1. Read :class:`MetaPage` from `meta_pages` instead.
    """

    original_image_url: NotRequired[str]


class ProfileImageURLs(TypedDict):
    """The avatar sizes. Only `medium` is ever sent."""

    medium: str


class ProfilePublicity(TypedDict):
    """The privacy setting for each field of :class:`UserProfile`."""

    gender: str
    region: str
    birth_day: str
    birth_year: str
    job: str
    pawoo: bool


class Series(TypedDict):
    """The series an :class:`Illust` belongs to."""

    id: NotRequired[int]
    title: NotRequired[str]


class Tag(TypedDict):
    """A single tag on an :class:`Illust`."""

    name: str
    translated_name: Optional[str]
    "Filled in from the `Accept-Language` header, `None` when Pixiv has no translation."
    added_by_uploaded_user: NotRequired[bool]


class User(TypedDict):
    """The short form of a user, embedded in every :class:`Illust`."""

    id: int
    name: str
    "The display name."
    account: str
    profile_image_urls: ProfileImageURLs
    comment: NotRequired[str]
    "The profile text. Only sent by `v1/user/detail`."
    is_followed: NotRequired[bool]
    is_access_blocking_user: NotRequired[bool]
    is_accept_request: NotRequired[bool]
    "If the user takes pixiv Requests. Not sent by `v1/user/detail`."


class UserDetailResponse(TypedDict):
    """The JSON structure from `v1/user/detail`."""

    user: User
    profile: UserProfile
    profile_publicity: ProfilePublicity
    workspace: Workspace


class UserIllustsResponse(IllustsResponse):
    """The JSON structure from `v1/user/illusts`.

    - The same as :class:`IllustsResponse`, plus the user whose works these are.
    """

    user: User
    "The user whose works are listed. An empty list comes with a placeholder user instead, with `id` 0 and an empty `name`."


class UserProfile(TypedDict):
    """The extended profile of a user. Only `v1/user/detail` sends it."""

    webpage: Optional[str]
    gender: str
    birth: str
    birth_day: str
    birth_year: int
    region: str
    address_id: int
    country_code: str
    job: str
    job_id: int
    total_follow_users: int
    total_mypixiv_users: int
    total_illusts: int
    total_manga: int
    total_novels: int
    total_illust_bookmarks_public: int
    total_illust_series: int
    total_novel_series: int
    background_image_url: Optional[str]
    twitter_account: str
    twitter_url: Optional[str]
    pawoo_url: Optional[str]
    is_premium: bool
    is_using_custom_profile_image: bool


class Workspace(TypedDict):
    """The artist's own list of the hardware and software they use. Any value may be an empty string."""

    pc: str
    monitor: str
    tool: str
    scanner: str
    tablet: str
    mouse: str
    printer: str
    desktop: str
    music: str
    desk: str
    chair: str
    comment: str
    workspace_image_url: Optional[str]
