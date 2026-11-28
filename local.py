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

import argparse
import asyncio
import datetime
import json
import logging
import subprocess
import sys
from argparse import Namespace
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from time import time
from typing import TYPE_CHECKING, Any, Optional

from pixivapi import Pixiv

if TYPE_CHECKING:
    from pixivapi import IllustResponse, ImageURLs, UserDetailResponse, UserIllustsResponse

LOGGER: logging.Logger = logging.getLogger(__name__)
# Captures from a live account, git ignored since they hold the account's own data.
RESPONSE_PATH: Path = Path(__file__).parent.joinpath("_responses")
# Pixiv's own account, which posts both illusts and manga.
TEST_USER_ID = 11


def write_response(file_name: str, data: Any) -> None:
    """Write a captured response to `_responses/` as indented JSON."""
    if RESPONSE_PATH.exists() is False:
        RESPONSE_PATH.mkdir()
    with RESPONSE_PATH.joinpath(file_name).open(mode="w+", encoding="utf-8") as file:
        file.write(json.dumps(data, indent=4, ensure_ascii=False))


async def local_test() -> None:
    """Call each endpoint once against the live API and save what comes back."""
    async with Pixiv.from_ini() as pixiv:
        refresh_token: str = pixiv._params.refresh_token  # pyright: ignore[reportPrivateUsage]
        user: UserDetailResponse = await pixiv.user_detail(user_id=TEST_USER_ID)
        write_response(file_name="user_detail.json", data=user)
        print(user["user"]["id"], user["user"]["name"], user["profile"]["total_illusts"])

        works: UserIllustsResponse = await pixiv.user_illusts(user_id=TEST_USER_ID)
        write_response(file_name="user_illusts.json", data=works)
        print(len(works["illusts"]), "works |", works["next_url"])
        if len(works["illusts"]) == 0:
            return

        work: IllustResponse = await pixiv.illust_detail(illust_id=works["illusts"][0]["id"])
        write_response(file_name="illust_detail.json", data=work)
        print(work["illust"]["id"], work["illust"]["title"], work["illust"]["x_restrict"], work["illust"].get("illust_ai_type"))

        # The `large` size when Pixiv sends it, else `medium`.
        image_urls: ImageURLs = work["illust"]["image_urls"]
        image: bytes = await pixiv.download(url=image_urls.get("large", image_urls["medium"]))
        RESPONSE_PATH.joinpath("image.jpg").write_bytes(image)
        print(len(image), "bytes")

        # Pixiv may hand back a new refresh token, and only `TOKEN_FILE` keeps it.
        if pixiv._params.refresh_token != refresh_token and pixiv.token_path is None:  # pyright: ignore[reportPrivateUsage]
            LOGGER.warning("Pixiv sent a new refresh token, set `TOKEN_FILE` in `local.ini` to keep it.")


class LogHandler:
    """Log to stdout and to a file under `logs/` that rolls over at midnight."""

    def __init__(self, level: int = logging.INFO) -> None:  # noqa: D107
        self.path: Path = Path(__file__).parent.joinpath("logs")
        if self.path.exists() is False:
            self.path.mkdir()

        logging.basicConfig(
            level=level,
            format="%(asctime)s [%(threadName)s] [%(levelname)s]  %(message)s",
            datefmt="%m/%d/%Y %I:%M:%S %p",
            handlers=[
                logging.StreamHandler(stream=sys.stdout),
                TimedRotatingFileHandler(
                    filename=self.path.joinpath("log.log").as_posix(),
                    when="midnight",
                    atTime=datetime.datetime.min.time(),
                    backupCount=4,
                    encoding="utf-8",
                    utc=True,
                ),
            ],
        )


class Launcher(Namespace):  # noqa: D101
    local: bool
    build: bool
    info: bool
    debug: bool
    upgrade: Optional[str]


_parser = argparse.ArgumentParser(description="Local arg parse for Python Package development")
_parser.add_argument("-local", help="Run our local_test() function, live.", default=False, required=False, action="store_true")
_parser.add_argument("-build", help="Build the sdist and wheel with `uv build`.", default=False, required=False, action="store_true")
# uv sync -n --upgrade-package foo
_parser.add_argument("--upgrade", help="Run `uv sync -n --upgrade-package package_name`")
_parser.add_argument("-info", help="Set the logging level to `INFO`.", default=False, required=False, action="store_true")
_parser.add_argument("-debug", help="Set the logging level to `DEBUG`.", default=False, required=False, action="store_true")
_parsed_args: Launcher = _parser.parse_known_args(namespace=Launcher())[0]

# Logging section.
LOGGER.name = "Local Logging - "
if _parsed_args.info:
    LogHandler(level=logging.INFO)
elif _parsed_args.debug:
    LogHandler(level=logging.DEBUG)


# Any specific handling of launch args.
# Update `Launcher` class with new args and type def.
stime: float = time()
if _parsed_args.upgrade:
    LOGGER.info("Running uv sync upgrade. | Package: %s", _parsed_args.upgrade)
    subprocess.run(["uv", "sync", "-n", "--upgrade-package", _parsed_args.upgrade], check=False)  # noqa: S603, S607
    LOGGER.info("Completed in %s seconds...", format(time() - stime, ".3f"))

if _parsed_args.local:
    LOGGER.info("Running local_test()...")
    asyncio.run(local_test())
    LOGGER.info("Completed in %s seconds...", format(time() - stime, ".3f"))

if _parsed_args.build:
    LOGGER.info("Build...")
    subprocess.run(["uv", "build"], check=False)  # noqa: S607
    LOGGER.info("Completed in %s seconds...", format(time() - stime, ".3f"))
