"""General property tests for output overrides and argument dumping."""

import asyncio
import json
from argparse import Namespace
from pathlib import Path
from unittest.mock import MagicMock

from hypothesis import given, settings, strategies as st
from pipen import Proc

from .conftest import fresh_parser


def _load_toml(text):
    try:
        import tomllib

        return tomllib.loads(text)
    except ImportError:  # pragma: no cover
        import rtoml

        return rtoml.loads(text)


class _CloudParent:
    def __init__(self, path):
        self._path = path

    async def a_mkdir(self, parents=False, exist_ok=False):
        self._path.mkdir(parents=parents, exist_ok=exist_ok)


class _CloudWriter:
    def __init__(self, fileobj):
        self._fileobj = fileobj

    async def writelines(self, lines):
        self._fileobj.writelines(lines)


class _CloudFile:
    def __init__(self, path):
        self._path = path

    async def __aenter__(self):
        self._f = open(self._path, "w", encoding="utf-8")
        return _CloudWriter(self._f)

    async def __aexit__(self, exc_type, exc, tb):
        self._f.close()


class _CloudPath:
    """A cloud-like path object exposing only the PanPath async API."""

    def __init__(self, path):
        self._path = Path(path)
        self.parent = _CloudParent(self._path.parent)

    def a_open(self, mode="w"):
        return _CloudFile(self._path)

    @property
    def path(self):
        return self._path


def test_out_override_roundtrip_and_parser_defaults():
    """--out.<key> defaults stay absent while replace_output_value preserves shape/type."""
    from pipen_args.utils import replace_output_value

    doc = (
        "A process\n\n"
        "Input:\n"
        "    a: input a\n\n"
        "Output:\n"
        "    b: output b\n"
    )
    P = make_out_proc(doc)
    parser = fresh_parser()
    parser._add_proc_args(P, is_start=True, hide=False, flatten=False)
    action = parser.get_action("OutProc.out.b", include_ns_group=True)
    assert action is not None
    assert action.default is None
    assert "[default: b.txt]" in (action.help or "")

    ident = st.from_regex(r"[a-z][a-z0-9_]{0,4}", fullmatch=True)
    val = st.text(alphabet="abcXYZ012._-é", min_size=1, max_size=6)
    typ = st.sampled_from([None, "file", "dir", "var"])

    @given(
        key=ident,
        target_type=typ,
        old=val,
        new=val,
        as_list=st.booleans(),
        others=st.lists(
            st.tuples(ident, typ, val),
            max_size=3,
            unique_by=lambda item: item[0],
        ),
        position=st.integers(0, 3),
    )
    @settings(max_examples=50, deadline=None, database=None)
    def check(key, target_type, old, new, as_list, others, position):
        if any(item[0] == key for item in others):
            return

        def item_str(k, t, v):
            return f"{k}:{v}" if t is None else f"{k}:{t}:{v}"

        other_items = [item_str(*item) for item in others]
        target_item = item_str(key, target_type, old)
        items = list(other_items)
        items.insert(min(position, len(items)), target_item)
        expected_items = list(other_items)
        expected_items.insert(
            min(position, len(expected_items)),
            item_str(key, target_type, new),
        )
        declaration = items if as_list else ", ".join(items)
        result = replace_output_value(declaration, key, new)
        if as_list:
            assert isinstance(result, list)
            assert result == expected_items
        else:
            assert isinstance(result, str)
            assert result == ",".join(expected_items)
        assert replace_output_value(result, key, new) == result

    check()

    assert replace_output_value("b:file:b.txt", "b", "c.txt") == "b:file:c.txt"
    assert replace_output_value(["b:file:b", "a:var:1"], "a", "2") == [
        "b:file:b",
        "a:var:2",
    ]
    try:
        replace_output_value("b:file:b.txt", "u_n_d_e_f_i_n_e_d", "x")
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("unknown output key must raise ValueError")
    try:
        replace_output_value({"b": "file:b.txt"}, "b", "x")
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("non-string/list output declaration must raise")


