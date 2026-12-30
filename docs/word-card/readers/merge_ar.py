import json,os
S='/tmp/claude-0/s/179854040096/scratchpad/'; O=S+'other/out/aristotle/'
rd=lambda f:[l.rstrip('\n').split('\t') for l in open(O+f) if l.strip()] if os.path.exists(O+f) else []
a=json.load(open(S+'all.json')); o=json.load(open(S+'order.json'))
for f in ('new-names-1.txt','hidden-defs.txt','fixes.txt'): a.update(rd(f))
o.update(json.load(open(O+'order-fixes.json'))); o.update(rd('hidden-order.txt'))
json.dump(a,open(S+'all.json','w'),ensure_ascii=False); json.dump(o,open(S+'order.json','w'),ensure_ascii=False)
