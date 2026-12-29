"""Compare two CSV snapshots by one or more key columns."""
import argparse
import csv
import json
import sys
from html import escape
from pathlib import Path


def read_table(path, keys, delimiter):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter=delimiter, strict=True)
        header = next(reader, [])
        if not header or any(not name.strip() for name in header):
            raise ValueError(f"{path}: missing or blank column name")
        if len(set(header)) != len(header):
            raise ValueError(f"{path}: duplicate column names")
        for name in keys:
            if name not in header:
                raise ValueError(f"{path}: missing key column {name!r}")
        for fields in reader:
            if not fields:
                continue
            location = f"{path}:{reader.line_num}"
            if len(fields) != len(header):
                raise ValueError(f"{location}: expected {len(header)} fields, got {len(fields)}")
            row = dict(zip(header, fields))
            identity = tuple(row[k] for k in keys)
            if any(not value.strip() for value in identity):
                raise ValueError(f"{location}: empty key")
            if identity in rows:
                raise ValueError(f"{location}: duplicate key {identity!r}")
            rows[identity] = row
    return header, rows


def compare(before, after, keys, delimiter=","):
    header, old = read_table(before, keys, delimiter)
    columns, new = read_table(after, keys, delimiter)
    if set(header) != set(columns):
        raise ValueError(f"columns differ: removed {sorted(set(header)-set(columns))}, "
                         f"added {sorted(set(columns)-set(header))}")
    counts = dict(changed=0, added=0, removed=0, unchanged=0)
    changes = []
    for identity in sorted(old.keys() | new.keys()):
        left, right = old.get(identity), new.get(identity)
        if left == right:
            counts["unchanged"] += 1
            continue
        kind = "added" if left is None else "removed" if right is None else "changed"
        counts[kind] += 1
        fields = {}
        for name in header:
            if name in keys:
                continue
            a, b = (left or {}).get(name), (right or {}).get(name)
            if a != b:
                fields[name] = {"before": a, "after": b}
        changes.append({"kind": kind, "key": dict(zip(keys, identity)), "fields": fields})
    return {"summary": counts, "changes": changes}


def describe(result):
    return " · ".join(f"{n} {kind}" for kind, n in result["summary"].items())


def cell(value):
    if value is None:
        return '<span class="muted">—</span>'
    if not value:
        return '<i class="muted">empty</i>'
    return f'<span>{escape(value)}</span>'


def report(result, before, after):
    rows = []
    for change in result["changes"]:
        kind = change["kind"]
        key = "<br>".join(f"<small>{escape(k)}</small> <span>{escape(v)}</span>"
                           for k, v in change["key"].items())
        fields = change["fields"]
        lines = [f'<tr><th>{escape(name)}</th><td>{cell(pair["before"])}</td>'
                 f'<td>{cell(pair["after"])}</td></tr>' for name, pair in fields.items()]
        if not lines:
            lines = ['<tr><td colspan="3">Key only</td></tr>']
        label = f'<td rowspan="{len(lines)}"><b class="{kind}">{kind}</b><div>{key}</div></td>'
        lines[0] = "<tr>" + label + lines[0][4:]
        rows.append(f'<tbody data-kind="{kind}">' + "".join(lines) + "</tbody>")
    return PAGE.replace("<!--content-->", (
        f'<p>{escape(before.name)} &nbsp; → &nbsp; {escape(after.name)}</p>'
        f'<h2>{describe(result)}</h2>'
        '<section><select aria-label="Filter changes"><option value="">All changes</option>'
        '<option>changed</option><option>added</option><option>removed</option></select>'
        '<input type="search" placeholder="Search keys, fields or values" aria-label="Search">'
        '<output></output></section><article><table><thead><tr><th>Record</th><th>Field</th>'
        '<th>Before</th><th>After</th></tr></thead>' + "".join(rows) + '</table></article>'
    ))


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>RowLens · CSV comparison</title>
<style>
*{box-sizing:border-box}body{margin:5vw auto;padding:0 5%;max-width:1200px;background:#f5f6fa;
color:#192644;font:16px/1.5 system-ui}h1{letter-spacing:-1px;margin:0}h1 span{color:#5748cb}
p,.muted,small,output{color:#596681}p{overflow-wrap:anywhere}h2{font-size:1.15rem}
section{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:24px 0 14px}
input,select,article{border:1px solid #dbe1ee;background:white;border-radius:10px}
input,select{font:inherit;padding:9px;color:inherit}input{flex:1;min-width:12em}
article{overflow:auto}table{width:100%;min-width:560px;text-align:left;border-collapse:collapse;
table-layout:fixed}td,th{padding:16px;vertical-align:top;overflow-wrap:anywhere;white-space:pre-wrap}
thead{background:#202c49;color:white}tbody{border-top:2px solid #e3e8f3}
tbody td:last-child{background:#f0fbf6}b{display:inline-block;font-size:12px;text-transform:uppercase;
padding:3px 8px;border-radius:6px;margin-bottom:6px}.changed{background:#edeaff;color:#4939bd}
.added{background:#daf7ea;color:#146644}.removed{background:#ffe7e4;color:#a53023}
</style><h1>Row<span>Lens</span></h1><!--content-->
<script>
const search=document.querySelector('input'), filter=document.querySelector('select');
function refresh(){
 const query=search.value.toLowerCase();
 let count=0;
 for(const row of document.querySelectorAll('tbody')){
   row.hidden=(filter.value && row.dataset.kind!==filter.value) ||
     !Array.from(row.querySelectorAll('small, th, span:not(.muted)'))
       .some(cell=>cell.textContent.toLowerCase().includes(query));
   if(!row.hidden) count++;
 }
 document.querySelector('output').textContent=count+' matching records';
}
search.oninput=filter.onchange=refresh;
refresh();
</script></html>"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("-k", "--key", action="append", required=True, help="repeat for composite keys")
    parser.add_argument("--delimiter", default=",")
    parser.add_argument("--html", type=Path, help="write a new standalone report")
    parser.add_argument("--json", action="store_true", help="print structured results")
    parser.add_argument("--check", action="store_true", help="exit 1 on differences")
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1 or args.delimiter in '\r\n"':
        parser.error("provide one delimiter character other than a quote or newline")
    try:
        result = compare(args.before, args.after, args.key, args.delimiter)
        if args.html:
            page = report(result, args.before, args.after)
            with args.html.open("x", encoding="utf-8") as stream:
                stream.write(page)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2) if args.json else describe(result))
    return int(args.check and bool(result["changes"]))


if __name__ == "__main__":
    sys.exit(main())