def make_out_proc(doc):
    return type(
        "OutProc",
        (Proc,),
        {
            "__doc__": doc,
            "__module__": __name__,
            "input": "a",
            "output": "b:file:b.txt",
            "script": "echo x",
        },
    )


def test_dump_args_writes_to_cloud_like_path_creating_parents(tmp_path):
    """dump_args uses the PanPath-style async API and creates missing parents."""
    from panpath import PanPath

    from pipen_args.utils import dump_args

    scalar = st.one_of(
        st.integers(-100, 100),
        st.booleans(),
        st.text(alphabet="abcXYZ012_-é ", max_size=6),
    )
    list_of_scalar = st.lists(scalar, max_size=3)
    key_str = st.from_regex(r"[A-Za-z][A-Za-z0-9_]{0,3}", fullmatch=True)
    json_value = st.one_of(
        scalar,
        list_of_scalar,
        st.dictionaries(
            key_str,
            st.one_of(
                scalar,
                list_of_scalar,
                st.dictionaries(key_str, scalar, min_size=1, max_size=2),
            ),
            min_size=1,
            max_size=3,
        ),
        st.dictionaries(
            key_str,
            st.dictionaries(key_str, scalar, min_size=1, max_size=2),
            min_size=1,
            max_size=2,
        ),
    )
    sub = st.from_regex(r"[a-z][a-z0-9_-]{0,5}", fullmatch=True)

    @given(value=json_value, subdir=sub)
    @settings(max_examples=15, deadline=None, database=None)
    def check(value, subdir):
        parser = fresh_parser()
        parser.add_argument("--val", type="json", help="the value")
        ns = parser.parse_args(
            ["--val", json.dumps(value)],
            _internal=True,
        )

        cloud_dest = _CloudPath(tmp_path / subdir / "nested" / "args.toml")
        asyncio.run(dump_args(parser, ns, cloud_dest, []))
        assert cloud_dest.path.is_file()
        content = cloud_dest.path.read_text(encoding="utf-8")
        assert _load_toml(content) == {"val": value}

        real_dest = PanPath(tmp_path / subdir / "pan" / "args.toml")
        asyncio.run(dump_args(parser, ns, real_dest, []))
        assert Path(str(real_dest)).is_file()
        assert _load_toml(Path(str(real_dest)).read_text(encoding="utf-8")) == {
            "val": value
        }

    check()


def test_dump_envs_json_merges_to_envs_depth():
    """JSON env values are dumped merged with their defaults up to envs_depth."""
    from argx.action import HelpAction
    from argx.action import NamespaceAction
    from argx.parser import ArgumentParser, _NamespaceArgumentGroup
    from pipen.utils import update_dict

    from pipen_args.utils import _dump_dict

    @given(
        base=st.integers(0, 99),
        override_c=st.integers(0, 99),
        override_x=st.integers(0, 99),
        depth=st.integers(1, 4),
        flattened=st.booleans(),
    )
    @settings(max_examples=50, deadline=None, database=None)
    def check(base, override_c, override_x, depth, flattened):
        default = {"a": {"b": {"c": base}, "x": base}, "top": base}
        override = {"a": {"b": {"c": override_c}, "x": override_x}}
        expected = update_dict(default, override, depth - 1) if depth > 1 else override

        parser = ArgumentParser()
        if flattened:
            parser._actions = []
            parser._action_groups = []
            group = MagicMock(
                dest="envs",
                spec=_NamespaceArgumentGroup,
                help="Envs",
            )
            group.name = "envs"
            parser._actions.append(group)
            env_arg = MagicMock(
                dest="envs.arg2",
                help="Argument 2",
                type="json",
                default=default,
            )
            parser._actions.append(env_arg)
            parsed_dict = {"envs": Namespace(arg2=override)}
            name2proc = {"Process": MagicMock(envs_depth=depth)}
            result = _dump_dict(
                parsed_dict,
                parser,
                {},
                {},
                name2proc,
                None,
            )
            parsed = _load_toml("".join(result))
            assert parsed["envs"]["arg2"] == expected
        else:
            parser._actions = [MagicMock(dest="help", spec=HelpAction)]
            parser._action_groups = []
            group = MagicMock(spec=_NamespaceArgumentGroup)
            group.name = "proc1"
            parser._action_groups.append(group)
            proc_envs = MagicMock(
                dest="proc1.envs",
                help="Argument envs",
                spec=NamespaceAction,
            )
            parser._actions.append(proc_envs)
            env_arg = MagicMock(
                dest="proc1.envs.a",
                help="Env a",
                type="json",
                default=default,
            )
            parser._actions.append(env_arg)
            parsed_dict = {
                "proc1": Namespace(envs=Namespace(a=override)),
                "proc1.envs.a": override,
            }
            name2proc = {"proc1": MagicMock(envs_depth=depth)}
            result = _dump_dict(
                parsed_dict,
                parser,
                {"proc1": None},
                set(),
                name2proc,
                None,
            )
            parsed = _load_toml("".join(result))
            assert parsed["proc1"]["envs"]["a"] == expected

    check()


