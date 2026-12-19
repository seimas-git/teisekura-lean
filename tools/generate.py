#!/usr/bin/env python3
"""Generate the Lean 4 formalisation of the laws on this repository's main branch.

Reads the Markdown files under konstitucija/, kodeksai/ and istatymai/ and
pakeitimai/<year>/ (the consolidated texts and the amendment records that are
on `main`) and writes:

  LtLaw/Index.lean             index of amendment records (year -> file stems)
  LtLaw/Gen/ShardNN.lean  one Lean value per instrument, with theorems that
                               state its exact reference-fault lists (proved by `decide`)
  LtLaw/Gen.lean          imports every shard
  results/counts.json     counts
  results/faults.md       human readable fault list
  results/duplicates.md   executable (non-Lean) check: repeated article numbers

Usage:  python3 tools/generate.py [PATH-TO-CHECKOUT] [--ref COMMIT-OR-BRANCH]

Source: https://github.com/seimas-git/teisekura.  With no path (and no $LT_LAWS) the repository is cloned
(shallow) into `.cache/teisekura` and updated on every run; `--ref` pins another commit.  A path or $LT_LAWS
uses an existing checkout instead (links in `results/` then point at the `main` branch, because the
commit of a local checkout is not necessarily one that exists upstream).

Only the standard library is used.  Generated files must not be edited by hand.
"""
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from urllib.parse import quote

LEAN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE_URL = "https://github.com/seimas-git/teisekura"


def _git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def resolve_source(argv):
    """-> (checkout directory, commit or None).  See the module docstring."""
    path = ref = None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("--ref", "--examples"):          # options taking a value (`--examples` belongs to audit.py)
            if a == "--ref" and i + 1 < len(argv):
                ref = argv[i + 1]
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            path = path or a
            i += 1
    path = path or os.environ.get("LT_LAWS")
    if path:
        return os.path.abspath(path), None
    cache = os.path.join(LEAN, ".cache", "teisekura")
    if not os.path.isdir(os.path.join(cache, ".git")):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        _git("clone", "--quiet", "--depth", "1", SOURCE_URL, cache)
    _git("fetch", "--quiet", "--depth", "1", "origin", ref or "HEAD", cwd=cache)
    _git("checkout", "--quiet", "--detach", "FETCH_HEAD", cwd=cache)
    return cache, _git("rev-parse", "HEAD", cwd=cache)


ROOT, SOURCE_COMMIT = resolve_source(sys.argv)
LINK_REF = SOURCE_COMMIT or "main"        # what links to laws in results/ point at


def law_url(path):
    """Link to a law file of the source repository (path relative to its root)."""
    return "%s/blob/%s/%s" % (SOURCE_URL, LINK_REF, quote(path))


def law_link(path, text=None):
    return "[%s](%s)" % (text or path, law_url(path))


GEN_DIR = os.path.join(LEAN, "LtLaw", "Gen")
RESULTS = os.path.join(LEAN, "results")

SOURCES = [("konstitucija", "konstitucija"), ("kodeksai", "kodeksas"), ("istatymai", "istatymas")]
CHUNK = 250          # list literal chunk size (keeps elaboration shallow)
SHARD_BYTES = 700_000

WS = re.compile(r"[\u00a0\u202f\u2009\u2007\t ]+")
SUP = "¹²³⁴⁵⁶⁷⁸⁹⁰"
NUM = r"\d+(?:\.\d+)?(?:\(\d+\))?[%s]*" % SUP

# `N straipsnis` heading at the start of a line.  `straipsnis` must be followed by
# end of line, a full stop or whitespace (this rejects "111 straipsnis);" text).
ART_RE = re.compile(r"^(%s)\s*straipsnis(?:\.|\s|$)(.*)$" % NUM)
UNNUM_RE = re.compile(r"^straipsnis(?:\.|$)(.*)$")   # heading whose number was lost in the source
PART_RE = re.compile(r"^(\d+)\.(?=\s|[^\d.])")                # "12. text"
POINT_RE = re.compile(r"^(\d+) ?\)")                              # "3) text"
SUBPOINT_RE = re.compile(r"^([a-ząčęėįšųūž]) ?\)")                # "a) text"
AMEND_RE = re.compile(r"\[Nr\.[^\]]*\]\((?:\.\./)+pakeitimai/(\d{4})/([^)]+?)\.md\)")
IK_RE = re.compile(r"i\. ?k\. ?(\S+)\s*$")
DATE_LINE_RE = re.compile(r"^\d{4}\s*m\..*\bNr\.")
REPEALED_RE = re.compile(r"neteko\s+galios|netekęs\s+galios|netekusi\s+galios|panaikintas", re.I)

MARKER = (r"(?:šio|šios|šiame|šioje)\s+"
          r"(?:konstitucinio\s+įstatymo|įstatymo|įstatyme|kodekso|kodekse|Konstitucijos|Konstitucijoje|Statuto)")
KIND_WORD = re.compile(r"(kodeks)", re.I)
LIST = r"%s(?:(?:\s*,\s*|\s+(?:ir|ar|arba)\s+|\s*[–-]\s*)%s)*" % (NUM, NUM)
# optional "<parts> dalis [<points> punktas]" after an article
LETTERS = r"[a-ząčęėįšųūž]\b(?:(?:\s*,\s*|\s+(?:ir|ar|arba)\s+)[a-ząčęėįšųūž]\b)*"
SUBPT = r"(?:\s+(" + LETTERS + r")\s+papunk[tč]\w*)?"
SUBTAIL = r"(?:\s+(" + LIST + r")\s+dal\w+(?:\s+(" + LIST + r")\s+punkt\w+" + SUBPT + r")?)?"
INTERNAL_RE = re.compile(r"(" + MARKER + r")\s+(" + LIST + r")\s+straipsni\w*" + SUBTAIL, re.I)
SELF_ART_RE = re.compile(r"(?<!\w)šio\s+straipsnio\s+(" + LIST + r")\s+dal\w+(?:\s+(" + LIST + r")\s+punkt\w+" + SUBPT + r")?", re.I)
PART_WORD_RE = re.compile(r"\bdal(?:is|ies|yje|į|yse|ių|iai)\b")
SELF_PART_RE = re.compile(r"(?<!\w)šios\s+dalies\s+(" + LIST + r")\s+punkt\w+" + SUBPT, re.I)
BARE_RE = re.compile(r"(?<![\w.(])(" + LIST + r")\s+straipsni\w*")
NUM_RE = re.compile(NUM)


