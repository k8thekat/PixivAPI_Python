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
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from neko_devkit import Launcher, build_parser, run_launcher, write_data_to_file

from pixivapi import Pixiv

if TYPE_CHECKING:
    from pixivapi import IllustResponse, ImageURLs, UserDetailResponse, UserIllustsResponse

LOGGER: logging.Logger = logging.getLogger(__name__)
# Captures from a live account, git ignored since they hold the account's own data.
RESPONSE_PATH: Path = Path(__file__).parent.joinpath(".responses")
# Pixiv's own account, which posts both illusts and manga.
TEST_USER_ID = 11


async def local_test() -> None:
    """Call each endpoint once against the live API and save what comes back."""
    async with Pixiv.from_ini() as pixiv:
        refresh_token: str = pixiv._params.refresh_token  # pyright: ignore[reportPrivateUsage]
        user: UserDetailResponse = await pixiv.user_detail(user_id=TEST_USER_ID)
        write_data_to_file(file_name="user_detail.json", data=user, path=RESPONSE_PATH, ensure_ascii=False)
        print(user["user"]["id"], user["user"]["name"], user["profile"]["total_illusts"])

        works: UserIllustsResponse = await pixiv.user_illusts(user_id=TEST_USER_ID)
        write_data_to_file(file_name="user_illusts.json", data=works, path=RESPONSE_PATH, ensure_ascii=False)
        print(len(works["illusts"]), "works |", works["next_url"])
        if len(works["illusts"]) == 0:
            return

        work: IllustResponse = await pixiv.illust_detail(illust_id=works["illusts"][0]["id"])
        write_data_to_file(file_name="illust_detail.json", data=work, path=RESPONSE_PATH, ensure_ascii=False)
        print(work["illust"]["id"], work["illust"]["title"], work["illust"]["x_restrict"], work["illust"].get("illust_ai_type"))

        # The `large` size when Pixiv sends it, else `medium`.
        image_urls: ImageURLs = work["illust"]["image_urls"]
        image: bytes = await pixiv.download(url=image_urls.get("large", image_urls["medium"]))
        RESPONSE_PATH.joinpath("image.jpg").write_bytes(image)
        print(len(image), "bytes")

        # Pixiv may hand back a new refresh token, and only `TOKEN_FILE` keeps it.
        if pixiv._params.refresh_token != refresh_token and pixiv.token_path is None:  # pyright: ignore[reportPrivateUsage]
            LOGGER.warning("Pixiv sent a new refresh token, set `TOKEN_FILE` in `.local.ini` to keep it.")


def build() -> None:
    """Build the sdist and wheel with `uv build`."""
    subprocess.run(["uv", "build"], check=False)  # noqa: S607


if __name__ == "__main__":
    # Logging section.
    LOGGER.name = "Local Logging - "
    _parsed_args: Launcher = build_parser().parse_known_args(namespace=Launcher())[0]
    run_launcher(_parsed_args, local=local_test, build=build)
