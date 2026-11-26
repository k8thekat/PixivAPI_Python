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
__version__ = "0.1.0"
__credits__ = "Pixiv by pixiv Inc. Endpoint surface mapped from the community clients listed in docs/endpoints/README.md."

from typing import Literal, NamedTuple

from ._enums import *
from .base import *
from .errors import *
from .modules import *


class VersionInfo(NamedTuple):
    Major: int
    Minor: int
    Revision: int
    releaseLevel: Literal["alpha", "beta", "pre-release", "release", "development"]


version_info: VersionInfo = VersionInfo(Major=0, Minor=1, Revision=0, releaseLevel="development")

del NamedTuple, Literal, VersionInfo