SUP_MAP = str.maketrans("¹²³⁴⁵⁶⁷⁸⁹⁰", "123456789" + "0")
SUP_MAP = str.maketrans({"¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁰": "0"})


HEADS = r"(įstatymo|kodekso|konstitucinio\s+įstatymo|statuto|Konstitucijos)"
# citation of ANOTHER act by name: "<name> įstatymo [Nr. IX-751] 5 straipsnio 3 dalies 2 punktas"
XCITE_RE = re.compile(r"(?<![\wšŠ])" + HEADS + r"\s+(?:Nr\.\s*([IVXLC]+-\d+)\s+)?(" + LIST + r")\s+straipsni\w*" + SUBTAIL, re.I)
# "…įstatymo 12, 13 straipsnių pakeitimo įstatymas", "… 8(1) straipsnis (Žin., 1991, …)": names another act
# (an amending / repealing act, or a repealed article in a list of repeals), not an article of this one
TITLE_TAIL_RE = re.compile(r"\s*(?:\(\s*Žin\b|,?\s*(?:dalinio\s+)?(?:pakeitimo|papildymo|pripažinimo|panaikinimo)\b)", re.I)
ACT_FROM_STEM = re.compile(r"-([ivxlc]+p?-\d+)$")
WORD_RE = re.compile(r"[\wąčęėįšųūžĄČĘĖĮŠŲŪŽ\-]+")


MONTHS = {"sausio": 1, "vasario": 2, "kovo": 3, "balandžio": 4, "gegužės": 5, "birželio": 6, "liepos": 7,
          "rugpjūčio": 8, "rugsėjo": 9, "spalio": 10, "lapkričio": 11, "gruodžio": 12}
ADOPTED_RE = re.compile(r"^(\d{4})\s*m\.\s*(\w+)\s+(\d+)\s*d\.")


def canon(label):
    """Canonical article label. The source writes 18^1 as `18(1)`, `18¹` or `181`
    (superscripts flattened); all become `181`."""
    label = label.translate(SUP_MAP)
    return re.sub(r"\((\d+)\)", r"\1", label)


def norm(s):
    return WS.sub(" ", s).strip()


def lean_str(s):
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")
    return '"' + s + '"'


END_RE = re.compile(
    r"(?:\bskelbiu\s+šį\b)"                                   # promulgation line
    r"|(?:^įgyvendinami\s+europos\s+sąjungos\s+teisės\s+aktai)"  # EU-acts annex heading
    r"|(?:^(?:\d+\s+)?pried(?:as|ėlis)\.?$)"                       # "PRIEDAS", "1 priedėlis"
    r"|(?:^.{0,70}\bpried(?:as|ėlis)$)",                            # "... įstatymo priedas"
    re.I)


NOTE_RE = re.compile(r"(?:pakeitim|naikinim|papildym|redakcij|panaikinim)\w*\s*:$", re.I)


def is_note_line(line):
    """Amendment annotation lines ("Straipsnio dalies pakeitimai:"), not statute text.
    Statute text can also end in ':' and mention "pakeitimas", so only short lines that
    do not begin with a part/point number count as notes."""
    if line.startswith("["):
        return True
    return len(line) < 100 and not line[:1].isdigit() and bool(NOTE_RE.search(line))


def finalize(sec):
    """Build the part/point hierarchy of an article from its events.

    Numbered articles (`1.`, `2.` ...) use their numbers.  An article without numbered parts
    is made of unnumbered paragraphs, which Lithuanian drafting counts as parts by position:
    the k-th paragraph is part `k`; points belong to the paragraph before them."""
    ev = sec.pop("events")
    # Positional mode: no numbered part, or the only numbered parts are repealed stubs
    # ("4. Neteko galios ..."), as in articles whose live paragraphs are unnumbered.
    positional = all(rep for kind, _, rep in ev if kind == "d")
    parts, subs = [], []
    k = 0
    cur_label = ""          # label of the part current after each event (for "@n" part refs)
    cur_at = [""]           # cur_at[i] = part label after the first i events
    for kind, lab, _rep in ev:
        if kind == "d":
            parts.append([lab, []]); subs.append("d:" + lab); cur_label = lab
            if lab.isdigit():
                k = int(lab)
        elif kind == "para" and positional:
            k += 1
            parts.append([str(k), []]); cur_label = str(k)
        elif kind in ("p", "sp"):
            if not parts:
                parts.append(["", []])
            pts = parts[-1][1]
            if kind == "p":
                pts.append([lab, []]); subs.append("p:" + lab)
            else:
                if not pts:
                    pts.append(["", []])
                pts[-1][1].append(lab); subs.append("sp:" + lab)
        cur_at.append(cur_label)
    sec["parts"], sec["subs"] = parts, subs
    sec["srefs"] = [(w, a, cur_at[int(pa[1:])] if pa.startswith("@") else pa, po, sp)
                    for (w, a, pa, po, sp) in sec["srefs"]]


def add_sub_refs(out, word, art, part_list, point_list, sub_list=None):
    """Part (dalis), point (punktas) and sub-point (papunktis) references; art None = the citing
    article.  Tuple: (word, art, part, point, sub); "" = not cited."""
    parts = [canon(x) for x in NUM_RE.findall(part_list)]
    points = [canon(x) for x in NUM_RE.findall(point_list)] if point_list else []
    subs = re.findall(r"(?<!\w)[a-ząčęėįšųūž]\b", sub_list) if sub_list else []
    for pt in parts:
        if len(parts) == 1 and points:
            for q in points:
                if len(points) == 1 and subs:
                    for sp in subs:
                        out.append((word, art, pt, q, sp))
                else:
                    out.append((word, art, pt, q, ""))
        else:
            out.append((word, art, pt, "", ""))


