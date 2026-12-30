"""Build the pages of a translated language from the English ones.

    python translations/build.py it standard/waltz standard/technique

Reads translations/<lang>/figures.tsv (figure names), phrases.tsv (sentences)
and rules.py (patterns such as "1/8 between 1-2"). Structure, numbers and links
come from the English page. Nothing is written if any text has no translation.
"""
import importlib.util, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
MISSING = {}


def table(path, keep=False):
    """Read "original<tab>translation" lines. With keep, a line without a tab stays as it is."""
    out = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        src, sep, dst = line.partition("\t")
        if keep and not sep:
            dst = sep = src
        if not sep or not dst or src in out:
            sys.exit(f"{path}:{n}: bad or duplicate line: {line[:80]}")
        out[src] = dst
    return out


class Translator:
    def __init__(self, lang):
        here = ROOT / "translations" / lang
        self.lang = lang
        self.figures, self.phrases = table(here / "figures.tsv", keep=True), table(here / "phrases.tsv")
        spec = importlib.util.spec_from_file_location("rules", here / "rules.py")
        self.rules = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.rules)

    def figure(self, name):
        """Figure name: as in English, or translated with the original in parentheses."""
        new = self.figures.get(name)
        return None if new is None else new if new == name else f"{new} ({name})"

    def text(self, s, where):
        """Translate a text whose links have been replaced by @."""
        core = s.strip()
        if not re.search(r"[A-Za-z]", core.replace("&amp;", "")):
            return s
        pre, post = s[: len(s) - len(s.lstrip())], s[len(s.rstrip()):]
        for pat in (r"(\*\*)(.+)(\*\*)", r"(\*)([^*].*)(\*)", r"(#+ )(.+)()", r"(\d\\?\) )(.+)()",
                    r"(@ )(\*[^*]+\*)()", r"()(.+)(;)"):
            m = re.fullmatch(pat, core)
            if m and core not in self.phrases and "**" not in m[2] and m[2].count("*") % 2 == 0:
                return pre + m[1] + self.text(m[2], where) + m[3] + post
        # Lists of figures: "1-3 @ (at a corner); @ ended in PP"
        if "; " in core and "@" in core and core not in self.phrases:
            return pre + "; ".join(self.text(x, where) for x in core.split("; ")) + post
        m = re.fullmatch(r"([\d-]+ )(@.*)", core)
        if m and core not in self.phrases:
            return pre + m[1] + self.text(m[2], where) + post
        m = re.fullmatch(r"(.+) \((PreBronze|Bronze|Silver|Gold)\)", core)
        if m and m[1] in self.figures:
            return f"{pre}{self.figure(m[1])} ({self.phrases[m[2]]}){post}"
        new = self.phrases.get(core) or self.figure(core) or self.rules.translate(core)
        if new is None:
            MISSING.setdefault(core, where)
            return s
        return pre + new + post

    def piece(self, s, where, src):
        """Translate a text that may contain links."""
        links = [(self.text(a, where), self.target(u, src)) for a, u in LINK.findall(s)]
        out = self.text(LINK.sub("@", s), where)
        if out.count("@") != len(links):
            sys.exit(f"{where}: links lost in {s[:80]}")
        for a, u in links:
            out = out.replace("@", f"[{a}]({u})", 1)
        return out

    def target(self, url, src):
        """Link to the English page while the translated one does not exist."""
        path, _, anchor = url.partition("#")
        if not path:
            return url
        page = os.path.normpath(os.path.join(os.path.dirname(src), path)).replace("\\", "/")
        if page in self.building or (ROOT / self.lang / page).exists() or not (ROOT / page).exists():
            return url
        up = "../" * (src.count("/") + 1)
        return up + page + ("#" + anchor if anchor else "")

    def page(self, src):
        out = []
        for n, line in enumerate((ROOT / src).read_text(encoding="utf-8").split("\n"), 1):
            where = f"{src}:{n}"
            m = re.fullmatch(r'# (.*?)<a id="(\w+)">(.*)</a>', line)
            if m:  # keep the anchor, but out of the way of the name
                out.append(f'# <a id="{m[2]}"></a>' + self.text(m[1] + m[3], where))
            elif line.lstrip().startswith("|"):
                out.append("|".join(self.piece(c, where, src) for c in line.split("|")))
            else:
                out.append(self.piece(line, where, src))
        return "\n".join(out)


def main():
    lang, *names = sys.argv[1:]
    t = Translator(lang)
    pages = []
    for name in names:
        pages += [p for p in [f"{name}.md"] if (ROOT / p).exists()]
        pages += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / name).glob("*.md"))
    t.building = set(pages)
    done = {p: t.page(p) for p in pages}
    if MISSING:
        for s, where in MISSING.items():
            print(f"{where}\t{s}")
        sys.exit(f"{len(MISSING)} texts without translation, nothing written")
    for p, text in done.items():
        dst = ROOT / lang / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
    print(f"{len(done)} pages written to {lang}/")


if __name__ == "__main__":
    main()
