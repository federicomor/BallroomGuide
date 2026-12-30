"""Compare translated pages with the English ones: python translations/check.py it

Checks lines, table cells, empty cells, numbers, links, feet and directions, and
the alignments and footwork of every step chart cell.
"""
import os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lang = sys.argv[1]
TERMS = {"it": {
    "RF": r"\bDx\b", "LF": r"\bSx\b", "R": r"\bdx\b", "L": r"\bsx\b", "LOD": r"\bLdB\b", "DW": r"\bDP\b", "DC": r"\bDC\b",
    "CBMP": r"\bPMCC\b", "OP": r"\bFp\b", "PP": r"\bPP\b", "CPP": r"\bCPP\b", "NFR": r"\bSEP\b",
    "fac(?:ing|e)": r"\bFronte\b", "backing": r"\bSpalle\b", "Wall": r"\bParete\b", "against": r"\bcontro\b"}}[lang]
errors, cells, links = [], 0, 0
strip = lambda s: re.sub(r"\]\([^)]*\)", "]", s)
nolinks = lambda s: re.sub(r"\[[^\]]*\]\([^)]*\)", "", s)
pages = sorted((ROOT / lang).rglob("*.md"))
for p in pages:
    rel = p.relative_to(ROOT / lang).as_posix()
    a = (ROOT / rel).read_text(encoding="utf-8").split("\n")
    b = p.read_text(encoding="utf-8").split("\n")
    if len(a) != len(b):
        errors.append(f"{rel}: {len(a)} lines / {len(b)}")
        continue
    for n, (x, y) in enumerate(zip(a, b), 1):
        bad = lambda what: errors.append(f"{rel}:{n}: {what}\n    {x.strip()}\n    {y.strip()}")
        cx, cy = x.split("|"), y.split("|")
        if len(cx) != len(cy):
            bad("cells"); continue
        cells += len(cx)
        lx, ly = (re.findall(r"\]\(([^)]*)\)", s) for s in (x, y))
        links += len(ly)
        if [os.path.basename(u) for u in lx] != [os.path.basename(u) for u in ly]:
            bad("links")
        for u in ly:
            if not u.startswith("#") and not (p.parent / u.split("#")[0]).exists():
                bad(f"broken link {u}")
        for c, d in zip(cx, cy):
            if bool(c.strip()) != bool(d.strip()):
                bad("empty cell")
            if sorted(re.findall(r"\d", strip(c))) != sorted(re.findall(r"\d", strip(d))):
                bad("numbers")
            c, d = nolinks(c), nolinks(d)
            if not x.lstrip().startswith("|"):
                continue
            for en, loc in TERMS.items():
                flags = re.I if en in ("fac(?:ing|e)", "backing", "against") else 0
                if len(re.findall(rf"\b{en}\b", c, flags)) != len(re.findall(loc, d, flags)):
                    bad(f"term {en}")
            if re.fullmatch(r"\s*[HTB]+F?\s*", c):
                want = "".join({"H": "Ta", "T": "Pu", "B": "Pi", "F": " piatto"}[k] for k in c.strip())
                if d.strip() != want:
                    bad("footwork")
print(f"{len(pages)} pages, {cells} cells, {links} links, {len(errors)} problems")
print("\n".join(errors))
sys.exit(bool(errors))
