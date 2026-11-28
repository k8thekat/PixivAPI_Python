# ruff: noqa: F821 # version_info is annotated with VersionInfo, which is deleted after use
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

__title__ = "PixivAPI Python"
__author__ = "k8thekat"
__license__ = "GNU"
__version__ = "0.2.0"
__credits__ = "Pixiv by pixiv Inc. Endpoint surface mapped from the community clients listed in docs/endpoints/README.md."

from typing import Literal, NamedTuple

from ._enums import *
from ._types import *
from .base import *
from .errors import *
from .modules import *
from .pixiv import *


class VersionInfo(NamedTuple):  # noqa: D101
    major: int
    minor: int
    revision: int
    release_level: Literal["release", "development"]


version_info: VersionInfo = VersionInfo(major=0, minor=2, revision=0, release_level="development")

del VersionInfo