class _FakeParser:
    def __init__(self, actions):
        self._actions_map = actions

    def get_action(self, key, include_ns_group=False):
        return self._actions_map.get(key)


def test_dump_preserves_values_help_and_table_order():
    """Argument dumps keep scalar values, help comments, table order, and skip noise."""
    from argx.action import HelpAction, NamespaceAction

    from pipen_args.utils import _dump_dict

    key_st = st.from_regex(r"k[a-z][0-9]?", fullmatch=True)
    scalar_val = st.one_of(
        st.integers(-100, 100),
        st.booleans(),
        st.text(alphabet="abcXYZ012 _-é", max_size=6),
    )

    @given(
        keys=st.lists(key_st, min_size=2, max_size=4, unique=True),
        values=st.lists(scalar_val, min_size=4, max_size=4),
        group_val=scalar_val,
        ns_val=scalar_val,
    )
    @settings(max_examples=30, deadline=None, database=None)
    def check(keys, values, group_val, ns_val):
        actions = {
            "help": MagicMock(dest="help", spec=HelpAction),
            "ns": MagicMock(dest="ns", spec=NamespaceAction, help="ns help"),
            "ns.inner": MagicMock(
                dest="ns.inner",
                help="inner ns help",
                type=None,
                default=None,
            ),
            "nonekey": MagicMock(
                dest="nonekey",
                help="none help",
                type=None,
                default=None,
            ),
            "pathkey": MagicMock(
                dest="pathkey",
                help="path help",
                type=None,
                default=None,
            ),
        }
        for key, value in zip(keys, values):
            actions[key] = MagicMock(
                dest=key,
                help=f"help for {key}",
                type=None,
                default=None,
            )

        parsed = {
            "ns": Namespace(inner=ns_val),
            "grp": {"inner": group_val},
            "nonekey": None,
            "dotted.x": "ignored",
            "__private": "ignored",
            "pathkey": Path("/tmp/x"),
        }
        parsed.update(dict(zip(keys, values[: len(keys)])))
        result = _dump_dict(
            parsed,
            _FakeParser(actions),
            {},
            set(),
            {},
            None,
        )
        text = "".join(result)
        data = _load_toml(text)
        expected = dict(zip(keys, values[: len(keys)]))
        expected.update(
            {
                "grp": {"inner": group_val},
                "ns": {"inner": ns_val},
                "pathkey": "/tmp/x",
            }
        )
        assert data == expected
        assert "## nonekey = None" in text
        assert "dotted.x" not in text
        assert "__private" not in text
        for key in keys:
            assert f"# help for {key}" in text
        assert "# ns help" in text
        assert "help for" in text
        table_pos = min(text.index("[grp]"), text.index("[ns]"))
        for key in keys:
            assert text.index(f"{key} = ") < table_pos

    check()