def parse(path, kind):
    raw = open(path, encoding="utf-8").read().split("\n")
    first = raw[0] if raw else ""
    m = IK_RE.search(first)
    stem = os.path.splitext(os.path.basename(path))[0]
    ik = m.group(1) if m else stem
    # title: lines up to the date line (or the first article)
    tl = []
    for ln in raw[1:14]:
        n = norm(ln)
        if not n:
            continue
        if DATE_LINE_RE.match(n) or ART_RE.match(n):
            break
        if n.upper().startswith("LIETUVOS RESPUBLIKOS") and tl:
            tl = []                       # drop publication / redaction notes that precede the title
        tl.append(n)
    adopted = None
    for ln in raw[1:30]:
        am_ = ADOPTED_RE.match(norm(ln))
        if am_ and am_.group(2).lower() in MONTHS:
            adopted = (int(am_.group(1)), MONTHS[am_.group(2).lower()], int(am_.group(3)))
            break
    effective = None
    in_eff = False
    for ln in raw[1:400]:
        nn = norm(ln)
        am2 = ART_RE.match(nn)
        if am2:
            in_eff = "įsigaliojim" in am2.group(2).lower()
            continue
        if in_eff:
            em = re.search(r"įsigalioja\s+(?:nuo\s+)?(\d{4})\s*m\.\s*(\w+)\s+(\d+)\s*d\.", nn)
            if em and em.group(2).lower() in MONTHS:
                effective = (int(em.group(1)), MONTHS[em.group(2).lower()], int(em.group(3)))
                break
    title = norm(" ".join(tl)) or stem
    title = title[:300]
    is_constitution = stem == "konstitucija"

    sections = []          # dicts: ctx,label,title,repealed,subs,refs,amends
    front_x = []
    front_amends = []
    front_refs = []
    trailer_amends = []
    cur = None
    ctx_n = 1
    seen_in_ctx = set()
    trailer = False
    prev_kind, blank = "head", False
    for ln in raw[1:]:
        n = norm(ln)
        if not n:
            blank = True
            continue
        was_blank, blank = blank, False
        am = ART_RE.match(n)
        inferred = False
        if not am:
            um = UNNUM_RE.match(n)
            if um and cur is not None and re.fullmatch(r"\d+", cur["label"]):
                # number lost in the source text: continue the sequence
                inferred = True
                am = um
        if am:
            trailer = False
            if inferred:
                label = str(int(cur["label"]) + 1)
                ttl = am.group(1).strip()
            else:
                label = canon(am.group(1))
                ttl = am.group(2).strip()
            # numbering restarts at 1 (enacting law followed by the code it enacts): new ctx
            if label == "1" and "1" in seen_in_ctx and not inferred:
                ctx_n += 1
                seen_in_ctx = set()
            seen_in_ctx.add(label)
            cur = {"ctx": "body" if ctx_n == 1 else "doc%d" % ctx_n, "label": label, "title": ttl[:200],
                   "repealed": bool(REPEALED_RE.search(ttl)), "inferred": inferred,
                   "events": [], "refs": [], "srefs": [], "xcites": [], "amends": []}
            sections.append(cur)
            prev_kind = "head"
            blank = False
            continue
        if re.fullmatch(r"Pakeitimai:?", n) or (len(n) < 400 and not PART_RE.match(n) and not POINT_RE.match(n)
                                                 and END_RE.search(n)):
            # end of the statute body (signature block, annexes) or revision history
            trailer = True
            continue
        if trailer:
            # the instrument's own revision history: only the amendment links matter
            for a in AMEND_RE.finditer(n):
                trailer_amends.append((int(a.group(1)), a.group(2)))
            continue
        target = cur if cur is not None else None
        for a in AMEND_RE.finditer(n):
            (target["amends"] if target else front_amends).append((int(a.group(1)), a.group(2)))
        if is_note_line(n):
            prev_kind = "note"
            continue
        if cur is not None:
            sm = PART_RE.match(n)
            pm = POINT_RE.match(n)
            lm = SUBPOINT_RE.match(n)
            last_pt = next((int(l) for k, l, _ in reversed(cur["events"]) if k == "p" and l.isdigit()), None)
            no_part_yet = not any(k == "d" and not r for k, _, r in cur["events"])
            if sm and no_part_yet and last_pt is not None and canon(sm.group(1)) == str(last_pt + 1) \
                    and cur["events"][-1][0] in ("p", "sp"):
                sm, pm = None, sm                       # "9." in a list 1) ... 8): the point 9, typed `9.`
            if sm:
                cur["events"].append(("d", canon(sm.group(1)), bool(REPEALED_RE.search(n))))
                prev_kind = "part"
            elif pm:
                cur["events"].append(("p", canon(pm.group(1)), False))
                prev_kind = "point"
            elif lm:
                cur["events"].append(("sp", lm.group(1), False))
                prev_kind = "point"
            else:
                if n.isupper() and len(n) < 160:
                    prev_kind = "head"              # "ANTRASIS SKIRSNIS", "II SKYRIUS": belongs to the next article
                    continue_ = True
                else:
                    continue_ = False
                # plain text: starts a new (unnumbered) paragraph unless it continues a wrapped line
                if not continue_:
                    if was_blank or prev_kind in ("head", "note"):
                        cur["events"].append(("para", "", False))
                    prev_kind = "plain"
        refs = cur["refs"] if cur is not None else front_refs
        for pat in [INTERNAL_RE] + ([BARE_RE] if is_constitution else []):
            for r in pat.finditer(n):
                word = r.group(1) if pat is INTERNAL_RE else ""
                lst = r.group(2) if pat is INTERNAL_RE else r.group(1)
                arts = [canon(x) for x in NUM_RE.findall(lst)]
                for lab in arts:
                    refs.append((word, lab))
                if pat is INTERNAL_RE and cur is not None and len(arts) == 1 and r.group(3):
                    add_sub_refs(cur["srefs"], word, arts[0], r.group(3), r.group(4), r.group(5))
        if not is_constitution:
            xs = cur["xcites"] if cur is not None else front_x
            for r in XCITE_RE.finditer(n):
                pre = n[:r.start()]
                if re.search(r"(šio|šios|šiame|šioje)\s*$", pre, re.I):
                    continue                                   # an internal reference
                if TITLE_TAIL_RE.match(n[r.end():r.end() + 40]):
                    continue                                   # the title of an amending act
                arts = [canon(x) for x in NUM_RE.findall(r.group(3))]
                words = WORD_RE.findall(pre)[-14:]
                snip = n[max(0, r.start() - 70):r.end() + 25]
                out = []
                if len(arts) == 1 and r.group(4):
                    add_sub_refs(out, "", arts[0], r.group(4), r.group(5), r.group(6))
                if out:
                    for (_, _, pa, po, sp) in out:
                        xs.append((words, re.sub(r"\s+", " ", r.group(1).lower()), r.group(2), arts[0], pa, po, sp, snip))
                else:
                    for a in arts:
                        xs.append((words, re.sub(r"\s+", " ", r.group(1).lower()), r.group(2), a, "", "", "", snip))
        if cur is not None:
            for r in SELF_ART_RE.finditer(n):
                add_sub_refs(cur["srefs"], "", None, r.group(1), r.group(2), r.group(3))
            for r in SELF_PART_RE.finditer(n):
                if PART_WORD_RE.search(n[:r.start()]):
                    continue        # "…17 straipsnio 1 dalies …, šios dalies 4 punktuose": refers back, not to this part
                subs = re.findall(r"(?<!\w)[a-ząčęėįšųūž]\b", r.group(2)) if r.group(2) else []
                qs = [canon(q) for q in NUM_RE.findall(r.group(1))]
                for q in qs:
                    if len(qs) == 1 and subs:
                        for sp in subs:
                            cur["srefs"].append(("", None, "@%d" % len(cur["events"]), q, sp))
                    else:
                        cur["srefs"].append(("", None, "@%d" % len(cur["events"]), q, ""))
    for sec in sections:
        finalize(sec)
    if kind == "kodeksas" and re.match(r"(baudziamojo-kodekso-patvirtinimo|baudziamojo-proceso-kodekso|bausmiu-vykdymo-kodekso)", stem):
        # the three codes enter into force together; the date is set by IX-1162 (kodeksai/baudziamojo-kodekso-patvirtinto-…)
        effective = (2003, 5, 1)
    return {"path": os.path.relpath(path, ROOT), "ik": ik, "kind": kind, "title": title,
            "sections": sections, "front_amends": front_amends, "front_refs": front_refs,
            "trailer_amends": trailer_amends, "front_x": front_x, "adopted": adopted, "effective": effective,
            "actnr": (ACT_FROM_STEM.search(stem).group(1).upper() if ACT_FROM_STEM.search(stem) else "")}


