"""Words of Ross's Metaphysics. The text on the site writes many dashes as a hyphen ("fevers-this is a matter"), so the
cutter's word run joins the two words. Here a dash parts them, and a real compound ("sense-perception") stays one word."""
import re
RUN = re.compile(r"[A-Za-z’'-]+"); PIECE = re.compile(r"[A-Za-z’']*[A-Za-z][A-Za-z’']*")
WHOLE = set("""above-mentioned above-named animal-itself broad-breasted being-a-cloak biped-itself border-line cloven-footed cloven-footedness
co-operates comings-to-be concave-nose concavity-in-a-nose counter-earth cross-examine cubit-measure definition-mongers dog-days
easily-bounded equal-angled fat-removal fifty-five fine-grained first-named flute-player forms-of-a-genus forty-seven four-footed half-line
honey-water inter-contact kernel-less limiting-point long-aged lowest-situated magnitude-like many-footed man-in-himself
medical-science-itself much-bent not-a-man night-hidden old-fashioned one-eyed one-sided other-ideal-number pre-eminent pre-exist quarter-tone
quarter-tones race-name scandal-monger self-dependent self-evident self-existent self-moving self-subsistent self-sufficient self-sufficiency self-maintenance
sense-organ sense-perception simple-minded snub-nose so-called species-of-a-genus starting-point starting-points subject-matters
substance-as-defined this-ness to-morrow to-morrow's twenty-five two-footed unequal-all well-being being-itself being-individual change-producing hot-numbers three-shape
not-being not-good not-man not-odd not-one not-pale not-straight not-substance not-sweet not-white man-himself
a-itself b-itself bad-itself form-itself good-itself health-itself healthy-itself horse-itself line-itself one-itself plurality-itself point-itself
science-itself thing-itself unity-itself movement-itself genus-articulate""".split()) - {'being-individual', 'unequal-all', 'three-shape', 'genus-articulate', 'movement-itself'}
def whole(w): w = w.lower().replace('’', "'").strip("'"); return w in WHOLE or w.startswith('non-') and w.count('-') == 1
def split(text):
    """-> [(start, end, index of the cutter's word)], and the set of our words that a dash opens"""
    out, dash = [], set()
    for k, m in enumerate(RUN.finditer(text)):
        ps = [(m.start() + p.start(), m.start() + p.end()) for p in PIECE.finditer(m.group())]; i = 0
        while i < len(ps):
            j = i
            for z in range(len(ps) - 1, i, -1):
                if whole(text[ps[i][0]:ps[z][1]]): j = z; break
            if '-' in text[max(0, ps[i][0] - 1):ps[i][0]]: dash.add(len(out))
            out.append((ps[i][0], ps[j][1], k)); i = j + 1
    return out, dash
