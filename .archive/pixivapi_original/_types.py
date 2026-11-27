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

from typing import Literal, NotRequired, TypedDict

# ! Note, Save the `Response` suffix for top level JSON structure(if possible).

# region Shared

class ImageURLs(TypedDict):
    """Image size variants for an illust or novel cover.

    - ``original`` is only present inside :class:`MetaPage`, never on a top level illust.
    """

    square_medium: str
    medium: str
    large: NotRequired[str]
    original: NotRequired[str]


class ProfileImageURLs(TypedDict):
    """Avatar size variants. Only ``medium`` is ever returned."""

    medium: str


class Tag(TypedDict):
    """A single tag on an illust or novel.

    - ``translated_name`` is populated from the ``Accept-Language`` request header, otherwise ``None``.
    """

    name: str
    translated_name: str | None
    added_by_uploaded_user: NotRequired[bool]


class TrendTag(TypedDict):
    """A trending tag paired with a representative work."""

    tag: str
    translated_name: str | None
    illust: NotRequired[Illust]
    novel: NotRequired[Novel]


class MetaSinglePage(TypedDict):
    """Original image URL for a single page illust.

    - Empty dict when ``page_count`` is greater than 1; use :class:`MetaPage` instead.
    """

    original_image_url: NotRequired[str]


class MetaPage(TypedDict):
    """One page of a multi page illust."""

    image_urls: ImageURLs


class Series(TypedDict):
    """The series an illust or novel belongs to.

    - Returned as an empty dict when the work is not part of a series.
    """

    id: NotRequired[int]
    title: NotRequired[str]


class APIError(TypedDict):
    """The Pixiv level error object. Returned with a 200 as often as with a 4xx."""

    user_message: str
    message: str
    reason: str
    user_message_details: dict[str, str]

# endregion

# region Users

class User(TypedDict):
    """The partial user embedded in every illust, novel and comment."""

    id: int
    name: str
    account: str
    profile_image_urls: ProfileImageURLs
    is_followed: NotRequired[bool]
    is_access_blocking_user: NotRequired[bool]
    comment: NotRequired[str]


class UserProfile(TypedDict):
    """The extended profile block, only returned by ``v1/user/detail``."""

    webpage: str | None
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
    background_image_url: str | None
    twitter_account: str
    twitter_url: str | None
    pawoo_url: str | None
    is_premium: bool
    is_using_custom_profile_image: bool


class ProfilePublicity(TypedDict):
    """Per field privacy flags for :class:`UserProfile`."""

    gender: str
    region: str
    birth_day: str
    birth_year: str
    job: str
    pawoo: bool


class Workspace(TypedDict):
    """The creator's self reported hardware and software. Every value may be an empty string."""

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
    workspace_image_url: str | None


class UserPreview(TypedDict):
    """A user plus a sample of their work. Returned by the user list endpoints."""

    user: User
    illusts: list[Illust]
    novels: list[Novel]
    is_muted: bool

# endregion

# region Works

class Illust(TypedDict):
    """A single illustration, manga page set or ugoira.

    .. warning::
        ``meta_single_page`` and ``meta_pages`` are mutually exclusive. One page populates
        ``meta_single_page.original_image_url`` and leaves ``meta_pages`` empty; multiple pages
        do the reverse. The top level ``image_urls`` never carries an ``original`` key.


    .. note::
        A deleted or restricted work still returns HTTP 200 with ``visible`` set to ``False`` and
        most other fields blanked. Check the flag rather than the status code.
    """

    id: int
    title: str
    type: Literal["illust", "manga", "ugoira"]
    image_urls: ImageURLs
    caption: str  # HTML, not plain text.
    restrict: int
    user: User
    tags: list[Tag]
    tools: list[str]
    create_date: str  # ISO 8601 with a +09:00 offset.
    page_count: int
    width: int
    height: int
    sanity_level: int
    x_restrict: int
    series: Series | None
    meta_single_page: MetaSinglePage
    meta_pages: list[MetaPage]
    total_view: int
    total_bookmarks: int
    is_bookmarked: bool
    visible: bool
    is_muted: bool
    illust_ai_type: NotRequired[int]
    illust_book_style: NotRequired[int]
    total_comments: NotRequired[int]
    # Only observed on `v1/walkthrough/illusts`.
    event_banners: NotRequired[list[dict[str, object]]]
    seasonal_effect_animation_urls: NotRequired[list[str]]


class Novel(TypedDict):
    """A single novel. ``v2/novel/detail`` returns metadata only, never the body text."""

    id: int
    title: str
    caption: str
    restrict: int
    x_restrict: int
    is_original: bool
    image_urls: ImageURLs
    create_date: str
    tags: list[Tag]
    page_count: int
    text_length: int
    user: User
    series: Series
    total_bookmarks: int
    total_view: int
    total_comments: int
    is_bookmarked: bool
    visible: bool
    is_muted: bool
    is_mypixiv_only: bool
    is_x_restricted: bool
    novel_ai_type: NotRequired[int]


