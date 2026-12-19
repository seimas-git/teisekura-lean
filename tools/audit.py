#!/usr/bin/env python3
"""Audit the parser's parts/points against numbering regularity.

A law's parts are numbered 1,2,3,... and the points inside a part 1,2,3,...
A wrapped line that begins with "2." or a table row that begins with "1)" breaks
that regularity, so irregularities point at parser mistakes.  Prints statistics
and examples; used to decide what the parser can be trusted with.

Usage: python3 tools/audit.py [PATH-TO-CHECKOUT] [--examples N]   (default source: see generate.py)
"""
import os, random, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import generate as g

def walk():
    for d, kind in g.SOURCES:
        for dp, _, fns in os.walk(os.path.join(g.ROOT, d)):
            for fn in sorted(fns):
                if fn.endswith(".md"):
                    yield g.parse(os.path.join(dp, fn), kind)

def regular(n, base):
    """Is label n the successor of `base`, or a flattened superscript of it (1^1 -> 11)?"""
    return n == base + 1 or (str(n).startswith(str(base)) and n > base and base > 0) or (base == 0 and n == 1)

def issues(sec):
    """Return (kind, text) irregularities: 'restart' (label <= base), 'skip' (jumps ahead)."""
    out, pbase, qbase = [], 0, 0
    last_p = last_q = 0
    for x in sec["subs"]:
        k, v = x.split(":", 1)
        if k not in ("d", "p"):
            continue
        n = int(v)
        if k == "d":
            if regular(n, pbase):
                if n == pbase + 1: pbase = n
            else:
                out.append(("restart" if n <= pbase else "skip", "part %s after %s" % (v, pbase)))
                pbase = n
            qbase = 0
        else:
            if regular(n, qbase):
                if n == qbase + 1: qbase = n
            else:
                out.append(("restart" if n <= qbase else "skip", "point %s after %s (part %d)" % (v, qbase, pbase)))
                qbase = n
    return out

def main():
    ex = 12
    args = [a for a in sys.argv[1:]]
    if "--examples" in args:
        i = args.index("--examples"); ex = int(args[i + 1]); del args[i:i + 2]
    tot = bad = parts = pts = 0
    from collections import Counter
    kinds = Counter()
    bad_list = []
    for ins in walk():
        for s in ins["sections"]:
            iss = issues(s)
            tot += 1
            parts += sum(1 for x in s["subs"] if x.startswith("d:"))
            pts += sum(1 for x in s["subs"] if x.startswith("p:"))
            if iss:
                bad += 1
                kinds[iss[0][0]] += 1
                bad_list.append((ins["path"], s["ctx"], s["label"], iss[:3]))
    print("articles %d  with irregular numbering %d (%.1f%%)  parts %d  points %d" % (tot, bad, 100 * bad / tot, parts, pts))
    print("first irregularity:", dict(kinds))
    random.seed(1)
    for p, c, l, iss in random.sample(bad_list, min(ex, len(bad_list))):
        print(" ", os.path.basename(p)[:55], "%s:%s" % (c, l), "; ".join(t for _, t in iss))

if __name__ == "__main__":
    main()
