"""General property tests for argument parsing behaviour."""

import copy
from types import SimpleNamespace

import pytest
from hypothesis import given, settings, strategies as st
from pipen import Proc

from .conftest import fresh_parser, load_in_proc, make_proc


class _FlatSingle(Proc):
    """A single process

    Input:
        a: input a

    Output:
        b: output b
    """

    input = "a"
    output = "b:var"
    script = "echo x"


class _FlatFirst(Proc):
    """First process

    Input:
        a: input a

    Output:
        b: output b
    """

    input = "a"
    output = "b:var"
    script = "echo x"


class _FlatSecond(Proc):
    """Second process

    Input:
        a: input a
    """

    requires = _FlatFirst
    input = "a"
    script = "echo x"


_SAFE_KEY = st.text(alphabet="abcxyz_-é", min_size=1, max_size=4)
_SAFE_NAME = st.from_regex(r"[a-z][a-z0-9_-]{0,6}", fullmatch=True)


def test_pre_parse_nested_arguments():
    """_pre_parse reconstructs arbitrary nested dict/list paths and keeps other args."""
    from pipen_args.parser_ import _pre_parse

    @given(
        shape=st.sampled_from(["flat", "nested", "listdict", "listscalar"]),
        a=_SAFE_KEY,
        b=_SAFE_KEY,
        index=st.integers(0, 2),
        value=st.integers(-50, 50),
        use_eq=st.booleans(),
    )
    @settings(max_examples=50, deadline=None, database=None)
    def check(shape, a, b, index, value, use_eq):
        parser = fresh_parser()
        parser.add_namespace("foo", title="Foo")
        parser.add_argument("--foo", action="ns")
        parser.add_argument("--baz", default=1)

        if shape == "flat":
            arg_key = f"foo.{a}"
            expected = {a: value}
        elif shape == "nested":
            arg_key = f"foo.{a}.{b}"
            expected = {a: {b: value}}
        elif shape == "listdict":
            arg_key = f"foo.{a}[{index}].{b}"
            expected = {a: [None] * index + [{b: value}]}
        else:
            arg_key = f"foo.{a}[{index}]"
            expected = {a: [None] * index + [value]}

        if use_eq:
            argv = [f"--{arg_key}={value}", "--baz", "5"]
        else:
            argv = [f"--{arg_key}", str(value), "--baz", "5"]

        remaining = _pre_parse(parser, argv, None)
        assert remaining == ["--baz", "5"]
        assert parser.get_action("foo").default == expected

    check()


def test_help_percent_sign_in_declared_output():
    """A percent sign in a declared output default is shown literally in help."""
    @given(value=st.builds(lambda left, right: f"{left}%{right}",
                           left=st.text(alphabet="abcxyz-_012é", max_size=4),
                           right=st.text(alphabet="abcxyz-_012é", max_size=4)))
    @settings(max_examples=50, deadline=None, database=None)
    def check(value):
        doc = (
            "A process\n\n"
            "Input:\n"
            "    a: input a\n\n"
            "Output:\n"
            "    r: the report\n"
        )
        P = type(
            "PercentProc",
            (Proc,),
            {
                "__doc__": doc,
                "__module__": __name__,
                "input": "a",
                "output": f"r:file:{value}",
                "script": "echo x",
            },
        )
        parser = fresh_parser()
        parser._add_proc_args(P, is_start=True, hide=False, flatten=False)
        help_ = parser.format_help()
        assert f"[default: {value}]" in help_
        assert "%%" not in help_

    check()


def test_parser_help_flags_all_aliases():
    """All help aliases (-h/--help/-h+/--help+) are accepted and exit cleanly."""
    from argx.action import HelpAction
    from pipen_args.parser_ import Parser

    flags = ["-h", "--help", "-h+", "--help+"]
    parser = fresh_parser()
    parser.add_argument("-x", default=1)
    help_actions = [a for a in parser._actions if isinstance(a, HelpAction)]
    assert help_actions
    options = {opt for action in help_actions for opt in action.option_strings}
    assert set(flags) <= options

    # Forcing add_help=False does not remove the default help aliases
    parser = fresh_parser(add_help=False)
    parser.add_argument("-x", default=1)
    help_actions = [a for a in parser._actions if isinstance(a, HelpAction)]
    options = {opt for action in help_actions for opt in action.option_strings}
    assert set(flags) <= options

    for flag in flags:
        parser = fresh_parser()
        parser.add_argument("-x", default=1)
        with pytest.raises(SystemExit) as exc:
            parser.parse_args([flag], _internal=True)
        assert exc.value.code == 0


def test_choices_are_typed_consistently():
    """Pipeline option choices are typed consistently with their converters."""
    from pipen_args.defaults import PIPEN_ARGS

    level_words = ["debug", "info", "warning", "error", "critical"]
    level_strategy = st.sampled_from(level_words).flatmap(
        lambda word: st.tuples(*[st.booleans() for _ in word]).map(
            lambda bits: "".join(
                ch.upper() if bit else ch for ch, bit in zip(word, bits)
            )
        )
    )
    cache_raw = st.sampled_from(["true", "false", "True", "False", "force"])

    @given(level=level_strategy, cache_s=cache_raw)
    @settings(max_examples=50, deadline=None, database=None)
    def check(level, cache_s):
        parser = fresh_parser()
        parser.add_argument("--loglevel", **PIPEN_ARGS["loglevel"])
        parser.add_argument("--cache", **PIPEN_ARGS["cache"])
        ns = parser.parse_args(
            ["--loglevel", level, "--cache", cache_s],
            _internal=True,
        )
        assert ns.loglevel == level.upper()
        if cache_s.lower() in ("true", "false"):
            expected_cache = cache_s.lower() == "true"
        else:
            expected_cache = cache_s
        assert ns.cache == expected_cache
        if isinstance(expected_cache, bool):
            assert type(ns.cache) is bool

    check()


