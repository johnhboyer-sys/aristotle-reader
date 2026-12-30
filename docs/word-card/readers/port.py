import re,sys,json,os
S='/tmp/claude-0/s/179854040096/scratchpad/'; AR='/home/user/aristotle-reader/pipeline/'
src=open(AR+'aristotle_pipeline/word_card.py').read(); tst=open(AR+'tests/test_word_card.py').read()
DOC={'plato':('plato-reader','plato_pipeline','Plato'),'homer':('homer-reader','homer_pipeline','Homer'),'plays':('greek-plays','drama_pipeline','the plays')}
for r,(repo,pkg,who) in DOC.items():
    b=f'/home/user/{repo}/pipeline/{pkg}/'
    i=src.index('Two reviewed tables'); j=src.index('Neither changes')
    doc=f'''Two reviewed tables, applied last in stage 7, after every other step:

  word_definitions.json  {{lemma: definition}}. Morpheus's glosses keep the first
      italic run of the LSJ entry, so some arrive cut short ("of"), blank or with
      Greek in them, and many give LSJ's oldest sense where {who} has another.
      John, 30 Dec 2026: "a summary def like this as "of" is unacceptable."
  reading_order.json     {{form: lemma to put first}}. Diogenes stores a form's
      readings in alphabetical order, so a rare word can stand before the common
      one. Begun by a rule from {who}'s own word counts, then read through in
      context.{" Rankings in parse_filter.py and forms that" if r!="plays" else ""}{chr(10)+"      morphology_overrides.json decides are not in it." if r!="plays" else ""}

Ported from aristotle-reader (docs/word-card there); the tables are this
reader's own.

'''
    t=src[:i]+doc+src[j:]; t=t.replace('aristotle_pipeline',pkg)
    if r=='plays':
        t=t.replace('from .parse_filter import MORPHOLOGY_OVERRIDES\n','from .config import REPO_ROOT\n')
        i=t.index('def of_this_form'); k=t.index('def dress')
        t=t[:i]+'''def _hand_written() -> dict[str, set[str]]:
    own: dict[str, set[str]] = {}
    for path in sorted((REPO_ROOT / "manifests").glob("*-analyses-patch.json")):
        for form, parses in json.loads(path.read_text(encoding="utf-8")).items():
            own.setdefault(form, set()).update(p["gloss"] for p in parses if p.get("gloss"))
    return own


HAND_WRITTEN = _hand_written()


def of_this_form(form: str, gloss: str) -> bool:
    """Whether a gloss speaks of the form and not of the word."""
    return bool(FORM_NOTE.search(gloss)) or gloss in HAND_WRITTEN.get(form, ())


READING_ORDER = load_table("reading_order.json")


'''+t[k:]
        t=t.replace('''A definition that belongs to one form and not to the word stays: a gloss the
override table gives that form (ὥς "so, thus"), or one that carries a note on''','''A definition that belongs to one form and not to the word stays: a gloss
written by hand for it (manifests/*-analyses-patch.json), or one that carries a note on''')
    open(b+'word_card.py','w').write(t)
    p=b+'stage7_emit.py'; e=open(p).read()
    if 'word_card' not in e:
        if r=='plato': a='        kept = resolve_parses(parses, short_defs, stored_key)\n'; n='        kept = dress(token_key, resolve_parses(parses, short_defs, stored_key))\n'
        elif r=='homer': a='        kept = resolve_parses(parses, short_defs, token_key)\n'; n='        kept = dress(token_key, resolve_parses(parses, short_defs, token_key))\n'
        else: a='        kept = resolve_parses(parses, short_defs)\n'; n='        kept = dress(token_key, resolve_parses(parses, short_defs))\n'
        assert e.count(a)==1,r; e=e.replace(a,n)
        m=list(re.finditer(r'^from \.(\w+) import (\([^)]*\)|[^\n]*)\n',e,re.M)); k=max(x.end() for x in m); e=e[:k]+'from .word_card import dress\n'+e[k:]; open(p,'w').write(e)
    print(r,'ok')
