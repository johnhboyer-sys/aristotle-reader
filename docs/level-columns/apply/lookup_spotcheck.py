"""Run rules-pilot/lookup.py on spotcheck/index.html: embeds `const LX` (tap-to-define data) for every Greek word on
the cards. Card ids start with the label's work ("NE" for the Ethics, which the dist calls EN)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
src = open(HERE + "../rules-pilot/lookup.py", encoding="utf-8").read()
src = src.replace('HERE=os.path.dirname(os.path.abspath(__file__))+"/"', f'HERE={HERE + "spotcheck/"!r}', 1)
src = src.replace('WORK={"ENross":"EN","ENostwald":"EN"}', 'WORK={"ENross":"EN","ENostwald":"EN","NE":"EN"}', 1)
assert "spotcheck/" in src and '"NE":"EN"' in src
exec(compile(src, "lookup.py", "exec"), {"__name__": "__main__", "__file__": HERE + "../rules-pilot/lookup.py"})