def test_proc_arg_defaults_isolated_between_procs():
    """Proc-level defaults follow each proc and do not mutate global PIPEN_ARGS."""
    from pipen_args.defaults import PIPEN_ARGS

    name_suffix = st.from_regex(r"[a-z]{1,3}", fullmatch=True)

    @given(
        suffix=name_suffix,
        forks_a=st.integers(1, 10),
        forks_b=st.integers(11, 20),
        cache_a=st.sampled_from([True, False, "force"]),
        scheduler_a=st.from_regex(r"[a-z][a-z0-9_-]{0,6}", fullmatch=True),
        plugin_val=st.integers(0, 99),
    )
    @settings(max_examples=30, deadline=None, database=None)
    def check(suffix, forks_a, forks_b, cache_a, scheduler_a, plugin_val):
        parser = fresh_parser()
        proc_a = make_proc(
            f"PA{suffix}",
            cache=cache_a,
            forks=forks_a,
            scheduler=scheduler_a,
            plugin_opts={"k": plugin_val},
            scheduler_opts={"s": plugin_val},
        )
        proc_b = make_proc(
            f"PB{suffix}",
            forks=forks_b,
        )
        before = {
            key: copy.deepcopy(dict(PIPEN_ARGS[key]))
            for key in (
                "cache",
                "forks",
                "scheduler",
                "plugin_opts",
                "scheduler_opts",
                "dirsig",
                "lang",
            )
        }
        parser._add_proc_args(proc_a, is_start=False, hide=False, flatten=False)
        parser._add_proc_args(proc_b, is_start=False, hide=False, flatten=False)

        for key in ("cache", "forks", "scheduler"):
            action = parser.get_action(f"{proc_a.name}.{key}", include_ns_group=True)
            assert action.default == getattr(proc_a, key)
        for key in ("plugin_opts", "scheduler_opts"):
            action = parser.get_action(f"{proc_a.name}.{key}", include_ns_group=True)
            assert action.default == getattr(proc_a, key)
        action_b = parser.get_action(f"{proc_b.name}.forks", include_ns_group=True)
        expected_b = getattr(proc_b, "forks", None)
        if expected_b is None:
            expected_b = PIPEN_ARGS["forks"].get("default", None)
        assert action_b.default == expected_b

        after = {
            key: copy.deepcopy(dict(PIPEN_ARGS[key]))
            for key in before
        }
        assert after == before

    check()


def test_parser_singleton_initializes_once():
    """Repeated Parser() calls return the same instance without adding actions."""
    from pipen_args.parser_ import Parser

    @given(calls=st.integers(2, 10))
    @settings(max_examples=30, deadline=None, database=None)
    def check(calls):
        parser = fresh_parser()
        parser.add_extra_argument("--foo", default=1)
        n_actions = len(parser._actions)
        for _ in range(calls):
            assert Parser() is parser
        assert len(parser._actions) == n_actions

    check()


def test_flatten_proc_args_auto_resolution(tmp_path):
    """flatten_proc_args='auto' is True only for a single-process pipeline."""
    from pipen import Pipen
    from pipen_args import Parser

    single = Pipen(name="single", desc="d").set_start(_FlatSingle)
    pipe_single = load_in_proc(
        single,
        ["--outdir", str(tmp_path / "out1"), "--workdir", str(tmp_path / "wd1")],
    )
    assert len(pipe_single.procs) == 1
    assert Parser().flatten_proc_args is True

    multi = Pipen(name="multi", desc="d").set_start(_FlatFirst)
    pipe_multi = load_in_proc(
        multi,
        ["--outdir", str(tmp_path / "out2"), "--workdir", str(tmp_path / "wd2")],
    )
    assert len(pipe_multi.procs) > 1
    assert Parser().flatten_proc_args is False


def test_multiline_proc_description_in_help():
    """All lines of a multiline process description are kept in parser help."""
    @given(
        summary=st.from_regex(r"[a-z]{4,8}", fullmatch=True),
        long1=st.from_regex(r"[a-z]{4,8}", fullmatch=True),
        long2=st.from_regex(r"[a-z]{4,8}", fullmatch=True),
    )
    @settings(max_examples=30, deadline=None, database=None)
    def check(summary, long1, long2):
        doc = (
            f"Summary {summary}\n\n"
            f"Line one {long1}\n"
            f"Line two {long2}\n\n"
            "Input:\n"
            "    a: input a\n\n"
            "Output:\n"
            "    b: output b\n"
        )
        P = make_proc("MultiDescProc", doc=doc)
        parser = fresh_parser()
        parser._add_proc_args(P, is_start=True, hide=False, flatten=True)
        description = parser.description or ""
        assert summary in description
        assert long1 in description
        assert long2 in description
        help_ = parser.format_help()
        assert summary in help_
        assert long1 in help_
        assert long2 in help_

    check()


def test_hidden_proc_output_omitted_from_normal_help():
    """Hidden process output options are omitted from help, unlike visible ones."""
    P = make_proc("HideProc", output="b:var")
    parser = fresh_parser()
    parser._add_proc_args(P, is_start=False, hide=False, flatten=False)
    assert "--HideProc.out.b" in parser.format_help(plus=False)

    parser = fresh_parser()
    parser._add_proc_args(P, is_start=False, hide=True, flatten=False)
    normal_help = parser.format_help(plus=False)
    assert "--HideProc.out.b" not in normal_help
