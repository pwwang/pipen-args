"""General property tests for the pipen-args plugin behaviour."""

import json
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

from .conftest import basic_args, load_in_proc, make_proc


def test_plugin_config_options_preserved_on_init(tmp_path):
    """Pipeline config options survive plugin.on_init and merge with CLI options."""
    import pipen_args.plugin as argsplugin

    @given(
        kept=st.from_regex(r"[a-z]{2,5}", fullmatch=True),
        extra=st.from_regex(r"[a-z]{2,5}", fullmatch=True),
    )
    @settings(max_examples=10, deadline=None, database=None)
    def check(kept, extra):
        P = make_proc("ConfigProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        for key in ("plugin_opts", "template_opts", "scheduler_opts"):
            pipeline.config[key]["kept"] = kept
        args = basic_args(tmp_path) + [
            "--plugin_opts",
            json.dumps({"cli": extra}),
            "--template_opts",
            json.dumps({"cli": extra}),
            "--scheduler_opts",
            json.dumps({"cli": extra}),
        ]
        pipe = load_in_proc(pipeline, args)
        for key in ("plugin_opts", "template_opts", "scheduler_opts"):
            assert pipe.config[key]["kept"] == kept
            assert pipe.config[key]["cli"] == extra

    check()
    assert argsplugin is not None


def test_profile_selection_loads_config(tmp_path, monkeypatch):
    """CLI --profile and preset pipeline profile select and load the right config."""
    import pipen_args.plugin as argsplugin

    config_file = tmp_path / ".pipen.toml"
    config_file.write_text(
        "[p1.scheduler_opts]\nfoo = 1\n\n[p2.scheduler_opts]\nfoo = 2\n"
    )
    monkeypatch.setattr(argsplugin, "CONFIG_FILES", (config_file,))
    monkeypatch.setattr("pipen.pipen.CONFIG_FILES", (config_file,))

    @given(
        cli=st.sampled_from(["p1", "p2"]),
        preset=st.sampled_from([None, "p1", "p2"]),
    )
    @settings(max_examples=10, deadline=None, database=None)
    def check(cli, preset):
        P = make_proc("ProfileProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        if preset is not None:
            pipeline.profile = preset
        args = basic_args(tmp_path) + ["--profile", cli]
        pipe = load_in_proc(pipeline, args)
        selected = preset if preset is not None else cli
        assert pipe.profile == selected
        expected_foo = 1 if selected == "p1" else 2
        assert pipe.config.scheduler_opts.foo == expected_foo
        joined = "\n".join(argsplugin.warns)
        if preset is not None:
            assert "`profile` is given by a higher priority" in joined
        else:
            assert "`profile` is given by a higher priority" not in joined

    check()


def test_args_plugin_priority_is_negative():
    """ArgsPlugin declares a negative priority so it initializes after core plugins."""
    from pipen_args.plugin import ArgsPlugin

    assert isinstance(ArgsPlugin.priority, int)
    assert ArgsPlugin.priority < 0
    assert ArgsPlugin.priority == -9


def test_proc_defaults_survive_absent_cli_options(tmp_path):
    """Class-level process settings are not overwritten when CLI options are absent."""
    @given(
        lang=st.sampled_from(["bash", "python", "perl"]),
        cache=st.sampled_from([True, False, "force"]),
        error_strategy=st.sampled_from(["ignore", "halt", "retry"]),
        forks=st.integers(1, 16),
        num_retries=st.integers(0, 5),
        scheduler=st.sampled_from(["local", "slurm", "sge"]),
    )
    @settings(max_examples=10, deadline=None, database=None)
    def check(lang, cache, error_strategy, forks, num_retries, scheduler):
        P = make_proc(
            "DefaultsProc",
            lang=lang,
            cache=cache,
            error_strategy=error_strategy,
            forks=forks,
            num_retries=num_retries,
            scheduler=scheduler,
        )
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        pipe = load_in_proc(pipeline, basic_args(tmp_path))
        proc = pipe.procs[0]
        assert proc.lang == lang
        assert proc.cache == cache
        assert proc.error_strategy == error_strategy
        assert proc.forks == forks
        assert proc.num_retries == num_retries
        assert proc.scheduler == scheduler

    check()


def test_no_false_dir_warnings_with_preset_dirs(tmp_path):
    """Preset outdir/workdir matching defaults produce no higher-priority warnings."""
    import pipen_args.plugin as argsplugin

    @given(tag=st.from_regex(r"[a-z]{2,5}", fullmatch=True))
    @settings(max_examples=8, deadline=None, database=None)
    def check(tag):
        P = make_proc("PresetDirsProc")
        hi_out = tmp_path / f"hi_out_{tag}"
        hi_wd = tmp_path / f"hi_wd_{tag}"
        pipeline = __import__("pipen").Pipen(
            name="test",
            desc="test pipeline",
            outdir=str(hi_out),
            workdir=str(hi_wd),
        ).set_start(P)
        pipe = load_in_proc(pipeline, [])
        assert Path(str(pipe.outdir)).resolve() == hi_out.resolve()
        assert Path(str(pipe.workdir)).resolve() == (hi_wd / "test").resolve()
        joined = "\n".join(argsplugin.warns)
        assert "`outdir` is given by a higher priority" not in joined
        assert "`workdir` is given by a higher priority" not in joined

    check()


def test_higher_priority_dirs_win_with_deferred_warnings(tmp_path):
    """Higher-priority pipeline settings win over CLI dirs and warn on start."""
    import pipen_args.plugin as argsplugin

    P = make_proc("HigherProc")
    hi_out = tmp_path / "out_hi"
    hi_wd = tmp_path / "wd_hi"
    pipeline = __import__("pipen").Pipen(
        name="test",
        desc="test pipeline",
        forks=2,
        outdir=str(hi_out),
        workdir=str(hi_wd),
        template_opts={"a": 1},
    ).set_start(P)
    pipe = load_in_proc(
        pipeline,
        [
            "--forks",
            "4",
            "--outdir",
            str(tmp_path / "out_cli"),
            "--workdir",
            str(tmp_path / "wd_cli"),
            "--template_opts",
            '{"a": 2}',
        ],
    )
    assert pipe.config.forks == 2
    assert Path(str(pipe.outdir)).resolve() == hi_out.resolve()
    assert Path(str(pipe.workdir)).resolve() == (hi_wd / "test").resolve()
    assert pipe.config.template_opts["a"] == 1
    joined = "\n".join(argsplugin.warns)
    assert "`forks` is given by a higher priority" in joined
    assert "`outdir` is given by a higher priority" in joined
    assert "`workdir` is given by a higher priority" in joined
    assert "`template_opts.a` is given by a higher priority" in joined


def test_cli_workdir_and_outdir_are_honored(tmp_path):
    """--workdir and --outdir from the command line are applied to the pipeline."""
    @given(
        outname=st.from_regex(r"[a-z]{2,5}", fullmatch=True),
        wdname=st.from_regex(r"[a-z]{2,5}", fullmatch=True),
    )
    @settings(max_examples=8, deadline=None, database=None)
    def check(outname, wdname):
        P = make_proc("DirsProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        outdir = tmp_path / f"cli_out_{outname}"
        wdbase = tmp_path / f"cli_wd_{wdname}"
        pipe = load_in_proc(
            pipeline,
            ["--outdir", str(outdir), "--workdir", str(wdbase)],
        )
        assert Path(str(pipe.outdir)).resolve() == outdir.resolve()
        assert Path(str(pipe.workdir)).resolve() == (wdbase / "test").resolve()

    check()


def test_name_change_infers_outdir_and_workdir(tmp_path):
    """Changing --name updates the inferred default outdir and workdir."""
    @given(name=st.from_regex(r"[a-z][a-z0-9_-]{0,8}", fullmatch=True))
    @settings(max_examples=8, deadline=None, database=None)
    def check(name):
        P = make_proc("NameProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        pipe = load_in_proc(pipeline, ["--name", name])
        assert pipe.name == name
        assert str(pipe.outdir).endswith(f"{name}-output")
        assert Path(str(pipe.workdir)).name == name

    check()


def test_single_proc_option_defaults_from_proc(tmp_path):
    """A flattened single-proc pipeline keeps its option defaults from the proc."""
    @given(
        cache=st.sampled_from([True, False, "force"]),
        forks=st.integers(1, 16),
        scheduler=st.sampled_from(["local", "slurm", "sge"]),
        optval=st.integers(0, 99),
    )
    @settings(max_examples=8, deadline=None, database=None)
    def check(cache, forks, scheduler, optval):
        P = make_proc(
            "SingleDefaultsProc",
            cache=cache,
            forks=forks,
            scheduler=scheduler,
            scheduler_opts={"a": optval},
            plugin_opts={"p": optval},
        )
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        pipe = load_in_proc(pipeline, basic_args(tmp_path))
        proc = pipe.procs[0]
        assert proc.cache == cache
        assert proc.forks == forks
        assert proc.scheduler == scheduler
        assert proc.scheduler_opts["a"] == optval
        assert proc.plugin_opts["p"] == optval

    check()


def test_pipeline_desc_none_renders_help(tmp_path):
    """A pipeline with desc=None initializes and renders help without crashing."""
    from pipen_args import Parser

    @given(
        desc=st.one_of(
            st.none(),
            st.text(alphabet="abc xyz-_é", max_size=8),
        )
    )
    @settings(max_examples=8, deadline=None, database=None)
    def check(desc):
        P = make_proc("DescProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc=desc
        ).set_start(P)
        pipe = load_in_proc(pipeline, basic_args(tmp_path))
        assert pipe.name == "test"
        assert "Usage" in Parser().format_help()

    check()


def test_proc_scheduler_passed_to_process(tmp_path):
    """Per-process --<Proc>.scheduler is parsed and applied to the process."""
    @given(sched=st.from_regex(r"[a-z][a-z0-9_-]{0,8}", fullmatch=True))
    @settings(max_examples=10, deadline=None, database=None)
    def check(sched):
        P = make_proc("SchedProc")
        pipeline = __import__("pipen").Pipen(
            name="test", desc="test pipeline"
        ).set_start(P)
        pipe = load_in_proc(
            pipeline,
            basic_args(tmp_path) + ["--SchedProc.scheduler", sched],
            flatten="false",
        )
        assert pipe.procs[0].scheduler == sched

    check()
