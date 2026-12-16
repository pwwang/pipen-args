"""General property tests for ProcGroup argument handling."""

import pytest
from hypothesis import given, settings, strategies as st
from pipen import Proc
from pipen.utils import LOADING_ARGV0

from pipen_args import ProcGroup

from .conftest import fresh_parser, load_in_proc, with_argv


class PG(ProcGroup):
    """A proc group

    Args:
        x (type:int): x env
        y: y env
    """

    DEFAULTS = {"x": 1, "y": 2}

    def post_init(self) -> None:
        self.post_init_done = True

    @ProcGroup.add_proc
    def p(self):
        class Process(Proc):
            """A process

            Envs:
                x: x env
            """

            input = "a"
            input_data = range(3)
            output = "b:var:{{in.a + envs.x}}"
            script = "echo {{in.a + envs.x}}"
            envs = {"x": self.opts.x}

        return Process


def _reset_pg():
    if "_INST" in PG.__dict__:
        delattr(PG, "_INST")


def test_procgroup_opts_precedence():
    """Constructor opts override parsed CLI opts, which override DEFAULTS."""
    @given(
        cli_x=st.integers(0, 100),
        ctor_x=st.one_of(st.none(), st.integers(0, 100)),
        ctor_y=st.integers(0, 100),
    )
    @settings(max_examples=20, deadline=None, database=None)
    def check(cli_x, ctor_x, ctor_y):
        fresh_parser()
        _reset_pg()
        kwargs = {"y": ctor_y}
        if ctor_x is not None:
            kwargs["x"] = ctor_x
        with with_argv(["pipeline.py", "--PG.x", str(cli_x)]):
            pg = PG(**kwargs)
        assert pg.opts.y == ctor_y
        assert pg.opts.x == (ctor_x if ctor_x is not None else cli_x)
        assert pg.post_init_done

    check()


def test_procgroup_handles_absent_parsed_namespace():
    """Missing/None parsed PG namespace does not crash and keeps DEFAULTS."""
    for argv in (
        ["pipeline.py"],
        ["pipeline.py", "-h"],
        ["pipeline.py", "--help+"],
        [LOADING_ARGV0, "--PG.x", "3"],
    ):
        fresh_parser()
        _reset_pg()
        with with_argv(argv):
            pg = PG()
        assert pg.opts.x == 1
        assert pg.opts.y == 2
        assert pg.post_init_done


def test_procgroup_runtime_procs_loaded():
    """ProcGroup exposes opts, runtime procs, starts, and post_init results."""
    @given(cli_x=st.integers(0, 50))
    @settings(max_examples=15, deadline=None, database=None)
    def check(cli_x):
        fresh_parser()
        _reset_pg()
        with with_argv(["pipeline.py", "--PG.x", str(cli_x)]):
            pg = PG()
        assert hasattr(pg, "opts")
        assert pg.opts.x == cli_x
        assert pg.opts.y == 2
        assert pg.post_init_done
        assert "Process" in pg.procs
        assert pg.starts == [pg.procs["Process"]]
        from pipen_args import Parser

        assert Parser().get_action("PG.y") is not None

    check()


def test_procgroup_loads_as_pipeline(tmp_path):
    """A ProcGroup can be loaded directly as a pipeline with its CLI args."""
    _reset_pg()
    pipe = load_in_proc(
        PG,
        [
            "--outdir",
            str(tmp_path / "out"),
            "--workdir",
            str(tmp_path / "wd"),
            "--PG.x",
            "3",
        ],
    )
    assert pipe.procs[0].envs.x == 3
