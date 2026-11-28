PixivAPI_Python
===============

An asynchronous Python wrapper for the un-official Pixiv app API (``app-api.pixiv.net``).

.. warning::
    Pixiv publishes no public API. This wraps the endpoints the iOS app uses, read off other clients' source. Pixiv
    tolerates them, but its terms don't allow automated access. Personal tooling only.


Key Features
============

- Logs in with a refresh token, and logs in again when the access token runs out.
- Leaves a gap between requests, and waits out a rate limit once before raising.
- Downloads images from `i.pximg.net` with the `Referer` Pixiv asks for.
- Typed responses, as TypedDicts.


Installing
==========

.. note::
    *Python 3.12 or higher is required*


The package isn't on PyPI yet. To install it from a checkout, run the below command in a Terminal.

.. code-block:: bash
    :linenos:

    # Linux/macOS/Windows
    pip install -e .


Basic Usage
===========

.. code-block:: python
    :linenos:

    import asyncio

    from pixivapi import Pixiv, UserIllustsResponse


    async def main() -> None:
        async with Pixiv.from_ini() as pixiv:
            works: UserIllustsResponse = await pixiv.user_illusts(user_id=11)
            for work in works["illusts"]:
                print(work["id"], work["title"])


    asyncio.run(main())


.. toctree::
    :maxdepth: 3
    :caption: API Reference:

    modules
