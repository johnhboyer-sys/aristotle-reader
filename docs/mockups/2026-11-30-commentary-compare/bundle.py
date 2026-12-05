# Copy a round's D and B pages into one folder for publishing as a single artifact:
#   index.html (D, the book view), compare.html (B), commentary.js (data).
# Also: carry the #by=...&note=... place across the two pages through sessionStorage, in case the host
# strips such hashes, and replace prompt() (ignored in the artifact sandbox) with text shown on the page.
import sys, os, re, shutil
here = os.path.dirname(os.path.abspath(__file__))
rnd = sys.argv[1] if len(sys.argv) > 1 else 'r5'
out = os.path.join(here, 'publish')
os.makedirs(out, exist_ok=True)
handoff = """<script>
(function(){try{var k='commentary-place';
if(!location.hash||location.hash.length<2){var h=sessionStorage.getItem(k);if(h&&h.charAt(0)==='#')history.replaceState(null,'',h);}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var href=a.getAttribute('href')||'';var i=href.indexOf('#');if(i>0&&/\\.html$/.test(href.slice(0,i)))sessionStorage.setItem(k,href.slice(i));},true);
}catch(e){}})();
</script>"""
def fix(src, me):
    s = open(os.path.join(here, rnd, src, 'index.html'), encoding='utf-8').read()
    s = s.replace('../../data/commentary.js', 'commentary.js').replace('../../data/lens.js', 'lens.js')
    s = s.replace('../../data/commentary-2-16.js', 'commentary-2-16.js').replace('../../data/lectures.js', 'lectures.js')
    s = s.replace('../B/index.html', 'compare.html').replace('../D/index.html', 'index.html')
    s = s.replace("prompt('Reference', ref)", "(el.textContent = ref, el.style.whiteSpace = 'normal')")
    # later rounds: show the reference on the focused button instead of prompt(), which the sandbox ignores
    s = re.sub(r"prompt\('Reference',\s*(\w+)\)", r"(function(){var b=document.activeElement;if(b&&b.tagName==='BUTTON'){b.textContent=\1;b.style.whiteSpace='normal';}})()", s)
    assert 'prompt(' not in s, 'prompt() left in ' + src
    assert '../' not in s, 'relative path left in ' + src
    s = re.sub(r'(<head[^>]*>)', r'\1\n' + handoff.replace('\\', '\\\\'), s, count=1)
    assert 'commentary-place' in s, 'no <head> in ' + src
    open(os.path.join(out, me), 'w', encoding='utf-8').write(s)
fix('D', 'index.html')
fix('B', 'compare.html')
shutil.copy(os.path.join(here, 'data', 'commentary.js'), os.path.join(out, 'commentary.js'))
shutil.copy(os.path.join(here, 'data', 'lens.js'), os.path.join(out, 'lens.js'))
# Book II, lect. 16 and the list of all the lectures (tools/lecture_2_16.py), read by D only
for f in ('commentary-2-16.js', 'lectures.js'): shutil.copy(os.path.join(here, 'data', f), os.path.join(out, f))
print('ok', sorted(os.listdir(out)))
