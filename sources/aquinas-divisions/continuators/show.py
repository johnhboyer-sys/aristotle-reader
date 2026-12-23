"""python3 -I show.py <outline.json> [--broad] : the outline as an indented list, to read by eye."""
import json
import sys

out = json.load(open(sys.argv[1], encoding='utf-8'))
depth = {}
for n in out:
    depth[n['id']] = d = depth.get(n['parent'], -1) + 1
    if '--broad' in sys.argv and not n['broad']:
        continue
    print('  ' * d + ('· ' if n.get('arg') else '') + n['en'], f"[{n['first']} {n.get('from') or ''}]", '?' if n.get('unsure') else '')
