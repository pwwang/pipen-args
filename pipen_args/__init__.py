"""Command line argument parser for pipen"""

from __future__ import annotations

import sys
from typing import Any

from diot import Diot

from .version import __version__
from .parser_ import Parser  # noqa: F401


def __getattr__(name: str) -> Diot | Parser:
    """Instantiate the instance only on import"""
    # to avoid this function to be called twice
    if name == "__path__":  # pragma: no cover
        raise AttributeError

    if name == "config":
        # Allow
        # from pipen_args import config
        # to load the config from the file and use it separately
        from simpleconf import Config

        for arg in sys.argv[1:]:
            if arg.startswith("@"):
                return Config.load(arg[1:])
        return Diot()

    if name == "config_file":
        # Allow
        # from pipen_args import config_file
        # to get the config file path
        for arg in sys.argv[1:]:
            if arg.startswith("@"):
                return arg[1:]
        return None

    if name == "parser":
        # Allow
        # from pipen_args import parser
        # to get the parser instance
        return Parser()

    if name == "ProcGroup":
        # Import lazily, since it needs pipen (and pipen_annotate) at import
        from .procgroup import ProcGroup

        return ProcGroup

    raise AttributeError  # pragma: no cover
