"""Gather what the outside reviewer of the commentary plan needs, in one folder outside the repository.

    python3 docs/commentary-plan-review/packet.py OUT [git ref for the site's code, default origin/main]

The owner's name and local paths are taken out. The run stops if any of them is left, or if a file is missing.
"""
import os, re, subprocess, sys
out = sys.argv[1]; ref = sys.argv[2] if len(sys.argv) > 2 else 'origin/main'
root = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
assert not os.path.abspath(out).startswith(root + os.sep), 'write the packet outside the repository'
CODE = '''pipeline/aristotle_pipeline/commentary.py pipeline/aristotle_pipeline/stage7_emit.py
scripts/build-public.mjs scripts/deploy-gh-pages.mjs scripts/deploy-cloudflare.mjs scripts/check-links.mjs
app/src/pages/[work]/book/[n].astro app/src/pages/[work]/index.astro app/src/components/ReaderShell.astro app/src/components/Landing.astro
app/astro.config.mjs app/package.json package.json shared/lib/data.ts shared/lib/reader-fonts.ts'''.split()
M = 'docs/mockups/2026-11-30-commentary-compare/'
here = lambda p: open(os.path.join(root, p), encoding='utf-8').read()
main = lambda p: subprocess.check_output(['git', '-C', root, 'show', f'{ref}:{p}'], text=True)
def clean(s):
    s = re.sub(r"\bJohn(?: Boyer)?(’s|'s)?(?![\w-])", lambda m: 'the owner' + ("'s" if m[1] else ''), s)
    s = re.sub(r'(?i)johnhboyer(?:-sys)?|johnboyer', 'owner', s)
    s = re.sub(r'https://claude\.ai/\S+', '(private page)', s)
    return re.sub(r'(?:~|/Users/\w+)/(?:[\w.-]+/)*[\w.-]*', '(local path)', s)
def part(s, a, z):
    i = s.index(a); return s[i:s.index(z, i + len(a))]
h = here('HANDOFF-COMMENTARY.md')
F = {'BRIEF.md': here('docs/commentary-plan-review/BRIEF.md'), 'plan.md': here('docs/commentary-build-plan.md'),
     'rulings.md': part(h, '**Ruled**', '**Open**') + part(h, '## Rulings on D. Do not reopen', '## What was done'),
     'decisions.md': here('docs/commentary-layer-decisions.md'),
     'mockup/D.html': here(M + 'r11/D/index.html'), 'mockup/commentary-2-16.js': here(M + 'data/commentary-2-16.js')}
F.update({'code/' + p: main(p) for p in CODE})
bad = []
for p, s in F.items():
    s = clean(s); assert len(s) > 100, f'{p} is empty'
    if p.startswith('code/'): s = '\n'.join(f'{i}\t{l}' for i, l in enumerate(s.split('\n'), 1))
    bad += [f'{p}: {m[0]}' for m in re.finditer(r'(?i)\bjohn\b|boyer|@gmail|/users/|claude\.ai/', s)]
    f = os.path.join(out, p); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(s)
assert not bad, bad[:10]
print(len(F), 'files,', sum(os.path.getsize(os.path.join(out, p)) for p in F) // 1024, 'KB; code from', subprocess.check_output(['git', '-C', root, 'rev-parse', '--short', ref], text=True).strip())
