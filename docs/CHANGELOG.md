
# CHANGELOG

## 1.3.4

- test: add property tests for historical bug fixes
- fix: set asyncio_default_fixture_loop_scope so pytest-asyncio 1.5 does not abort the run
- test: property tests for historical bug fixes
- test: implicit invariants audit: proofs, argued-only invariants and minimized counterexamples (#1)
- perf: defer pipen/simpleconf imports in pipen-args (import ~2.2x faster) (#2)

## 1.3.2

- fix: escape percent signs in help text to prevent rendering issues

## 1.3.1

- fix: honor --out.<key> arguments instead of silently ignoring them
- chore: bump up dependencies


## 1.2.1

- fix: improve handling of nested arguments in pre-parser

## 1.2.0

- feat: implement pre-parsing for nested arguments in parser and update tests
- chore: update xqute (2.0.7 -> 2.0.8)

## 1.1.3

- feat: add Makefile to manage versioning and changelog updates
- feat: add output_flatten option to PIPEN_ARGS and update parser and plugin to support it
- chore: bump pipen and pipen-verbose versions to 1.1.12 and 1.1.2 respectively
- chore: bump pipen to 1.1.11