class NovelSeriesDetail(TypedDict):
    """The header block for a novel series."""

    id: int
    title: str
    caption: str
    is_original: bool
    is_concluded: bool
    content_count: int
    total_character_count: int
    user: User
    display_text: str

# endregion

# region Sub resources

class Comment(TypedDict):
    """A comment on an illust or novel.

    - ``parent_comment`` is an empty dict on top level comments.
    - ``stamp`` is set instead of ``comment`` when the user posted a sticker.
    """

    id: int
    comment: str
    date: str
    user: User
    parent_comment: Comment | dict[str, object]
    has_replies: NotRequired[bool]
    stamp: NotRequired[dict[str, object]]


class BookmarkTag(TypedDict):
    """A user defined bookmark tag."""

    name: str
    count: NotRequired[int]
    is_registered: NotRequired[bool]


class BookmarkDetail(TypedDict):
    """The bookmark state of a work for the authenticated user."""

    is_bookmarked: bool
    tags: list[BookmarkTag]
    restrict: str


class UgoiraFrame(TypedDict):
    """One frame of an ugoira and how long to hold it, in milliseconds."""

    file: str
    delay: int


class UgoiraZipURLs(TypedDict):
    """The zip archive holding every ugoira frame."""

    medium: str


class UgoiraMetadata(TypedDict):
    """Frame timings and the archive URL for an ugoira.

    - Pixiv serves no assembled video. Unzip ``zip_urls.medium`` and apply ``frames`` yourself.
    """

    zip_urls: UgoiraZipURLs
    frames: list[UgoiraFrame]


class AuthUser(TypedDict):
    """The account block returned alongside an OAuth token."""

    profile_image_urls: dict[str, str]
    id: str  # Returned as a string here, unlike everywhere else in the API.
    name: str
    account: str
    mail_address: str
    is_premium: bool
    x_restrict: int
    is_mail_authorized: bool
    require_policy_agreement: NotRequired[bool]

# endregion

# region Responses

class AuthResponse(TypedDict):
    """The JSON structure from ``POST /auth/token``.

    - Older app versions nested this under a ``response`` key. The current endpoint returns it flat.
    """

    access_token: str
    expires_in: int
    token_type: str
    scope: str
    refresh_token: str
    user: AuthUser


class ErrorResponse(TypedDict):
    """The JSON structure returned for any failed request."""

    error: APIError


class IllustResponse(TypedDict):
    """The JSON structure from the single illust endpoints."""

    illust: Illust


class IllustsResponse(TypedDict):
    """The JSON structure from any endpoint returning a list of illusts.

    - ``next_url`` is prebuilt and ``None`` on the final page. Follow it rather than building offsets.
    """

    illusts: list[Illust]
    next_url: str | None
    ranking_illusts: NotRequired[list[Illust]]
    contest_exists: NotRequired[bool]
    privacy_policy: NotRequired[dict[str, object]]


class NovelResponse(TypedDict):
    """The JSON structure from ``v2/novel/detail``."""

    novel: Novel


class NovelsResponse(TypedDict):
    """The JSON structure from any endpoint returning a list of novels."""

    novels: list[Novel]
    next_url: str | None
    ranking_novels: NotRequired[list[Novel]]
    privacy_policy: NotRequired[dict[str, object]]


class NovelSeriesResponse(TypedDict):
    """The JSON structure from the novel series endpoints."""

    novel_series_detail: NovelSeriesDetail
    novel_series_first_novel: Novel
    novel_series_latest_novel: Novel
    novels: list[Novel]
    next_url: str | None


class UserDetailResponse(TypedDict):
    """The JSON structure from ``v1/user/detail``."""

    user: User
    profile: UserProfile
    profile_publicity: ProfilePublicity
    workspace: Workspace


class UserPreviewsResponse(TypedDict):
    """The JSON structure from any endpoint returning a list of users."""

    user_previews: list[UserPreview]
    next_url: str | None


class CommentsResponse(TypedDict):
    """The JSON structure from the comment and comment reply endpoints."""

    total_comments: NotRequired[int]
    comments: list[Comment]
    next_url: str | None


class BookmarkDetailResponse(TypedDict):
    """The JSON structure from the bookmark detail endpoints."""

    bookmark_detail: BookmarkDetail


class BookmarkTagsResponse(TypedDict):
    """The JSON structure from the bookmark tag endpoints."""

    bookmark_tags: list[BookmarkTag]
    next_url: str | None


class TrendingTagsResponse(TypedDict):
    """The JSON structure from the trending tag endpoints."""

    trend_tags: list[TrendTag]


class UgoiraMetadataResponse(TypedDict):
    """The JSON structure from ``v1/ugoira/metadata``."""

    ugoira_metadata: UgoiraMetadata


class AutoCompleteResponse(TypedDict):
    """The JSON structure from the search autocomplete endpoints."""

    tags: list[Tag]

# endregion
