import asyncio
import sys
from contextlib import contextmanager

import pytest


def pytest_configure(config):
    config.addinivalue_line("filterwarnings", "ignore::DeprecationWarning")


def fresh_parser(*args, **kwargs):
    """Reset the singleton `Parser` and return a new instance."""
    from pipen_args.parser_ import Parser

    if "_INST" in Parser.__dict__:
        delattr(Parser, "_INST")
    return Parser(*args, **kwargs)


@contextmanager
def with_argv(argv):
    old_argv = sys.argv
    sys.argv = list(argv)
    try:
        yield
    finally:
        sys.argv = old_argv


def load_in_proc(pipeline, args, flatten="auto", **kwargs):
    """Load a pipeline in-process with the given CLI args."""
    from pipen.utils import load_pipeline

    fresh_parser().set_cli_args(args)
    kwargs.setdefault("plugin_opts", {}).update({"args_flatten": flatten})
    return asyncio.run(
        load_pipeline(
            pipeline,
            argv0=sys.argv[0],
            argv1p=args,
            **kwargs,
        )
    )


def make_proc(name, doc=None, **attrs):
    """Build a fresh Proc subclass with the given attributes."""
    from pipen import Proc

    if doc is None:
        doc = (
            "A process\n\n"
            "Input:\n"
            "    a: input a\n\n"
            "Output:\n"
            "    b: output b\n"
        )
    ns = {
        "__doc__": doc,
        "__module__": __name__,
        "input": "a",
        "output": "b:var",
        "script": "echo x",
    }
    ns.update(attrs)
    return type(name, (Proc,), ns)


def basic_args(tmp_path):
    return [
        "--workdir",
        str(tmp_path / "wd"),
        "--outdir",
        str(tmp_path / "out"),
    ]


@pytest.fixture(autouse=True)
def _setup_args_plugin():
    """Load entry-point plugins once and reset plugin message lists."""
    from pipen import Pipen, plugin

    if "args" not in plugin.hooks._registry:
        plugin.load_entrypoints()
        Pipen.SETUP = True

    try:
        import pipen_args.plugin as argsplugin
    except Exception:
        yield
        return

    if hasattr(argsplugin, "warns"):
        argsplugin.warns.clear()
    if hasattr(argsplugin, "infos"):
        argsplugin.infos.clear()
    yield
    if hasattr(argsplugin, "warns"):
        argsplugin.warns.clear()
    if hasattr(argsplugin, "infos"):
        argsplugin.infos.clear()
