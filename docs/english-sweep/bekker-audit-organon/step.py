"""One step between readings: python3 step.py WORK STAGE [BOOK]     (run at the repository's root; scratch folders in $BEKKER_SCRATCH)
STAGE thirds BOOK: compare the two blind readings, make the deciding packets.  lone: settle, make the d packets.  second: settle, make the e packets.  against: settle, make the f packets.  sample, sample2: settle, draw two end checks.
The last line printed is JSON: {"packets": [...]}."""
import glob, json, os, re, subprocess, sys
K, G = sys.argv[1:3]; B = sys.argv[3] if len(sys.argv) > 3 else None; H = os.path.dirname(os.path.abspath(__file__)); S = os.environ.get('BEKKER_SCRATCH', '/tmp/claude-0/s/225111383926/scratchpad'); O, R = f'{S}/out-{K}', f'{S}/read/{K}'
def run(*a, ok=(0,)):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True); print(r.stdout[-6000:], r.stderr[-3000:]); assert r.returncode in ok, a; return r.stdout
def names(p): return sorted((os.path.basename(f)[:-3] for f in glob.glob(f'{R}/packets/{p}*.md')), key=lambda n: [int(x) for x in re.findall(r'\d+', n)])
if G == 'thirds': run(f'{H}/compare.py', O, R, B); run(f'{H}/third.py', O, R, B); P = [n for n in names(f't{B}x') if json.load(open(f'{R}/packets/{n}.json'))]
else:
    run(f'{H}/settle.py', K, O, R, ok=(0, 1))
    if G == 'lone': run(f'{H}/lone.py', K, O, R); P = names('d')
    if G == 'second':
        P = []
        if json.load(open(f'{R}/wait.json')): run(f'{H}/lone.py', K, O, R, '--second'); P = names('e')
    if G == 'against':
        P = []
        if json.load(open(f'{R}/against.json')): run(f'{H}/lone.py', K, O, R, '--against'); P = names('f')
    if G in ('sample', 'sample2'):
        a, b = ('s1', 's2') if G == 'sample' else ('s3', 's4'); run(f'{H}/sample.py', K, O, R, '--set', a); run(f'{H}/sample.py', K, O, R, '--set', b); P = [a, b]
print(json.dumps(dict(packets=P)))
