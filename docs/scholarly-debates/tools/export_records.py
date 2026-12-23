#!/usr/bin/env python3
"""Gather the readers' work records into data/works.json and data/links.csv, WITHOUT quotations.

usage: export_records.py REC_ROOT OUT_DIR      (REC_ROOT holds one folder per reader, each with works/*.json)
Two readers may have recorded one work: both records are kept, under "readings".
"""
import csv, json, pathlib, sys
rec, out = map(pathlib.Path, sys.argv[1:3]); out.mkdir(parents=True, exist_ok=True)
works, links = {}, []
for f in sorted(rec.glob('*/works/*.json')):
    r, w = f.parts[-3], json.loads(f.read_text())
    e = works.setdefault(w['id'], {k: w.get(k) for k in ('id', 'author', 'title', 'year', 'container', 'volume', 'pages', 'doi', 'catalogue')} | {'readings': []})
    e['readings'].append({'reader': r, **{k: w.get(k) for k in ('access', 'read_extent', 'reported_by', 'opened_url', 'why_open', 'thesis', 'sense_of_analogy', 'turns_on', 'changed_position', 'remarks')},
        'positions': [{k: p.get(k) for k in ('question', 'claim', 'page')} for p in w.get('positions', [])]})
    links += [[r, w['id'], l.get('cited_id'), l.get('cites'), l.get('stance'), l.get('claim'), l.get('page')] for l in w.get('links', [])]
(out/'works.json').write_text(json.dumps(sorted(works.values(), key=lambda w: w['id']), ensure_ascii=False, indent=1)+'\n')
with open(out/'links.csv', 'w', newline='') as h: csv.writer(h).writerows([['reader', 'work', 'cited_id', 'cited', 'stance', 'claim', 'page'], *links])
print(len(works), 'works,', len(links), 'links')
