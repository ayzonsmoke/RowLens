"""Build the public sample from the two synthetic CSV fixtures."""
import json
from pathlib import Path

from rowlens import compare, read_table


ROOT = Path(__file__).resolve().parent
PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RowLens · Sample order comparison</title>
<meta name="description" content="Find added, removed and changed orders in two CSV exports. Filter and search a real RowLens report.">
<meta property="og:type" content="website">
<meta property="og:title" content="RowLens · Compare CSV files by key">
<meta property="og:description" content="Search the differences between two order exports, field by field.">
<meta property="og:url" content="https://ayzonsmoke.github.io/RowLens/">
<meta property="og:image" content="https://ayzonsmoke.github.io/RowLens/social.jpg">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="RowLens showing changes between order exports">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="RowLens · Compare CSV files by key">
<meta name="twitter:description" content="Search the differences between two order exports, field by field.">
<meta name="twitter:image" content="https://ayzonsmoke.github.io/RowLens/social.jpg">
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f5fa;color:#192039;font:15px system-ui,sans-serif}
header{background:#171c38;color:white}nav,main{width:min(1100px,92%);margin:auto}
nav,section,.tools,.title{display:flex;align-items:center;gap:14px}nav{height:70px}
.logo{display:flex;gap:10px;align-items:center;font-size:24px;font-weight:720;letter-spacing:-1px;margin-right:auto}
a{color:inherit;font-weight:550;text-decoration:none;font-size:14px}a:hover{text-decoration:underline}
nav a{color:#dee0ff}nav a:last-child{padding:8px 13px;border:1px solid #525878;border-radius:8px}
main{padding:30px 0}h1{font-size:32px;letter-spacing:-1.3px;margin:0}
.sample{padding:5px 10px;border-radius:7px;font-weight:600;font-size:12px;color:#5342ba;background:#e5e1ff}
p{color:#596583;margin:8px 0 22px}code{font-size:14px;color:#394664}
button,input{font:inherit;background:white;border:1px solid #dce0ed;border-radius:11px;color:inherit}
button{cursor:pointer;text-align:left;flex:1;padding:15px 18px;display:flex;align-items:center;gap:12px;font-size:14px;font-weight:520}
button:hover{border-color:#938bf8}button[aria-pressed=true]{border-color:#6457df;box-shadow:0 0 0 1px #6457df;background:#f9f8ff}
button b{font-size:26px;letter-spacing:-1px;margin-left:auto}
i{font-style:normal;background:var(--bg);color:var(--ink);font-weight:650;padding:6px 10px;border-radius:8px}
.all{--ink:#394664;--bg:#e8edf7}.changed{--ink:#5b43c5;--bg:#eeeaff}.added{--ink:#097054;--bg:#dcf6ee}
.removed{--ink:#b52e4a;--bg:#ffe5e9}.unchanged{--ink:#49546a;--bg:#eef0f5}
.tools{margin:24px 0 13px}label{position:relative;flex:1;max-width:430px}
input{width:100%;padding:11px 12px 11px 40px;font-size:14px}label svg{position:absolute;left:13px;top:12px;color:#64718b}
output{margin-left:auto;color:#576381;font-size:14px}
article{overflow:auto;border:1px solid #dce0ed;border-radius:14px;background:white;box-shadow:0 6px 20px #20244e05}
table{width:100%;min-width:570px;border-collapse:collapse;text-align:left}
th,td{padding:14px 20px;border-bottom:1px solid #e9ecf4}
th{background:#eceff7;font-size:12px;color:#596380;text-transform:uppercase;letter-spacing:1px}
tr:first-child td:first-child{font-weight:600}td i{font-size:12px}td:nth-last-child(2){color:#606983}
.changed td:last-child,.added td:last-child{color:#087557;font-weight:600}
.changed td:nth-last-child(2),.removed td:nth-last-child(2){color:#aa304a}
tbody:last-child tr:last-child td{border:0}#empty{padding:28px;text-align:center;color:#52617e}
footer{margin:20px 0;color:#616b82;font-size:14px}footer a{color:#5440c7}
@media(max-width:850px){section{display:grid;grid-template-columns:1fr 1fr;gap:8px}button{padding:9px;font-size:13px;gap:7px}button b{font-size:19px}button:first-child{grid-column:1/-1}h1{font-size:24px}.title{flex-wrap:wrap;gap:8px}.tools{flex-wrap:wrap}output{font-size:12px}label{flex-basis:100%}nav a{font-size:12px}nav{gap:8px}.logo{font-size:19px}}
</style>
<header><nav><div class="logo"><svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke-width="4" stroke-linecap="round">
<path stroke="#a997ff" d="M3 6h23M3 15h10M3 24h6"/><circle cx="20" cy="19" r="6" stroke="#78efcc"/><path stroke="#78efcc" d="m25 24 5 5"/></svg>RowLens</div>
<a href="https://github.com/ayzonsmoke/RowLens#try-it-in-a-minute">Usage</a>
<a href="https://github.com/ayzonsmoke/RowLens">GitHub</a></nav></header>
<main><div class="title"><h1>Order comparison</h1><span class="sample">Sample report</span></div>
<p><code>before.csv</code> &nbsp;→&nbsp; <code>after.csv</code> &nbsp;·&nbsp; Matched by <code>order_id</code></p>
<section aria-label="Filter by change"></section>
<div class="tools"><label><svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2">
<circle cx="8" cy="8" r="6"/><path d="m13 13 6 6"/></svg>
<input type="search" aria-label="Search orders" placeholder="Search orders, fields or values…"></label><output></output></div>
<article><table><thead><tr><th>Order ID</th><th>Change</th><th>Field</th><th>Before</th><th>After</th></tr></thead></table>
<div id="empty" hidden>No matching orders. Try another search or filter.</div></article>
<footer>Sample data from the <a href="https://github.com/ayzonsmoke/RowLens/tree/main/examples">example CSV files</a>. Compare your own files locally with the <a href="https://github.com/ayzonsmoke/RowLens#try-it-in-a-minute">Python CLI</a></footer></main>
<script>
const data=__DATA__;
const table=document.querySelector('table'), search=document.querySelector('input');
let active='all';
const labels={all:'All orders',changed:'Changed',added:'Added',removed:'Removed',unchanged:'Unchanged'};
const symbols=['≡','~','＋','−','='];
Object.keys(labels).forEach((kind,index)=>{
  const button=document.createElement('button');
  button.className=kind;
  button.innerHTML='<i aria-hidden="true">'+symbols[index]+'</i>'+labels[kind]+'<b>'+
    (kind==='all'?data.length:data.filter(row=>row.kind===kind).length)+'</b>';
  button.onclick=()=>{active=kind; refresh()};
  document.querySelector('section').append(button);
});
function refresh(){
  document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.className===active)));
  table.querySelectorAll('tbody').forEach(el=>el.remove());
  const query=search.value.trim().toLowerCase();
  let count=0;
  for(const {id,kind,fields,values} of data){
    if(active!=='all' && active!==kind)continue;
    if(![id,kind,...values,...Object.keys(fields)].some(value=>value.toLowerCase().includes(query)))continue;
    count++;
    const group=table.createTBody();
    group.className=kind;
    const entries=Object.entries(fields);
    entries.forEach(([key,pair],n)=>{
      const tr=group.insertRow();
      if(!n){
        const cell=tr.insertCell();cell.rowSpan=entries.length;cell.textContent='#'+id;
        const badge=tr.insertCell();badge.rowSpan=entries.length;
        const tag=document.createElement('i');tag.textContent=labels[kind];badge.append(tag);
      }
      for(const value of [key,pair.before,pair.after])tr.insertCell().textContent=value??'—';
    });
  }
  document.querySelector('output').textContent=count+' of '+data.length+' orders';
  document.querySelector('#empty').hidden=count>0;
}
search.oninput=refresh;
refresh();
</script></html>
"""


def build():
    before, after = [ROOT / 'examples' / name for name in ('before.csv', 'after.csv')]
    result = compare(before, after, ['order_id'])
    old, new = [read_table(path, ['order_id'], ',')[1] for path in (before, after)]
    changes = {row['key']['order_id']: row for row in result['changes']}
    rows = []
    for key in sorted(old.keys() | new.keys()):
        order = key[0]
        change = changes.get(order)
        left, right = old.get(key, {}), new.get(key, {})
        fields = change['fields'] if change else {
            name: {'before': value, 'after': value}
            for name, value in left.items() if name != 'order_id'
        }
        rows.append(dict(id=order, kind=change['kind'] if change else 'unchanged',
                         fields=fields, values=list(left.values()) + list(right.values())))
    payload = json.dumps(rows).replace('<', r'\u003c')
    (ROOT / 'docs' / 'index.html').write_text(PAGE.replace('__DATA__', payload),
                                               encoding='utf-8', newline='')


if __name__ == '__main__':
    build()
