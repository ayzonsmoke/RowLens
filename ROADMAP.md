# RowLens roadmap

The first users are people who review recurring exports and developers checking data migrations.
The main measure of success is whether they can find and explain a changed record in under a minute.

## v0.1 · Working locally

- Compare by single or composite key and reject ambiguous input.
- Produce a searchable offline report, JSON output and a CI exit code.
- Include sample orders, regression tests and a GitHub Actions workflow.

## v0.2 · Reduce noise

1. Add repeatable `--ignore COLUMN` for timestamps. Reject unknown columns and attempts to ignore a key. List exclusions in every report.
2. Add optional decimal tolerance per column. Test boundary values and flag nonnumeric input. Preserve exact comparison by default.
3. Try the sample with five people who regularly compare exports. Record time to locate order 1002 and any confusing steps.

## v0.3 · Handle larger exports

1. Benchmark 10k, 100k and 1M synthetic rows with 1% changes. Record runtime and peak memory on a documented machine.
2. Add a disk-backed comparison mode using SQLite. Require identical JSON results on the regression fixtures and clean up temporary data after failures.
3. Paginate large reports and test search across pages.

## Before a public launch

Choose a license and repository owner, verify CI on all supported Python versions,
and review examples for private data. Publish a tagged release with a sample report.
