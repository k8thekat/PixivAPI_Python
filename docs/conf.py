# ruff: noqa: INP001 # Sphinx reads this file by path, it is never imported as part of a package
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

# Configuration file for the Sphinx documentation builder.
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import pathlib
import re
import sys

# Project information.
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = "PixivAPI_Python"
copyright = "2026 - Present, Katelynn Cadwallader"  # noqa: A001
author = "Katelynn Cadwallader"

# The full version, including alpha/beta/rc tags.
# Reads __version__ from the package's __init__.py so docs stay in sync automatically.
with open("../pixivapi/__init__.py") as file:  # noqa: PTH123
    match = re.search(r'^__version__\s*=\s*[\'"]([^\'"]*)[\'"]', file.read(), re.MULTILINE)
    version = match.group(1) if match is not None else ""

release = version

# General configuration.
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

# Add the repo root to sys.path so Sphinx can import the package.
sys.path.insert(0, pathlib.Path("..").as_posix())
sys.path.append(pathlib.Path().as_posix())

extensions = [
    "sphinx.ext.autodoc",  # Auto-generate docs from docstrings.
    "sphinx.ext.viewcode",  # Adds [source] links to functions and classes.
    "sphinx.ext.extlinks",  # Shortcut external links (e.g. GitHub issues).
    "sphinx.ext.napoleon",  # NumPy-style docstring parsing.
    "sphinx.ext.todo",  # Supports .. todo:: and .. todolist:: directives.
    "sphinx.ext.intersphinx",  # Cross-reference other Sphinx docs via :ref:.
    "sphinx.ext.autosectionlabel",  # Auto-label sections for cross-referencing.
    "enum_tools.autoenum",  # Enum documentation support.
]

_GITHUB: str = "https://github.com/k8thekat/PixivAPI_Python"
extlinks: dict[str, tuple[str, str]] = {"issue": (f"{_GITHUB}/issues/%s", "GH-%s")}
resource_links: dict[str, str] = {
    "github": _GITHUB,
    "issues": f"{_GITHUB}/issues",
    "discussions": f"{_GITHUB}/discussions",
    "examples": f"{_GITHUB}/tree/main/docs/samples",
}

# Links used for cross-referencing other documentation.
# Each entry is fetched at build time, so they stay commented out until the docs are hosted.
intersphinx_mapping: dict[str, tuple[str, None]] = {
    # "python": ("https://docs.python.org/3", None),
    # "aiohttp": ("https://docs.aiohttp.org/en/stable", None),
}


templates_path = ["_templates"]
# This is useful when using `.. include::`, make sure to exclude the file/directory below.
exclude_patterns = [
    "build",
    "endpoints",
    "samples",
]

autodoc_member_order: str = "bysource"

# Napoleon settings.
# https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#configuration
napoleon_google_docstring = False
napoleon_numpy_docstring = True
napoleon_use_admonition_for_examples: bool = True
napoleon_use_admonition_for_notes: bool = True
napoleon_include_private_with_doc = False
napoleon_include_special_with_doc = False
# https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#confval-napoleon_preprocess_types
napoleon_preprocess_types = False

# https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#confval-napoleon_type_aliases
napoleon_use_param = True  # Default True.
napoleon_type_aliases = None  # Default is None.

# https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#confval-napoleon_custom_sections
napoleon_custom_sections = None  # Default is None.

# Options for HTML output.
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output
# When changing the theme; include the theme package in docs/requirements.txt.

html_theme = "furo"
html_static_path = ["_static"]
html_css_files = ["styles/furo.css"]

# Prolog for asynchronous functions.
# Follows https://www.sphinx-doc.org/en/master/usage/restructuredtext/basics.html structure.
rst_prolog: str = """
.. |coro| replace:: This function is a |coroutine_link|_.
.. |maybecoro| replace:: This function *could be a* |coroutine_link|_.
.. |coroutine_link| replace:: *coroutine*
.. _coroutine_link: https://docs.python.org/3/library/asyncio-task.html#coroutine
.. |classmethod| replace:: This function is a https://docs.python.org/3/library/functions.html#classmethod
"""
