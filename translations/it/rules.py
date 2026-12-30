"""Italian patterns for the recurring texts of the step charts."""
import re

FEET = {"RF": "Dx", "LF": "Sx"}
SIDE = {"R": "dx", "L": "sx"}
PLACE = r"(?:new |New )?(?:LOD|DW|DC|Wall|Centre)(?: against (?:new |New )?LOD| of (?:new |New )?LOD)?|[Aa]gainst (?:new |New )?LOD"
FACE = {"facing": "Fronte", "backing": "Spalle", "pointing": "Piede verso"}


def place(s):
    s = re.sub(r"\bof [Nn]ew LOD", "della nuova LdB", s)
    s = re.sub(r"\b[Aa]gainst [Nn]ew LOD", "contro la nuova LdB", s)
    s = re.sub(r"\b[Aa]gainst LOD", "contro LdB", s)
    s = re.sub(r"\b[Nn]ew Centre", "nuovo Centro", s)
    s = re.sub(r"\b[Nn]ew (?=LOD|Wall)", "nuova ", s)
    for a, b in (("LOD", "LdB"), ("DW", "DP"), ("Wall", "Parete"), ("Centre", "Centro")):
        s = re.sub(rf"\b{a}\b", b, s)
    return s


def facing(s):
    m = re.fullmatch(rf"([Ff]acing|[Bb]acking|[Pp]ointing) ({PLACE})( at a corner)?", s)
    return m and f"{FACE[m[1].lower()]} {place(m[2])}" + (" in un angolo" if m[3] else "")


def footwork(s):
    m = re.fullmatch(r"([HTB]+)(F?)(?: \((RF|LF)\))?", s)
    if not m:
        return None
    out = "".join({"H": "Ta", "T": "Pu", "B": "Pi"}[c] for c in m[1]) + (" piatto" if m[2] else "")
    return out + (f" ({FEET[m[3]]})" if m[3] else "")


def turn(s):
    m = re.fullmatch(r"(Just under |Just over |)(\d/\d)(?: to ([RL]))?(?: between ([\d-]+)| on (\d)| before (\d))?"
                     r"(?: \((Pivot|RF|LF)\))?(?:, then (?:an additional )?(\d/\d)(?: on (\d))? \(Pivot\))?"
                     r"(?:, body turns (less|more))?", s)
    if not m:
        return None
    out = {"": "", "Just under ": "Poco meno di ", "Just over ": "Poco più di "}[m[1]] + m[2]
    if m[3]: out += f" a {SIDE[m[3]]}"
    if m[4]: out += f" tra {m[4]}"
    if m[5]: out += f" su {m[5]}"
    if m[6]: out += f" prima di {m[6]}"
    if m[7]: out += f" ({FEET.get(m[7], 'perno')})"
    if m[8]:
        out += ", poi " + ("un ulteriore " if "additional" in s else "") + m[8] + (f" su {m[9]}" if m[9] else "") + " (perno)"
    if m[10]: out += ", il corpo gira " + ("meno" if m[10] == "less" else "di più")
    return out


def rise(s):
    parts = []
    for p in re.split(r"(?<=\w)[.,] ", s):
        m = re.fullmatch(r"(Com to rise|Rise|Rise slightly|[Ll]ower) e/o (\d)", p)
        if m:
            parts.append({"com to rise": "Inizia a elevarsi", "rise": "Si eleva", "rise slightly": "Si eleva leggermente",
                          "lower": "Si abbassa"}[m[1].lower()] + f" a fine {m[2]}")
        elif p in ("NFR", "Up", "Cont to rise", "Slight rise"):
            parts.append({"NFR": "SEP", "Up": "In elevazione", "Cont to rise": "Continua a elevarsi",
                          "Slight rise": "Leggera elevazione"}[p])
        else:
            return None
    seps = re.findall(r"(?<=\w)[.,] ", s) + [""]
    out = ""
    for p, sep in zip(parts, seps):
        out += (p[0].lower() + p[1:] if out.endswith(", ") and p != "SEP" else p) + sep
    return out


def commence(s):
    m = re.fullmatch(r"Commence in (Closed|Promenade) Position, (.+)", s)
    if not m:
        return None
    pos = {"Closed": "Posizione Chiusa", "Promenade": "Posizione di Promenade"}[m[1]]
    f = re.fullmatch(r"feet (facing .+), body (facing .+)", m[2])
    if f and facing(f[1]) and facing(f[2]):
        return f"Iniziare in {pos}, piedi {facing(f[1])}, corpo {facing(f[2])}"
    return facing(m[2]) and f"Iniziare in {pos}, {facing(m[2])}"


def translate(s):
    if re.fullmatch(PLACE, s):
        out = place(s)
        return out[0].upper() + out[1:]
    m = re.fullmatch(r"(Commenced|Ended) (.+)", s)
    if m and facing(m[2]):
        return {"Commenced": "Inizio", "Ended": "Fine"}[m[1]] + " " + facing(m[2])
    m = re.fullmatch(r"(Facing|Backing) (.+) to (facing|backing) (.+)", s)
    if m and facing(f"{m[1]} {m[2]}") and facing(f"{m[3]} {m[4]}"):
        return f"Da {facing(f'{m[1]} {m[2]}')} a {facing(f'{m[3]} {m[4]}')}"
    m = re.fullmatch(r"See note (\d) above", s)
    if m:
        return f"Vedi nota {m[1]} sopra"
    return facing(s) or footwork(s) or turn(s) or rise(s) or commence(s)