def has_sub_sec(sec, part, point, sub=""):
    """Does the parsed article have the cited part / point / sub-point (part "" = none cited)?"""
    if part == "":
        return True
    return any(pl == part and (point == "" or any(q == point and (sub == "" or sub in sps) for q, sps in pts))
               for (pl, pts) in sec["parts"])


def fold(text):
    """Lower case, no diacritics: `kontrolės` = `kontroles` (file names carry no diacritics)."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def build_names(instruments):
    """Citable names -> [(instrument, ctx)].  `Lietuvos Respublikos pelno mokesčio įstatymas` is cited
    as `pelno mokesčio įstatymo`: only the head noun changes case.  A code's enacting law
    (`… kodekso patvirtinimo …`) also answers to the code's name, in the numbering of the code."""
    names = {}
    def add(key, ins, ctx):
        key = " ".join(WORD_RE.findall(fold(key)))        # same tokens as a citation (no commas or hyphens)
        names.setdefault(key, [])
        if all(x[0] is not ins for x in names[key]):
            names[key].append((ins, ctx))
    for ins in instruments:
        t = re.sub(r"\s+", " ", ins["title"])
        m = re.search(r"LIETUVOS RESPUBLIKOS\s+(.*)", t)
        base = m.group(1) if m else t
        ctxs = list(OrderedDict.fromkeys(x["ctx"] for x in ins["sections"])) or ["body"]
        mm = re.match(r"(.+?)\s+(KONSTITUCINIS ĮSTATYMAS|ĮSTATYMAS|KODEKSAS|STATUTAS)\b", base)
        if mm and mm.group(2) != "ĮSTATYMAS" or (mm and mm.group(1)):
            head = {"ĮSTATYMAS": "įstatymo", "KODEKSAS": "kodekso", "STATUTAS": "statuto",
                    "KONSTITUCINIS ĮSTATYMAS": "konstitucinio įstatymo"}[mm.group(2)]
            add(mm.group(1) + " " + head, ins, "body")
        # the file name keeps the name the law had when it was adopted (`aplinkos-apsaugos-valstybines-kontroles-istatymas-ix-1005`
        # is now called `… valstybinės priežiūros …`): older laws cite it by that name
        st = re.sub(r"-[ivxlc]+-\d+$", "", os.path.splitext(os.path.basename(ins["path"]))[0])
        sm = re.match(r"(.+)-istatymas$", st)
        if sm:
            add(sm.group(1).replace("-", " ") + " įstatymo", ins, "body")
        mk = re.match(r"(.+? KODEKSO) PATVIRTINIM", base)
        if mk:
            add(mk.group(1), ins, ctxs[-1])
        if ins["path"].endswith("konstitucija/konstitucija.md"):
            add("konstitucijos", ins, "body")
    return names


def dedup(seq):
    return list(OrderedDict.fromkeys(seq))


def build_amend_index():
    idx = {}
    base = os.path.join(ROOT, "pakeitimai")
    for y in sorted(os.listdir(base)):
        if not re.fullmatch(r"\d{4}", y):
            continue
        stems = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(base, y))
                       if f.endswith(".md"))
        idx[int(y)] = stems
    return idx


def chunks(items, n=CHUNK):
    return [items[i:i + n] for i in range(0, len(items), n)] or [[]]


def emit_list(name, typ, elems, out):
    """Emit `def name : List typ := a ++ b ++ ...` split in chunks."""
    parts = []
    for k, ch in enumerate(chunks(elems)):
        nm = "%s_%d" % (name, k)
        out.append("def %s : List %s := [%s]" % (nm, typ, ", ".join(ch)))
        parts.append(nm)
    out.append("def %s : List %s := %s" % (name, typ, " ++ ".join(parts)))


