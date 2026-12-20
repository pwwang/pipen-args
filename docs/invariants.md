# Implicit invariants — `pipen-args`

Scope: `pipen-args` argument parser generation for pipelines/processes. It consumes `update_dict` and module-global default tables; both are flagged for the optimization task.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `hyphenate_arg('--foo_bar')` returns `['--foo_bar', '--foo-bar']`; arguments without underscores are returned unchanged as a single-element list | `pipen_args/utils.py:252-266` | proven | No | Argument: strips leading `-`, remembers them (261-262), returns both spellings only when `'_' in no_hyphen` (263-265), else `[arg]` (266). Passing hypothesis test `test_hyphenate_arg`. |
| INV-2 | `replace_output_value` replaces only the value part of the matching output declaration, keeps its type and all other items, and raises `ValueError` if the key is absent | `pipen_args/utils.py:269-345` | proven | No | Argument: `_replace_output_item` splits on ':' and keeps `parts[1]` as type when len>=3 (281-289); `replace_output_value` maps over items, raises when all are None, otherwise keeps other items unchanged (321-339); non-string/list raises (341-345). Passing test `test_replace_output_value`. |
| INV-3 | Dotted CLI arguments such as `--arg.b[0].x 1` become nested defaults merged into the action default | `pipen_args/parser_.py:29-117` | argued-only | YES — merge at 113-117 calls `pipen.utils.update_dict(..., try_list=True)`, whose parent-mutation counterexample (pipen INV-1) applies here | Argument: parsing builds nested dicts for dotted parts and list indices (92-108), then sets or merges `action.default` (110-117). Because `update_dict` mutates the existing list elements of its `parent` argument, repeated/pre-seeded defaults can be modified in place; flagged for cross-check with the optimization task. Argued-only here (parser construction requires a full pipeline). |
| INV-4 | A pipeline argument parser parses its main arguments exactly once; `parse_args` is not generally re-entrant | `pipen_args/parser_.py:232-264, 266-300` | proven | YES — `self._parsed` caches the Namespace and `parse_extra_args` overwrites `self._cli_args` | Argument: `parse_args` returns `self._parsed` if set (256-264); `parse_extra_args` assigns remaining args back into `self._cli_args` (299). Any memoization of parser results must key on the parser instance and CLI args, and reuse of one parser for two pipelines is unsupported by this code. |
| INV-5 | `Parser.init` does not mutate the module-global `PIPEN_ARGS` default table across different pipelines | `pipen_args/parser_.py:327-347; pipen_args/defaults.py` | argued-only | YES — global defaults table is mutated (`argopt['default'] = ...`) during init; a later parser for another pipeline can inherit or overwrite entries | Argument: `for arg, argopt in PIPEN_ARGS.items()` binds the stored dict, then lines 332, 334, 338, 342 assign `argopt['default']` in place; `PIPEN_ARGS` is a module-level dict (defaults.py). Values are reassigned per init for outdir/name/scheduler_opts/plugin_opts only under the branches shown; other keys keep their previous mutation. Flagged argued-only (requires constructing two pipelines). |
| INV-6 | Extra arguments added via `add_extra_argument` cannot be `required=True` | `pipen_args/parser_.py:192-222` | proven | No | Argument: explicit `if kwargs.get('required', False) is True: raise ValueError(...)` (211-212); otherwise the argument is added to an extra-argument group (214-222). Deterministic test `test_extra_argument_cannot_be_required`. |

## Details
### INV-1
- Invariant: `hyphenate_arg('--foo_bar')` returns `['--foo_bar', '--foo-bar']`; arguments without underscores are returned unchanged as a single-element list
- Location: `pipen_args/utils.py:252-266`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: strips leading `-`, remembers them (261-262), returns both spellings only when `'_' in no_hyphen` (263-265), else `[arg]` (266). Passing hypothesis test `test_hyphenate_arg`.

### INV-2
- Invariant: `replace_output_value` replaces only the value part of the matching output declaration, keeps its type and all other items, and raises `ValueError` if the key is absent
- Location: `pipen_args/utils.py:269-345`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `_replace_output_item` splits on ':' and keeps `parts[1]` as type when len>=3 (281-289); `replace_output_value` maps over items, raises when all are None, otherwise keeps other items unchanged (321-339); non-string/list raises (341-345). Passing test `test_replace_output_value`.

### INV-3
- Invariant: Dotted CLI arguments such as `--arg.b[0].x 1` become nested defaults merged into the action default
- Location: `pipen_args/parser_.py:29-117`
- Status: **argued-only**
- Optimization relevance: YES — merge at 113-117 calls `pipen.utils.update_dict(..., try_list=True)`, whose parent-mutation counterexample (pipen INV-1) applies here
- Evidence: Argument: parsing builds nested dicts for dotted parts and list indices (92-108), then sets or merges `action.default` (110-117). Because `update_dict` mutates the existing list elements of its `parent` argument, repeated/pre-seeded defaults can be modified in place; flagged for cross-check with the optimization task. Argued-only here (parser construction requires a full pipeline).

### INV-4
- Invariant: A pipeline argument parser parses its main arguments exactly once; `parse_args` is not generally re-entrant
- Location: `pipen_args/parser_.py:232-264, 266-300`
- Status: **proven**
- Optimization relevance: YES — `self._parsed` caches the Namespace and `parse_extra_args` overwrites `self._cli_args`
- Evidence: Argument: `parse_args` returns `self._parsed` if set (256-264); `parse_extra_args` assigns remaining args back into `self._cli_args` (299). Any memoization of parser results must key on the parser instance and CLI args, and reuse of one parser for two pipelines is unsupported by this code.

### INV-5
- Invariant: `Parser.init` does not mutate the module-global `PIPEN_ARGS` default table across different pipelines
- Location: `pipen_args/parser_.py:327-347; pipen_args/defaults.py`
- Status: **argued-only**
- Optimization relevance: YES — global defaults table is mutated (`argopt['default'] = ...`) during init; a later parser for another pipeline can inherit or overwrite entries
- Evidence: Argument: `for arg, argopt in PIPEN_ARGS.items()` binds the stored dict, then lines 332, 334, 338, 342 assign `argopt['default']` in place; `PIPEN_ARGS` is a module-level dict (defaults.py). Values are reassigned per init for outdir/name/scheduler_opts/plugin_opts only under the branches shown; other keys keep their previous mutation. Flagged argued-only (requires constructing two pipelines).

### INV-6
- Invariant: Extra arguments added via `add_extra_argument` cannot be `required=True`
- Location: `pipen_args/parser_.py:192-222`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: explicit `if kwargs.get('required', False) is True: raise ValueError(...)` (211-212); otherwise the argument is added to an extra-argument group (214-222). Deterministic test `test_extra_argument_cannot_be_required`.
