# Property Test Mapping — pipen-args

- **Repo:** pipen-args
- **Branch:** property-tests
- **Base:** origin/master
- **Command:** `/home/pwwang/github/pipen-args/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- **Test count:** 28

## Per-test invariants

### `tests/property/test_dump_properties.py::test_out_override_roundtrip_and_parser_defaults`

- **Invariant:** Output declarations can be overridden per key while preserving declaration shape, item type, other items and idempotency, and --out.<key> argument defaults stay absent until explicitly given.
- **Primary fix:** `a21f290d71817a9c116b5604521623facc1a19ee` (fix: honor --out.<key> arguments instead of silently ignoring them)
- **Pre-fix buggy behaviour the test should expose:** The parser used the declared output value as the --out.<key> argument default, making an explicit override indistinguishable from an absent one, and the parsed out namespace was dropped so --out.<key> was silently ignored (and replace_output_value did not exist).
- **Related commits:** none beyond the primary fix

### `tests/property/test_dump_properties.py::test_dump_args_writes_to_cloud_like_path_creating_parents`

- **Invariant:** Argument dumps write through PanPath-style path objects (cloud or local), create missing parent directories, and produce parseable TOML.
- **Primary fix:** `5a60147e7fba689306401d0498db293bfd31f2b0` (fix: use ".open()" instead of "open()" for dumped_file in dump_args to make cloud paths work)
- **Pre-fix buggy behaviour the test should expose:** dump_args called builtin open() on dumped_file instead of using the path object's own open API, so cloud-like PanPath objects could not be written.
- **Related commits:** none beyond the primary fix

### `tests/property/test_dump_properties.py::test_dump_envs_json_merges_to_envs_depth`

- **Invariant:** Dumping JSON env values merges them with their declared defaults up to each process's envs_depth before serializing TOML.
- **Primary fix:** `6d6b2822ffb0015305ae88b829856c2ea3735505` (fix: fix envs_depth not working for json envs items)
- **Pre-fix buggy behaviour the test should expose:** envs_depth was ignored when dumping JSON env items; dumped values were written unmerged with their declared defaults.
- **Related commits:** none beyond the primary fix

### `tests/property/test_dump_properties.py::test_dump_preserves_values_help_and_table_order`

- **Invariant:** Argument dumping preserves scalar, dict and namespace values and help comments, skips help/dotted/private keys, comments out None values, and orders scalars before tables.
- **Primary fix:** `3be3b63569c8c1ca25e57fe97eb70670f7e9faf0` (fix: fix argument dumping)
- **Pre-fix buggy behaviour the test should expose:** The old dumper emitted JSON-like inline dicts, misordered or missed process/group tables, and could produce invalid TOML, so dumped arguments did not round-trip and ordering was unstable.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_pre_parse_nested_arguments`

- **Invariant:** _pre_parse turns --ns.a.b, --ns.x[i].y and --ns.x[i] options into the corresponding nested dict/list structures while removing only matched arguments.
- **Primary fix:** `f19d18101835d4e4aa9f796483b853fb9fa201c7` (fix: improve handling of nested arguments in pre-parser)
- **Pre-fix buggy behaviour the test should expose:** Nested list-of-dict options such as x[0].y lost the inner mapping because the list slot stored the scalar value instead of the inner nested dict.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_help_percent_sign_in_declared_output`

- **Invariant:** Declared output defaults containing percent signs render literally in help without %-formatting errors or doubled percents.
- **Primary fix:** `6ef292d7bbb56a21b1a89bcd6bf539c94d379fdd` (fix: escape percent signs in help text to prevent rendering issues)
- **Pre-fix buggy behaviour the test should expose:** The declared output value was appended to help unescaped, so argparse %-formatting crashed or mangled help text containing percent signs.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_parser_help_flags_all_aliases`

