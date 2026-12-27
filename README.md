# RowLens

[**Explore the interactive sample report**](https://ayzonsmoke.github.io/RowLens/)

[![Order changes in the RowLens sample comparison](docs/social.jpg)](https://ayzonsmoke.github.io/RowLens/)

**Find what changed between two CSV exports, even when rows and columns move.**

Compare yesterday's orders with today's, check inventory after a migration, or review
a price list before publishing. RowLens matches records by ID and shows old and new
values side by side. It runs locally with Python 3.10+ and the standard library.

## Try it in a minute

From the project directory, run

```sh
python3 rowlens.py examples/before.csv examples/after.csv -k order_id --html report.html
```

```text
2 changed · 1 added · 1 removed · 1 unchanged
```

Open `report.html` in a browser. Select **changed** and search for **1002**.

| Record | Field | Before | After |
| --- | --- | --- | --- |
| 1002 | status | Pending | Paid |
| 1002 | total | 89.00 | 79.00 |

Use a fresh output path for each run. RowLens refuses to overwrite existing files.
The standalone report contains keys and changed data, including all values for
added and removed rows. Treat it as sensitive if your inputs are sensitive.

## Use your own files

Pick a column that uniquely identifies a record across both files. Repeat
`-k` when two or more columns together identify a record.

```sh
python3 rowlens.py old.csv new.csv -k warehouse -k sku --delimiter ';' --json
```

For a CI job that should fail when a reference dataset changes, run

```sh
python3 rowlens.py reference.csv actual.csv -k id --check
```

| Exit code | Meaning |
| --- | --- |
| 0 | Success, including differences unless you passed `--check` |
| 1 | Differences found with `--check` |
| 2 | Invalid arguments, input or output error |

## Comparison rules

- Use UTF-8 CSV with a header. An initial BOM is fine. Both files need the same named columns.
- Blank lines are skipped. Blank or duplicate headers, missing or repeated keys, and rows with the wrong number of fields produce errors.
- Values are exact strings. Leading zeros, spaces, case and decimal formatting matter. Changing a key produces a removal and an addition.
- JSON includes a summary and a list of changes sorted by key. Missing values use `null`, empty cells use `""`. Unchanged fields are omitted.
- Both datasets and the result must fit in memory. Large HTML reports can slow down browsers.

## Development

Run `python3 -m unittest -v`. Include a small synthetic CSV example with bug reports.
See the [roadmap](ROADMAP.md) for upcoming work.

Run `python3 build_sample.py` to regenerate the GitHub Pages sample from the example CSV files.