def main():
    amend_idx = build_amend_index()
    amend_pos = {y: {s: i for i, s in enumerate(v)} for y, v in amend_idx.items()}

    instruments = []
    for d, kind in SOURCES:
        for dp, _dn, fns in os.walk(os.path.join(ROOT, d)):
            for fn in fns:
                if fn.endswith(".md"):
                    instruments.append(parse(os.path.join(dp, fn), kind))
    instruments.sort(key=lambda i: (["konstitucija", "kodeksas", "istatymas"].index(i["kind"]), i["path"]))

    # unique identifiers
    seen = Counter(i["ik"] for i in instruments)
    for i in instruments:
        if seen[i["ik"]] > 1:
            i["ik"] = i["ik"] + "@" + os.path.splitext(os.path.basename(i["path"]))[0]

    for n, ins in enumerate(instruments, 1):
        ins["n"] = n
        yrs = [y for y, _ in ins["front_amends"] + ins["trailer_amends"]] + [y for x in ins["sections"] for y, _ in x["amends"]]
        ins["last_amend"] = max(yrs) if yrs else None
    names = build_names(instruments)
    by_act = {}
    for ins in instruments:
        if ins["actnr"]:
            by_act.setdefault(ins["actnr"], []).append(ins)
    tcache = {}

    def tinfo(t):
        """Positions of each (ctx, label) in instrument t: all, and the first non-repealed."""
        if t["n"] not in tcache:
            allp, live = {}, {}
            for i, x in enumerate(t["sections"]):
                k = (x["ctx"], x["label"])
                allp.setdefault(k, []).append(i)
                if not x["repealed"]:
                    live.setdefault(k, i)
            tcache[t["n"]] = (allp, live)
        return tcache[t["n"]]

    def resolve_x(words, head, nr):
        """Name of another act -> (instrument, ctx) | None; second value says why not."""
        if nr:
            c = by_act.get(nr.upper(), [])
            return ((c[0], "body"), "") if len(c) == 1 else (None, "nr")
        low = [fold(w) for w in words]
        for k in range(len(words), 0, -1):
            key = (" ".join(low[-k:]) + " " + fold(head)) if head != "konstitucijos" else "konstitucijos"
            if key in names:
                c = names[key]
                if len(c) > 1:
                    return None, "ambiguous"
                # a shorter suffix can hide a longer name that is not in the repository: accept only when the
                # name is clearly delimited ("Lietuvos Respublikos …", a capitalised start, or a code)
                strong = (k < len(words) and low[-k - 1] == "respublikos") or words[-k][:1].isupper() \
                    or head in ("kodekso", "konstitucijos")
                return (c[0], "") if strong else (None, "weak")
        return None, "unresolved"

    counts = Counter()
    faults_md = []
    cross_thms = []
    dup_md = []
    inferred_md = []
    xf_md = []
    shards = [[]]
    shard_size = 0
    for ins in instruments:
        n = ins["n"]
        secs = ins["sections"]
        keys = [(s["ctx"], s["label"]) for s in secs]
        first_pos = {}
        for i, k in enumerate(keys):
            first_pos.setdefault(k, i)
        # A label can occur twice: a repealed stub ("Neteko galios nuo …", "Straipsnio naikinimas:")
        # followed by the live text.  Part/point references resolve to the first non-repealed one.
        live_pos = {}
        for i, k in enumerate(keys):
            if not secs[i]["repealed"]:
                live_pos.setdefault(k, i)
        all_pos = {}
        for i, k in enumerate(keys):
            all_pos.setdefault(k, []).append(i)
        ctxs = list(OrderedDict.fromkeys(c for c, _ in keys)) or ["body"]

        def resolve(site_ctx, word, lab):
            """Which numbering a reference points into: 'šio kodekso' -> the code
            (last numbering of the file); otherwise the citing article's own."""
            if KIND_WORD.search(word):
                if len(ctxs) > 1:
                    return ctxs[-1], lab
                if ins["kind"] == "istatymas":
                    return None          # "šio kodekso" in an ordinary law names another code
            return site_ctx, lab

        # internal refs: (site, ctx, label, position)
        irefs = []
        # (the text before the first article is not checked: it holds registry notes (TAR pastaba) and headings that
        # quote the amending act, whose "šio įstatymo N straipsnis" is not an article of this law)
        for site, site_ctx, refs in [("%s:%s" % (s["ctx"], s["label"]), s["ctx"], s["refs"]) for s in secs]:
            for (c, t) in dedup(r for r in (resolve(site_ctx, w, l) for (w, l) in refs) if r):
                irefs.append((site, c, t, first_pos.get((c, t), len(keys))))
        ifaults = [(s, c, t) for (s, c, t, p) in irefs if p >= len(keys)]

        # part / point refs: (site, ctx, label, part, point, position of the article)
        def has_sub(sec, part, point, sub=""):
            # any part with this label (`1^1` and `11` flatten to the same label)
            return any(pl == part and (point == "" or any(q == point and (sub == "" or sub in sps)
                                                          for q, sps in pts))
                       for (pl, pts) in sec["parts"])

        def pick(tgt, part, point, sub):
            """Position of the occurrence of article `tgt` a part/point reference resolves to.
            A label can occur twice (repealed stub + live text; or 18^1 / 181 flattened to the same
            label).  Prefer an occurrence that has the cited part; else the first live one."""
            cands = all_pos.get(tgt)
            if not cands:
                return len(keys), False
            for i in cands:
                if has_sub(secs[i], part, point, sub):
                    return i, len(cands) > 1
            return live_pos.get(tgt, cands[0]), False

        srefs = []
        for sec in secs:
            site = "%s:%s" % (sec["ctx"], sec["label"])
            found = []
            for (w, art, part, point, sub) in sec["srefs"]:
                tgt = (sec["ctx"], sec["label"]) if art is None else resolve(sec["ctx"], w, art)
                if tgt:
                    pos, amb = pick(tgt, part, point, sub)
                    counts["part_point_refs_ambiguous_label"] += 1 if amb else 0
                    found.append((site, tgt[0], tgt[1], part, point, sub, pos))
            srefs.extend(dedup(found))
        sfaults = [(s_, c, t, pa, po, sp, p) for (s_, c, t, pa, po, sp, p) in srefs
                   if p >= len(keys) or not has_sub(secs[p], pa, po, sp)]

        # references to OTHER acts by name: (site, registry index, target ik, ctx, label, part, point, sub, position)
        xrefs = []
        snips = {}
        for site, xs in [("frontmatter", ins["front_x"])] + \
                [("%s:%s" % (sec["ctx"], sec["label"]), sec["xcites"]) for sec in secs]:
            found = []
            for (words, head, nr, art, pa, po, sp, snip) in xs:
                counts["cross_cites"] += 1
                res, why = resolve_x(words, head, nr)
                if res is None:
                    counts["cross_cites_" + why] += 1
                    continue
                tins, tctx = res
                allp, live = tinfo(tins)
                tsecs = tins["sections"]
                cands = allp.get((tctx, art))
                if not cands:
                    pos = len(tsecs)
                else:
                    pos = next((i for i in cands if has_sub_sec(tsecs[i], pa, po, sp)), None)
                    if pos is None:
                        pos = live.get((tctx, art), cands[0])
                if pos >= len(tsecs) or not has_sub_sec(tsecs[pos], pa, po, sp):
                    tdate = (tins["effective"] if tins["kind"] == "kodeksas" else None) or tins["adopted"]
                    # (an old law amended after the cited act may have gained the citation later: keep those)
                    if tins is not ins and ins["adopted"] and tdate and ins["adopted"] < tdate \
                            and not (ins["last_amend"] and ins["last_amend"] >= tdate[0]):
                        # a law adopted before the cited act cannot cite it: it names an earlier act of that name
                        counts["cross_cites_earlier_version"] += 1
                        continue
                found.append((site, tins["n"] - 1, tins["ik"], tctx, art, pa, po, sp, pos))
                snips[(site, tins["n"] - 1, tctx, art, pa, po, sp)] = snip
            xrefs.extend(dedup(found))
        xfaults = [x for x in xrefs
                   if x[8] >= len(instruments[x[1]]["sections"]) or not has_sub_sec(instruments[x[1]]["sections"][x[8]], x[5], x[6], x[7])]
        counts["cross_refs"] += len(xrefs)
        counts["cross_ref_faults"] += len(xfaults)
        if xrefs:
            cross_thms.append((n, xfaults))
        for (s_, ti, tik, c, t, pa, po, sp, pos) in xfaults:
            xf_md.append("* `%s` (%s) → **%s** `%s:%s`%s%s%s: nėra — „…%s…“" % (
                s_, law_link(ins["path"], ins["path"].split("/")[-1][:50]), instruments[ti]["title"][:60], c, t,
                " %s d." % pa if pa else "", " %s p." % po if po else "", " %s papunktis" % sp if sp else "",
                snips.get((s_, ti, c, t, pa, po, sp), "")))

        # amendment refs
        arefs = []
        for site, am in [("frontmatter", ins["front_amends"])] + \
                [("%s:%s" % (s["ctx"], s["label"]), s["amends"]) for s in secs] + \
                [("trailer", ins["trailer_amends"])]:
            for (y, stem) in dedup(am):
                pos = amend_pos.get(y, {}).get(stem)
                if pos is None:
                    pos = len(amend_idx.get(y, []))
                arefs.append((site, y, stem, pos))
        afaults = [(s, y, st) for (s, y, st, p) in arefs
                   if p >= len(amend_idx.get(y, []))]

        # duplicates (executable layer only)
        dups = ["%s:%s" % k for k, c in Counter(keys).items() if c > 1]
        if dups:
            dup_md.append("* %s — %s: %s" % (law_link(ins["path"]), ins["title"][:70], ", ".join(dups[:20])
                                              + (" …" if len(dups) > 20 else "")))

        for k, x in enumerate(secs):
            if x["inferred"]:
                counts["sections_number_inferred"] += 1
                nxt = next((y for y in secs[k + 1:] if not y["inferred"] and y["ctx"] == x["ctx"]), None)
                bad = bool(nxt and re.fullmatch(r"\d+", nxt["label"]) and int(nxt["label"]) <= int(x["label"]))
                if bad:
                    counts["inferred_inconsistent"] += 1
                inferred_md.append("* %s — `%s:%s` %s%s" % (law_link(ins["path"]), x["ctx"], x["label"], x["title"][:70],
                                   "  **NEATITINKA kito numerio**" if bad else ""))

        counts["instruments"] += 1
        counts["instruments_" + ins["kind"]] += 1
        counts["sections"] += len(secs)
        counts["sections_repealed"] += sum(1 for s in secs if s["repealed"])
        counts["subdivisions"] += sum(len(x["subs"]) for x in secs)
        counts["internal_refs"] += len(irefs)
        counts["internal_ref_faults"] += len(ifaults)
        counts["part_point_refs"] += len(srefs)
        counts["part_point_ref_faults"] += len(sfaults)
        counts["parts"] += sum(len(x["parts"]) for x in secs)
        counts["points"] += sum(len(pp) for x in secs for _, pp in x["parts"])
        counts["amendment_refs"] += len(arefs)
        counts["amendment_ref_faults"] += len(afaults)
        counts["duplicate_labels"] += len(dups)
        if ifaults or afaults or sfaults:
            faults_md.append("### %s\n%s\n" % (ins["title"][:110], law_link(ins["path"])))
            for s, c, t in ifaults:
                faults_md.append("* `%s` nurodo šio akto straipsnį `%s:%s`, kurio akte nėra" % (s, c, t))
            for s_, c, t, pa, po, sp, _p in sfaults:
                faults_md.append("* `%s` nurodo `%s:%s` straipsnio %s dalį%s%s, kurios nėra" % (
                    s_, c, t, "`" + pa + "`" if pa else "(be numerio)", " `%s` punktą" % po if po else "",
                    " `%s` papunktį" % sp if sp else ""))
            for s, y, st in afaults:
                faults_md.append("* `%s` nurodo pakeitimą `pakeitimai/%d/%s.md`, kurio nėra" % (s, y, st))
            faults_md.append("")

        # ---- Lean text for this instrument
        out = []
        out.append("-- %s" % ins["path"])
        def parts_lean(parts):
            return "[" + ", ".join("(%s, [%s])" % (lean_str(pl), ", ".join(
                "(%s, [%s])" % (lean_str(q), ", ".join(lean_str(x) for x in sp)) for q, sp in pts))
                for pl, pts in parts) + "]"

        sec_elems = ['{ ctx := %s, label := %s, title := %s, repealed := %s, parts := %s }' % (
            lean_str(s["ctx"]), lean_str(s["label"]), lean_str(s["title"]), "true" if s["repealed"] else "false",
            parts_lean(s["parts"])) for s in secs]
        emit_list("i%d_sections" % n, "Section", sec_elems, out)
        emit_list("i%d_internalRefs" % n, "(String × String × String × Nat)",
                  ["(%s, %s, %s, %d)" % (lean_str(s), lean_str(c), lean_str(t), p) for (s, c, t, p) in irefs], out)
        emit_list("i%d_subRefs" % n, "SubRef",
                  ["⟨%s, %s, %s, %s, %s, %s, %d⟩" % (lean_str(s_), lean_str(c), lean_str(t), lean_str(pa), lean_str(po),
                                                    lean_str(sp), p) for (s_, c, t, pa, po, sp, p) in srefs], out)
        emit_list("i%d_extRefs" % n, "Cite",
                  ["⟨%s, %d, %s, %s, %s, %s, %s, %s, %d⟩" % (lean_str(s_), ti, lean_str(tik), lean_str(c), lean_str(t),
                                                           lean_str(pa), lean_str(po), lean_str(sp), pos)
                   for (s_, ti, tik, c, t, pa, po, sp, pos) in xrefs], out)
        emit_list("i%d_amendRefs" % n, "(String × Nat × String × Nat)",
                  ["(%s, %d, %s, %d)" % (lean_str(s), y, lean_str(st), p) for (s, y, st, p) in arefs], out)
        out.append("def i%d : Instr := { ik := %s, kind := %s, title := %s, sections := i%d_sections, "
                   "internalRefs := i%d_internalRefs, subRefs := i%d_subRefs, extRefs := i%d_extRefs, amendRefs := i%d_amendRefs }" % (
                       n, lean_str(ins["ik"]), lean_str(ins["kind"]), lean_str(ins["title"]), n, n, n, n, n))
        out.append("theorem i%d_count : i%d.sections.length = %d := by decide +kernel" % (n, n, len(secs)))
        out.append("theorem i%d_internal : internalFaults i%d = [%s] := by decide" % (
            n, n, ", ".join("(%s, %s, %s)" % (lean_str(s), lean_str(c), lean_str(t)) for s, c, t in ifaults)))
        out.append("theorem i%d_sub : subFaults i%d = [%s] := by decide" % (
            n, n, ", ".join("⟨%s, %s, %s, %s, %s, %s, %d⟩" % (tuple(lean_str(x) for x in f[:6]) + (f[6],)) for f in sfaults)))
        out.append("theorem i%d_amend : amendFaults i%d = [%s] := by decide" % (
            n, n, ", ".join("(%s, %d, %s)" % (lean_str(s), y, lean_str(st)) for s, y, st in afaults)))
        out.append("")
        text = "\n".join(out)
        if shard_size and shard_size + len(text) > SHARD_BYTES:
            shards.append([])
            shard_size = 0
        shards[-1].append(text)
        shard_size += len(text)
        ins["shard"] = len(shards)

    # ---- write files
    os.makedirs(GEN_DIR, exist_ok=True)
    for f in os.listdir(GEN_DIR):
        if f.startswith("Shard") and f.endswith(".lean"):
            os.remove(os.path.join(GEN_DIR, f))
    header = ("-- Sugeneruota: tools/generate.py. Neredaguokite ranka.\n"
              "-- Generated by tools/generate.py. Do not edit by hand.\n")
    for k, body in enumerate(shards, 1):
        with open(os.path.join(GEN_DIR, "Shard%02d.lean" % k), "w", encoding="utf-8") as fh:
            fh.write(header + "import LtLaw.Basic\nimport LtLaw.Index\n\n"
                     "set_option maxRecDepth 8192\nset_option maxHeartbeats 0\n\n"
                     "namespace LtLaw.Gen\n\n" + "\n".join(body) + "\nend LtLaw.Gen\n")
    with open(os.path.join(LEAN, "LtLaw", "Gen.lean"), "w", encoding="utf-8") as fh:
        fh.write(header + "\n".join("import LtLaw.Gen.Shard%02d" % k for k in range(1, len(shards) + 1)) + "\n")

    # registry of all instruments + cross-act theorems (they need every instrument in scope)
    for f in os.listdir(os.path.join(LEAN, "LtLaw")):
        pass
    cross_dir = os.path.join(LEAN, "LtLaw", "Cross")
    os.makedirs(cross_dir, exist_ok=True)
    for f in os.listdir(cross_dir):
        os.remove(os.path.join(cross_dir, f))
    reg_lines = [header + "import LtLaw.Gen\n\nset_option maxRecDepth 8192\n\nnamespace LtLaw\n",
                 "/-- Every instrument, in generator order: `registry[k]` is `Gen.i(k+1)`. -/"]
    parts_ = []
    for k, ch in enumerate(chunks(["Gen.i%d" % i["n"] for i in instruments])):
        reg_lines.append("def registry_%d : List Instr := [%s]" % (k, ", ".join(ch)))
        parts_.append("registry_%d" % k)
    reg_lines.append("def registry : List Instr := %s\n\nend LtLaw\n" % " ++ ".join(parts_))
    with open(os.path.join(LEAN, "LtLaw", "Registry.lean"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(reg_lines))
    per = 40
    cross_files = []
    for k in range(0, len(cross_thms), per):
        name = "Part%02d" % (k // per + 1)
        cross_files.append(name)
        body = []
        for (n, xf) in cross_thms[k:k + per]:
            body.append("theorem i%d_ext : extFaults registry Gen.i%d = [%s] := by decide" % (
                n, n, ", ".join("⟨%s, %d, %s, %s, %s, %s, %s, %s, %d⟩" % (lean_str(a[0]), a[1], lean_str(a[2]), lean_str(a[3]),
                                                                       lean_str(a[4]), lean_str(a[5]), lean_str(a[6]),
                                                                       lean_str(a[7]), a[8]) for a in xf)))
        with open(os.path.join(cross_dir, name + ".lean"), "w", encoding="utf-8") as fh:
            fh.write(header + "import LtLaw.Registry\n\nset_option maxRecDepth 8192\nset_option maxHeartbeats 0\n\n"
                     "namespace LtLaw\n\n" + "\n".join(body) + "\n\nend LtLaw\n")
    with open(os.path.join(LEAN, "LtLaw", "Cross.lean"), "w", encoding="utf-8") as fh:
        fh.write(header + "".join("import LtLaw.Cross.%s\n" % f for f in cross_files))
    with open(os.path.join(RESULTS, "cross-faults.md"), "w", encoding="utf-8") as fh:
        fh.write("# Nuorodos į kitus aktus, kurių tikslo nėra\n\nNuoroda atpažinta pagal akto pavadinimą (arba `Nr.`), "
                 "pavadinimas vienareikšmiškai nurodo vieną aktą saugykloje, bet nurodyto straipsnio / dalies / punkto tame akte nėra. "
                 "Tai gali būti ir nuoroda į ankstesnę akto redakciją ar jau pakeistą aktą (pvz. senieji kodeksai) - žr. README.\n\n"
                 + "\n".join(xf_md) + "\n")

    idx_lines = [header, "namespace LtLaw\n",
                 "/-- Amendment records present on `main`: year, then the file stems of\n"
                 "    `pakeitimai/<year>/<stem>.md`, sorted. -/"]
    names = []
    for y, stems in amend_idx.items():
        idx_lines.append("def amend_%d : List String := [%s]" % (y, ", ".join(lean_str(s) for s in stems)))
        names.append("(%d, amend_%d)" % (y, y))
    idx_lines.append("\ndef amendIdx : List (Nat × List String) := [%s]\n" % ", ".join(names))
    idx_lines.append("/-- Records of a year; `[]` for a year without any. -/\n"
                     "def amendList (year : Nat) : List String := (List.lookup year amendIdx).getD []\n")
    idx_lines.append("end LtLaw\n")
    with open(os.path.join(LEAN, "LtLaw", "Index.lean"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(idx_lines))

    # stable name for the Constitution itself
    kons = next(i for i in instruments if i["path"] == "konstitucija/konstitucija.md")
    n_art = len(kons["sections"])
    with open(os.path.join(LEAN, "LtLaw", "Constitution.lean"), "w", encoding="utf-8") as fh:
        fh.write(header + "import LtLaw.Gen.Shard%02d\n\nset_option maxRecDepth 8192\n\nnamespace LtLaw\n\n"
                 "/-- Lietuvos Respublikos Konstitucija (1992-10-25), as on `main`. -/\n"
                 "def konstitucija : Instr := Gen.i%d\n\n"
                 "theorem konstitucija_articles : konstitucija.sections.length = %d := by decide\n"
                 "theorem konstitucija_no_repealed : (konstitucija.sections.filter (·.repealed)).length = %d := by decide\n\n"
                 "end LtLaw\n" % (kons["shard"], kons["n"], n_art, sum(1 for x in kons["sections"] if x["repealed"])))

    os.makedirs(RESULTS, exist_ok=True)
    counts["shards"] = len(shards)
    counts["amendment_records"] = sum(len(v) for v in amend_idx.values())
    with open(os.path.join(RESULTS, "counts.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(counts.items())), fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(RESULTS, "source.json"), "w", encoding="utf-8") as fh:
        json.dump({"repository": SOURCE_URL, "commit": SOURCE_COMMIT, "links_point_at": LINK_REF}, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(LEAN, "LtLaw", "Source.lean"), "w", encoding="utf-8") as fh:
        fh.write(header + "namespace LtLaw\n\n/-- The repository the laws were read from. -/\n"
                 "def sourceRepo : String := %s\n\n"
                 "/-- Its commit (`\"main\"` when generated from a local checkout of unknown commit). -/\n"
                 "def sourceRef : String := %s\n\nend LtLaw\n" % (lean_str(SOURCE_URL), lean_str(LINK_REF)))
    with open(os.path.join(RESULTS, "faults.md"), "w", encoding="utf-8") as fh:
        fh.write("# Rastos nuorodų klaidos\n\nSugeneruota (`tools/generate.py`). Kiekvienas sąrašas čia yra tiksliai tas, "
                 "kurį Lean branduolys įrodo teoremomis `iN_internal` ir `iN_amend`.\n\n"
                 + "\n".join(faults_md) + "\n")
    with open(os.path.join(RESULTS, "duplicates.md"), "w", encoding="utf-8") as fh:
        fh.write("# Pasikartojantys straipsnių numeriai\n\nVykdomasis (ne Lean) patikrinimas.\n\n"
                 + "\n".join(dup_md) + "\n")
    with open(os.path.join(RESULTS, "inferred.md"), "w", encoding="utf-8") as fh:
        fh.write("# Straipsniai, kurių numeris šaltinyje prarastas\n\nAntraštė `straipsnis. Pavadinimas` be numerio; "
                 "numeris išvestas kaip ankstesnis + 1.\n\n" + "\n".join(inferred_md) + "\n")
    # instrument table (maps iN to a file)
    with open(os.path.join(RESULTS, "instruments.tsv"), "w", encoding="utf-8") as fh:
        fh.write("id\tshard\tkind\tsections\tpath\turl\n")
        for ins in instruments:
            fh.write("i%d\t%02d\t%s\t%d\t%s\t%s\n" % (ins["n"], ins["shard"], ins["kind"], len(ins["sections"]),
                                                    ins["path"], law_url(ins["path"])))
    print(json.dumps(dict(sorted(counts.items())), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
