# The two desktop texts: Peters, and Peters beside Ross (both out of copyright), Ethics VI.1-7, each Greek word with its key.
import re
S='/tmp/claude-0/s/179854040096/scratchpad/'
keys=re.findall(r'class="tok"[^>]*data-k="([^"]*)">([^<]*)',open(S+'proto/text.html').read())
for n in ('both','compare'):
    h=re.sub(r'<!--.*?-->','',open(S+f'capd/{n}.html').read(),flags=re.S)
    cut=[m.start() for m in re.finditer(r'<div class="segment',h)]; h=h[:cut[7]].rstrip()+'</div>'
    it=iter(keys); bad=0
    def f(m):
        global bad
        k,t=next(it,('','')); bad+=t!=m[2]; return f'{m[1]} data-k="{k}">{m[2]}'
    h=re.sub(r'(<span class="tok"[^>]*)>([^<]*)',f,h); print(n,len(h),'left',len(list(it)),'bad',bad); assert 'stwald' not in h
    h=re.sub(r' id="[^"]*"',lambda m:m[0] if n=='both' or m[0].startswith(' id="L') else '',h)
    open(S+f'desk/{n}.html','w').write(h)
