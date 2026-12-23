"""The starred lines of a packet whose sentence count changed: python3 -I recount.py OLD.md NEW.md"""
import re, sys
g = lambda f: {m[1]: m[2] for m in re.finditer(r'^\* (\S+)  .*\[s (\d+/\d+)\]$', open(f).read(), re.M)}
o, n = g(sys.argv[1]), g(sys.argv[2]); print('; '.join(f'{k} [s {n[k]}]' for k in n if n[k] != o[k]))