- **Invariant:** The parser always accepts all four help aliases -h/--help/-h+/--help+ (even when add_help is overridden) and exits cleanly.
- **Primary fix:** `425f523a34ea95fffe17fc8d47eb041fca1899ec` (fix: update default add_help option to include multiple help flags)
- **Pre-fix buggy behaviour the test should expose:** The default add_help configuration only included the basic help flags, so -h+/--help+ were not recognized.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_choices_are_typed_consistently`

- **Invariant:** Choices are declared with the same type as their converted values: loglevel accepts any case and cache accepts booleans and force.
- **Primary fix:** `f337092e28ba066981ff41cce85fcb1d13b96bc9` (🐛 Fix choices options)
- **Pre-fix buggy behaviour the test should expose:** loglevel choices were lowercase while type=str.upper and cache choices were strings True/False while type=auto produced bools, so valid values were rejected.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_proc_arg_defaults_isolated_between_procs`

- **Invariant:** Per-process argument defaults come from each process's own attributes with fallback to pipeline defaults, without mutating global PIPEN_ARGS or leaking between processes.
- **Primary fix:** `8661c3def812bd7e40df562c5778625305518f17` (🐛 Fix proc values not used as default)
- **Pre-fix buggy behaviour the test should expose:** The parser mutated shared PIPEN_ARGS entries when applying process defaults and did not properly fall back to pipeline defaults, leaking defaults across processes.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_parser_singleton_initializes_once`

- **Invariant:** Parser() is a singleton whose initialization runs once; repeated construction returns the same parser without adding actions.
- **Primary fix:** `91f17cee1f86c58239372f5fcbfd15df058a764f` (🩹 Add an example for hiding arguments from help page; and fix Args.__init__() called twice for instances.)
- **Pre-fix buggy behaviour the test should expose:** The old Args/parser initialization ran twice or was re-entered on repeated instance creation instead of yielding one initialized parser.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_flatten_proc_args_auto_resolution`

- **Invariant:** flatten_proc_args='auto' resolves to True only for single-process pipelines and False for multiprocess pipelines.
- **Primary fix:** `36b558cd80d6f111b06d0fee463ffb3dbec81a2a` (🐛 Fix flatten_proc_args auto turns to True when len procs > 1)
- **Pre-fix buggy behaviour the test should expose:** The auto setting turned True even when a pipeline had more than one process, enabling flattened-argument handling for multiprocess pipelines.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_multiline_proc_description_in_help`

- **Invariant:** Multiline process descriptions are preserved in full in the parser description and help output.
- **Primary fix:** `cdaa86f87424e3ec29cf6f21b5e6f054b888a5cf` (🩹 Fix only showing first line of multline descriptions)
- **Pre-fix buggy behaviour the test should expose:** Only the first line of a multiline description was shown; additional description lines were dropped.
- **Related commits:** none beyond the primary fix

### `tests/property/test_parser_properties.py::test_hidden_proc_output_omitted_from_normal_help`

- **Invariant:** Process output options are visible when the process is shown but hidden from normal help when args_hide/hide is True.
- **Primary fix:** `f4e36f1038bafe5551249b71c48364b18a873ed9` (🩹 Fix output not hidden when `args_hide` is True)
- **Pre-fix buggy behaviour the test should expose:** When args_hide was True the process namespace was hidden but its output options were still shown in normal help.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_plugin_config_options_preserved_on_init`

- **Invariant:** Pipeline config options already present in pipen.config (plugin_opts/template_opts/scheduler_opts) survive plugin.on_init and merge with profile and CLI options.
- **Primary fix:** `e95a5e154c3579145ef9c13bab4b3435922aba1e` (fix: avoid override default plugin options by on_init hook)
- **Pre-fix buggy behaviour the test should expose:** on_init built merged options from only the profile/CLI config dict and dropped option values already in pipen.config, overriding pipeline defaults.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_profile_selection_loads_config`

- **Invariant:** The effective profile is the preset pipeline profile when set, otherwise CLI --profile, and its config is loaded; a higher-priority preset warns and is not overridden.
- **Primary fix:** `ac420947206a16b4acf200c37be36eafbbf36bc2` (fix: fix config lost when profile is preset)
- **Pre-fix buggy behaviour the test should expose:** CLI --profile could fail to apply, and when pipeline.profile was preset a CLI --profile overwrote it and lost the preset profile config instead of loading the preset profile.
- **Related commits:** `db112b5` Fix `--profile` not working

### `tests/property/test_plugin_properties.py::test_args_plugin_priority_is_negative`

- **Invariant:** ArgsPlugin declares negative priority (-9) so it initializes after core plugins.
- **Primary fix:** `45dba07eff2cd4a3833dc210019cba83e9b928e8` (🐛 Add priority to the plugin to fix pwwang/pipen-log2file#1 and potential future bugs alike)
- **Pre-fix buggy behaviour the test should expose:** ArgsPlugin had no negative priority, so plugin initialization order could run it before dependent plugins.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_proc_defaults_survive_absent_cli_options`

