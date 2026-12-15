"""For every manifest translation slot: id, model, anchors path, anchors entry count,
column-tier (line-1) entries, first/last commit touching the anchors file.
Reads the manifests of the repo cwd; run from the level-space worktree.  stdlib + PyYAML (installed)."""
import yaml, glob, subprocess, json, os
def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True).stdout.strip()
rows = []
for f in sorted(glob.glob('manifests/*.yaml')):
    m = yaml.safe_load(open(f)); e = m.get('english', {}) or {}
    slots = [(s, e[s]) for s in ('primary', 'secondary', 'third') if s in e] + \
            [('overlay', x) for x in e.get('overlays', []) or []]
    for slot, x in slots:
        a = x.get('anchors'); n = l1 = 0; first = last = ''
        if a:
            p = os.path.join('sources', a)
            if os.path.exists(p):
                ent = yaml.safe_load(open(p)) or []
                n = len(ent)
                import re
                l1 = sum(1 for z in ent if re.match(r'^\d+[ab]1$', str(z.get('bekker', ''))))
                lg = git('log', '--format=%h %ad %s', '--date=short', '--', p).splitlines()
                if lg: first, last = lg[-1], lg[0]
        rows.append(dict(manifest=os.path.basename(f), work=m['work']['id'], slot=slot, id=x.get('id'),
                         name=x.get('name'), model=x.get('model'), dir=x.get('dir'), anchors=a,
                         n_anchors=n, col1_entries=l1, anchor_cuts=bool(x.get('anchor_cuts')),
                         first_commit=first, last_commit=last))
json.dump(rows, open('docs/level-columns/audit/anchors_inventory.json', 'w'), indent=1, ensure_ascii=False)
for r in rows: print(r['manifest'][:-5], r['slot'], r['id'], r['anchors'] or '-', r['n_anchors'], r['col1_entries'], '|', r['first_commit'][:60], '|', r['last_commit'][:60])
