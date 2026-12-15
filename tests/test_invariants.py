import pytest
from hypothesis import given, settings, strategies as st

from pipen_args.utils import hyphenate_arg, replace_output_value


@given(st.text(alphabet="ab_-", min_size=1, max_size=8))
@settings(max_examples=100, deadline=None)
def test_hyphenate_arg(arg):
    out = hyphenate_arg(arg)
    no_h = arg.lstrip("-")
    lead = arg[: len(arg) - len(no_h)]
    if "_" in no_h:
        assert out == [lead + no_h, lead + no_h.replace("_", "-")]
    else:
        assert out == [arg]


def test_replace_output_value():
    assert replace_output_value("out:file:a.txt,txt:var:x", "out", "b.txt") == "out:file:b.txt,txt:var:x"
    assert replace_output_value(["out:dir:d", "v:v1"], "v", "v2") == ["out:dir:d", "v:v2"]
    with pytest.raises(ValueError):
        replace_output_value("out:file:a.txt", "missing", "x")
    with pytest.raises(ValueError):
        replace_output_value(123, "out", "x")


def test_extra_argument_cannot_be_required():
    from pipen_args.parser_ import Parser
    from pipen_args.defaults import PIPEN_ARGS  # noqa: F401
    # constructing Parser requires argx.ArgumentParser machinery; instantiate directly
    p = Parser()
    with pytest.raises(ValueError):
        p.add_extra_argument("--foo", required=True)
    a = p.add_extra_argument("--foo", help="ok")
    assert a.dest == "foo"