- **Invariant:** Absent CLI per-process options do not overwrite class-level process settings with None.
- **Primary fix:** `8a10bc1b4260c1b74385793812825bd2ebd0e333` (🐛 Fix proc attr being overwritten by None)
- **Pre-fix buggy behaviour the test should expose:** The plugin unconditionally assigned parsed process option values to each proc, overwriting class defaults with None when options were not given.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_no_false_dir_warnings_with_preset_dirs`

- **Invariant:** A preset outdir/workdir equal to the parsed/default value does not emit a higher-priority warning.
- **Primary fix:** `328ba8dcda0c8e067534ebe559e240eabf6d79e1` (🐛 Fix false warnings of outdir and workdir)
- **Pre-fix buggy behaviour the test should expose:** The warning branch only checked parsed.outdir/workdir is not None, emitting false higher-priority warnings even when CLI values were absent or equal to preset values.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_higher_priority_dirs_win_with_deferred_warnings`

- **Invariant:** CLI outdir/workdir/forks/template_opts are ignored with deferred warnings when the pipeline provides higher-priority values, which win.
- **Primary fix:** `3056534e4c3a45e180dfbf44d737cb39bb37f40c` (🐛 Fix --outdir and --workdir)
- **Pre-fix buggy behaviour the test should expose:** Outdir/workdir precedence logic in on_init used stale defaults, could warn incorrectly, and did not defer warnings consistently for printing at on_start.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_cli_workdir_and_outdir_are_honored`

- **Invariant:** --workdir and --outdir from the command line are honored as the pipeline's base directories, with the pipeline name appended to workdir.
- **Primary fix:** `dcb0dcf1a090e8db99e212c19f5be993f5c4ba77` (🐛 Fix --workdir not working)
- **Pre-fix buggy behaviour the test should expose:** The workdir CLI option was not parsed/applied correctly, so pipen.workdir fell back to the default instead of using --workdir (older versions also dropped --workdir).
- **Related commits:** `251b1a9` Fix `--workdir` not working

### `tests/property/test_plugin_properties.py::test_name_change_infers_outdir_and_workdir`

- **Invariant:** When --name changes the pipeline name, default outdir and workdir are inferred from the new name.
- **Primary fix:** `ce620f0154ee8438605f75f23d33b3d24cf034b0` (🐛 Fix outdir not working when name is given)
- **Pre-fix buggy behaviour the test should expose:** Changing the pipeline name did not update the inferred default outdir and derived workdir to use the new name.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_single_proc_option_defaults_from_proc`

- **Invariant:** A flattened single-process pipeline resolves option defaults from that process's settings rather than generic pipeline config defaults.
- **Primary fix:** `69a0f78872739cc5c340582989f648dd83938b29` (🐛 Fix wrong configs for single-proc pipeline)
- **Pre-fix buggy behaviour the test should expose:** Option defaults for a single-process pipeline were built from pipen.config before flatten auto-resolution, producing wrong configs and defaults for the process.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_pipeline_desc_none_renders_help`

- **Invariant:** A pipeline with desc=None still initializes and renders help without crashing.
- **Primary fix:** `aa9ba692b68d261371db5a658c41269268947204` (🐛 0.0.4: Fix when pipen.desc is `None`)
- **Pre-fix buggy behaviour the test should expose:** When pipen.desc was None, initialization crashed while constructing the parser description instead of handling None safely.
- **Related commits:** none beyond the primary fix

### `tests/property/test_plugin_properties.py::test_proc_scheduler_passed_to_process`

- **Invariant:** Per-process scheduler options (--<Proc>.scheduler) can be passed on the command line and are applied to the process.
- **Primary fix:** `70f4da7b73c80b43382ba5eb7c64c9e59564a4e6` (fix: allow scheduler for processes to be passed)
- **Pre-fix buggy behaviour the test should expose:** Scheduler settings for individual processes were not accepted and propagated by the parser and plugin, so per-process scheduler could not be passed.
- **Related commits:** none beyond the primary fix

### `tests/property/test_procgroup_properties.py::test_procgroup_opts_precedence`

- **Invariant:** ProcGroup opts precedence is constructor keyword opts over parsed CLI opts over DEFAULTS, with None values ignored.
- **Primary fix:** `1cc22bd32f2dafc1a6515a73345f5e8731f8c4db` (🔧 Fix opts not passed to procgroup not taking effect)
- **Pre-fix buggy behaviour the test should expose:** Constructor opts passed to a ProcGroup were not merged into the parsed opts, so keyword options did not take effect.
- **Related commits:** none beyond the primary fix

### `tests/property/test_procgroup_properties.py::test_procgroup_handles_absent_parsed_namespace`

- **Invariant:** When a ProcGroup's parsed namespace argument is absent or None, ProcGroup initialization does not crash and preserves DEFAULTS.
- **Primary fix:** `ebf756d6cd686b79008385ceb2f014775f5e4703` (🐛 Fix when `ProcGroup` argument is `None`)
- **Pre-fix buggy behaviour the test should expose:** A missing or None ProcGroup argument caused an error when updating opts instead of being treated as an empty mapping.
- **Related commits:** none beyond the primary fix

### `tests/property/test_procgroup_properties.py::test_procgroup_runtime_procs_loaded`

- **Invariant:** ProcGroup exposes opts, post_init results, and runtime procs and starts loaded from its add_proc methods.
- **Primary fix:** `cab9ae3894afdaeebd3d70625172b65a07f1e80c` (✅ Fix and add tests for procgroup)
- **Pre-fix buggy behaviour the test should expose:** ProcGroup used the old options attribute and manual proc iteration instead of _load_runtime_procs, so opts/procs/starts were not consistently initialized.
- **Related commits:** none beyond the primary fix

### `tests/property/test_procgroup_properties.py::test_procgroup_loads_as_pipeline`

- **Invariant:** A ProcGroup can be loaded directly as a pipeline with its CLI arguments and its generated processes built.
- **Primary fix:** `ca7d2850148099744c0e94799c15aea244211cda` (🐛 Fix error when loading the procgroup only)
- **Pre-fix buggy behaviour the test should expose:** Loading a pipeline containing only a ProcGroup raised an error during initialization instead of building its runtime processes.
- **Related commits:** none beyond the primary fix

## Per-commit mapping

| sha | date | module | subject | test / reason |
| --- | --- | --- | --- | --- |
| `6ef292d7bbb56a21b1a89bcd6bf539c94d379fdd` | 2026-10-08 | `pipen_args/parser_.py` | fix: escape percent signs in help text to prevent rendering issues | `tests/property/test_parser_properties.py::test_help_percent_sign_in_declared_output` |
| `a21f290d71817a9c116b5604521623facc1a19ee` | 2026-10-01 | `pipen_args/parser_.py` | fix: honor --out.<key> arguments instead of silently ignoring them | `tests/property/test_dump_properties.py::test_out_override_roundtrip_and_parser_defaults` |
| `0271dfdbf8da9759a970a5f5323d57a05a98a04f` | 2026-08-05 | `pipen_args/parser_.py` | style: fix pyright issues | typing/lint/style only - no runtime change (pyright suppression comments only) |
| `f19d18101835d4e4aa9f796483b853fb9fa201c7` | 2026-03-26 | `pipen_args/parser_.py` | fix: improve handling of nested arguments in pre-parser | `tests/property/test_parser_properties.py::test_pre_parse_nested_arguments` |
| `e95a5e154c3579145ef9c13bab4b3435922aba1e` | 2025-08-14 | `pipen_args/plugin.py` | fix: avoid override default plugin options by on_init hook | `tests/property/test_plugin_properties.py::test_plugin_config_options_preserved_on_init` |
| `5a60147e7fba689306401d0498db293bfd31f2b0` | 2025-08-10 | `pipen_args/utils.py` | fix: use ".open()" instead of "open()" for dumped_file in dump_args to make cloud paths work | `tests/property/test_dump_properties.py::test_dump_args_writes_to_cloud_like_path_creating_parents` |
| `6d6b2822ffb0015305ae88b829856c2ea3735505` | 2025-04-18 | `pipen_args/plugin.py` | fix: fix envs_depth not working for json envs items | `tests/property/test_dump_properties.py::test_dump_envs_json_merges_to_envs_depth` |
| `3be3b63569c8c1ca25e57fe97eb70670f7e9faf0` | 2025-02-14 | `pipen_args/defaults.py` | fix: fix argument dumping | `tests/property/test_dump_properties.py::test_dump_preserves_values_help_and_table_order` |
| `425f523a34ea95fffe17fc8d47eb041fca1899ec` | 2025-02-11 | `pipen_args/parser_.py` | fix: update default add_help option to include multiple help flags | `tests/property/test_parser_properties.py::test_parser_help_flags_all_aliases` |
| `ac420947206a16b4acf200c37be36eafbbf36bc2` | 2025-01-21 | `pipen_args/plugin.py` | fix: fix config lost when profile is preset | `tests/property/test_plugin_properties.py::test_profile_selection_loads_config` |
| `065789dd5fbeee6b629bde09500ab858481bcf66` | 2024-04-06 | `-` | tests: fix incorrect argument name in test_single_proc.py | tests only - fixes an argument name in an existing test |
| `70f4da7b73c80b43382ba5eb7c64c9e59564a4e6` | 2024-04-01 | `pipen_args/parser_.py` | fix: allow scheduler for processes to be passed | `tests/property/test_plugin_properties.py::test_proc_scheduler_passed_to_process` |
| `db112b5c0c5f439b58722dade9e5464105cd8249` | 2023-12-13 | `pipen_args/plugin.py` | Fix `--profile` not working | `tests/property/test_plugin_properties.py::test_profile_selection_loads_config` |
| `45dba07eff2cd4a3833dc210019cba83e9b928e8` | 2023-07-24 | `pipen_args/plugin.py` | 🐛 Add priority to the plugin to fix pwwang/pipen-log2file#1 and potential future bugs alike | `tests/property/test_plugin_properties.py::test_args_plugin_priority_is_negative` |
| `ca7d2850148099744c0e94799c15aea244211cda` | 2023-06-14 | `pipen_args/defaults.py` | 🐛 Fix error when loading the procgroup only | `tests/property/test_procgroup_properties.py::test_procgroup_loads_as_pipeline` |
| `ebf756d6cd686b79008385ceb2f014775f5e4703` | 2023-06-07 | `pipen_args/parser_.py` | 🐛 Fix when `ProcGroup` argument is `None` | `tests/property/test_procgroup_properties.py::test_procgroup_handles_absent_parsed_namespace` |
| `9f8c6a24e112cc4b42a6ada261697b6038478ece` | 2023-05-24 | `-` | 🐛 Fix Union type hint in run_pipeline function | tests only - fixes a Union type hint in tests/conftest.py |
| `8a10bc1b4260c1b74385793812825bd2ebd0e333` | 2023-04-17 | `pipen_args/plugin.py` | 🐛 Fix proc attr being overwritten by None | `tests/property/test_plugin_properties.py::test_proc_defaults_survive_absent_cli_options` |
| `328ba8dcda0c8e067534ebe559e240eabf6d79e1` | 2023-04-17 | `pipen_args/plugin.py` | 🐛 Fix false warnings of outdir and workdir | `tests/property/test_plugin_properties.py::test_no_false_dir_warnings_with_preset_dirs` |
| `3056534e4c3a45e180dfbf44d737cb39bb37f40c` | 2023-04-16 | `pipen_args/plugin.py` | 🐛 Fix --outdir and --workdir | `tests/property/test_plugin_properties.py::test_higher_priority_dirs_win_with_deferred_warnings` |
| `dcb0dcf1a090e8db99e212c19f5be993f5c4ba77` | 2023-04-16 | `pipen_args/defaults.py` | 🐛 Fix --workdir not working | `tests/property/test_plugin_properties.py::test_cli_workdir_and_outdir_are_honored` |
| `8661c3def812bd7e40df562c5778625305518f17` | 2023-04-14 | `pipen_args/parser_.py` | 🐛 Fix proc values not used as default | `tests/property/test_parser_properties.py::test_proc_arg_defaults_isolated_between_procs` |
| `49fe5556c457b7995933b07ebd0f55d63311dd17` | 2023-04-14 | `-` | 📝 Fix README.md | docs only - README.md |
| `2a133486c274ed56d62ac4990e96127a012f9d5c` | 2023-03-22 | `-` | 🐛Fix tests for ns action | tests only - updates tests for ns action |
| `1cc22bd32f2dafc1a6515a73345f5e8731f8c4db` | 2023-03-10 | `pipen_args/procgroup.py` | 🔧 Fix opts not passed to procgroup not taking effect | `tests/property/test_procgroup_properties.py::test_procgroup_opts_precedence` |
| `cab9ae3894afdaeebd3d70625172b65a07f1e80c` | 2023-03-03 | `pipen_args/procgroup.py` | ✅ Fix and add tests for procgroup | `tests/property/test_procgroup_properties.py::test_procgroup_runtime_procs_loaded` |
| `f337092e28ba066981ff41cce85fcb1d13b96bc9` | 2023-02-24 | `pipen_args/utils.py` | 🐛 Fix choices options | `tests/property/test_parser_properties.py::test_choices_are_typed_consistently` |
| `cd9b69f7aea3d0113d5c213d29d69e5bd490fafb` | 2023-02-24 | `pipen_args/utils.py` | 🚨 Fix typing for python 3.7 | typing/lint/style only - Python 3.7 typing compatibility |
| `36b558cd80d6f111b06d0fee463ffb3dbec81a2a` | 2023-01-25 | `pipen_args.py` | 🐛 Fix flatten_proc_args auto turns to True when len procs > 1 | `tests/property/test_parser_properties.py::test_flatten_proc_args_auto_resolution` |
| `ce620f0154ee8438605f75f23d33b3d24cf034b0` | 2023-01-25 | `pipen_args.py` | 🐛 Fix outdir not working when name is given | `tests/property/test_plugin_properties.py::test_name_change_infers_outdir_and_workdir` |
| `d0d3c69e7c8be69e5139a11d1b5b5c7b37233dd7` | 2022-12-06 | `examples/example-config.py` | 🚨 Fix linting for examples | typing/lint/style only - no runtime change (examples linting only) |
| `c5c52c17469e8dc78b6c4a06de338ea1a85db832` | 2022-11-18 | `pipen_args.py` | 🚨 Fix linting | typing/lint/style only - no runtime change (help wording lint fix) |
| `69a0f78872739cc5c340582989f648dd83938b29` | 2022-09-28 | `pipen_args.py` | 🐛 Fix wrong configs for single-proc pipeline | `tests/property/test_plugin_properties.py::test_single_proc_option_defaults_from_proc` |
| `251b1a98318b06650af4bf3f41eaa27349ec12c8` | 2022-03-31 | `pipen_args.py` | Fix `--workdir` not working | `tests/property/test_plugin_properties.py::test_cli_workdir_and_outdir_are_honored` |
| `f4e36f1038bafe5551249b71c48364b18a873ed9` | 2021-11-15 | `pipen_args.py` | 🩹 Fix output not hidden when `args_hide` is True | `tests/property/test_parser_properties.py::test_hidden_proc_output_omitted_from_normal_help` |
| `cdaa86f87424e3ec29cf6f21b5e6f054b888a5cf` | 2021-11-11 | `pipen_args.py` | 🩹 Fix only showing first line of multline descriptions | `tests/property/test_parser_properties.py::test_multiline_proc_description_in_help` |
| `aa9ba692b68d261371db5a658c41269268947204` | 2021-10-04 | `pipen_args.py` | 🐛 0.0.4: Fix when pipen.desc is `None` | `tests/property/test_plugin_properties.py::test_pipeline_desc_none_renders_help` |
| `91f17cee1f86c58239372f5fcbfd15df058a764f` | 2021-09-17 | `pipen_args.py` | 🩹 Add an example for hiding arguments from help page; and fix Args.__init__() called twice for instances. | `tests/property/test_parser_properties.py::test_parser_singleton_initializes_once` |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- `dump_args` emits invalid TOML for JSON arguments containing mappings inside lists

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_dump_properties.py::test_out_override_roundtrip_and_parser_defaults` | `69a937975eef962f4cc155fd9ac547771d765457` | failed (assertion) at pre-fix | E   ImportError: cannot import name 'replace_output_value' from 'pipen_args.utils' (/home/pwwang/github/.opt-run/property/prefix/pipen-args-69a937975e/pipen_arg |
| `tests/property/test_dump_properties.py::test_dump_args_writes_to_cloud_like_path_creating_parents` | `0ce68634066a22ee2f9328ef4d3d6c625556446b` | failed (assertion) at pre-fix | 1 failed in 2.87s |
| `tests/property/test_dump_properties.py::test_dump_envs_json_merges_to_envs_depth` | `dc85e625d5594cf87f9bbfc55f686bf88a637037` | failed (assertion) at pre-fix | 1 failed in 3.07s |
| `tests/property/test_dump_properties.py::test_dump_preserves_values_help_and_table_order` | `b57b20162b5484fe13770ff02594a21dc5d40076` | failed (assertion) at pre-fix | E   ModuleNotFoundError: No module named 'pipen_args.utils' |
| `tests/property/test_parser_properties.py::test_pre_parse_nested_arguments` | `7e5d4226d41a752adde75cc548104f26b7f051fc` | failed (assertion) at pre-fix | E       value=0,  # or any other generated value |
| `tests/property/test_parser_properties.py::test_help_percent_sign_in_declared_output` | `0b2b6bee291d9df0c8ba111528824f2d2dd67285` | failed (assertion) at pre-fix | 1 failed in 0.84s |
| `tests/property/test_parser_properties.py::test_parser_help_flags_all_aliases` | `ca548e6d9a439eff452a00298492518d9448628c` | failed (assertion) at pre-fix | E     Extra items in the left set: |
| `tests/property/test_parser_properties.py::test_choices_are_typed_consistently` | `65f7ba4a6eeefe03dc01eec3d96c0b1a27eb0f68` | errored at pre-fix | E   ModuleNotFoundError: No module named 'slugify' |
| `tests/property/test_parser_properties.py::test_proc_arg_defaults_isolated_between_procs` | `1f6cd7d80dc7d9918875d34332a39d5c385ca191` | failed (assertion) at pre-fix | E       forks_a=1,  # or any other generated value |
| `tests/property/test_parser_properties.py::test_parser_singleton_initializes_once` | `bf141a4f348c23c3fc12f177bc3323563fea1bbf` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pyparam' |
| `tests/property/test_parser_properties.py::test_flatten_proc_args_auto_resolution` | `07610b4bd374f766d7de1e715ff4637ef5afd3c4` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pardoc' |
| `tests/property/test_parser_properties.py::test_multiline_proc_description_in_help` | `56af5e71f105b68399ab3de2adb0026e4c0510f7` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pardoc' |
| `tests/property/test_parser_properties.py::test_hidden_proc_output_omitted_from_normal_help` | `2609eae2a2afd8053783f211f6152b9430e6d8d5` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pardoc' |
| `tests/property/test_plugin_properties.py::test_plugin_config_options_preserved_on_init` | `a1781e9eb12f5e8f61ea7d4eccbec94380a05345` | failed (assertion) at pre-fix | E   KeyError: 'kept' |
| `tests/property/test_plugin_properties.py::test_profile_selection_loads_config` | `f643ae1576150de7067da99ccd44158e8217655b` | failed (assertion) at pre-fix | 1 failed in 0.39s |
| `tests/property/test_plugin_properties.py::test_args_plugin_priority_is_negative` | `817235045776275e0f12409f5d1a5ce8e7216334` | failed (assertion) at pre-fix | assert isinstance(ArgsPlugin.priority, int) |
| `tests/property/test_plugin_properties.py::test_proc_defaults_survive_absent_cli_options` | `328ba8dcda0c8e067534ebe559e240eabf6d79e1` | failed (assertion) at pre-fix | E       cache=True,  # or any other generated value |
| `tests/property/test_plugin_properties.py::test_no_false_dir_warnings_with_preset_dirs` | `404fcd595a69fd15664a0031d5236488159e4b4a` | failed (assertion) at pre-fix | E       [red](!)[/red] Pipeline `... |
| `tests/property/test_plugin_properties.py::test_higher_priority_dirs_win_with_deferred_warnings` | `fec6947857c50f406142de8d9c775223ab370f96` | failed (assertion) at pre-fix | E    +  and   PosixPath('/tmp/pytest-of-pwwang/pytest-387/test_higher_priority_dirs_win_0/out_hi') = resolve() |
| `tests/property/test_plugin_properties.py::test_cli_workdir_and_outdir_are_honored` | `d29ccdaf7ac6f0beac5c315a34590c2053c98d6a` | failed (assertion) at pre-fix | E   Failing test case: check( |
| `tests/property/test_plugin_properties.py::test_name_change_infers_outdir_and_workdir` | `91f7360a894cb955780819f4cea62aa2d34f3a52` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pardoc' |
| `tests/property/test_plugin_properties.py::test_single_proc_option_defaults_from_proc` | `c4ddef149b126afd95d1eca61b7341d2211e93f0` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pardoc' |
| `tests/property/test_plugin_properties.py::test_pipeline_desc_none_renders_help` | `1ed9742dbcd77a8b56079e94a8081b4b5a2cedd5` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pyparam' |
| `tests/property/test_plugin_properties.py::test_proc_scheduler_passed_to_process` | `321246453e4befacdcab4c8eff5fd7c6cbea0ce9` | failed (assertion) at pre-fix | 1 failed in 2.10s |
| `tests/property/test_procgroup_properties.py::test_procgroup_opts_precedence` | `667e7dbaea9a32b7cdb84d8f93150eb6f5a62768` | errored at pre-fix | E   ModuleNotFoundError: No module named 'pipen_args.plugin' |
| `tests/property/test_procgroup_properties.py::test_procgroup_handles_absent_parsed_namespace` | `7dc16bbbce26b49c721ca65010e2852f581e33e9` | failed (assertion) at pre-fix | assert pg.opts.x == 1 |
| `tests/property/test_procgroup_properties.py::test_procgroup_runtime_procs_loaded` | `9dc75331f1a497b026f5b3bc70c528e42e604b48` | errored at pre-fix | E   ModuleNotFoundError: No module named 'slugify' |
| `tests/property/test_procgroup_properties.py::test_procgroup_loads_as_pipeline` | `8e3e4242ed248613744279616b652d5427870aa0` | PASSED at pre-fix (not demonstrated) | passed at the parent of ca7d2850 in 4 attempts: load_in_proc() does not reproduce the @pipen- load-only CLI path this fix changed (the procgroup still builds an |

Summary: 28 mapped tests; PASSED: 1, errored: 10, failed (assertion): 17.
