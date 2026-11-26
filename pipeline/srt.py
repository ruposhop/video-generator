"""Writes an .srt subtitle file from a timeline JSON, using the same chunking as the burned-in captions
(at most 4 words, breaking after punctuation), so the file matches what viewers see.

    python -m pipeline.srt studio/src/data/act1.timeline.<voice>.json renders/act1/<brand>-act1-<voice>.srt
    python -m pipeline.srt <act1 timeline> <act2 timeline> … <out.srt>   # multi-act reel: acts back to back

Several timelines are joined in order, each offset by the length of the acts before it (`durationInFrames`),
as the parent composition's <Series> plays them.
"""
import json
import re
import sys

MAX_WORDS = 4
HOLD_S = 0.4  # how long a chunk stays after its last word, as on screen


# Chunking rules, mirrored in studio/src/components/Caption.tsx (keep the two in sync):
# at most MAX_WORDS shown words, a break after punctuation or a pause; a name is never split ("Wall | Street Easy",
# HSBC reel); a chunk never ends on a dangling article, preposition or conjunction ("caída de 36%… en"); a lone
# sentence-final word joins the sentence it ends ("gana." had joined the next act's "Nuestra visión…").
GAP_S = 0.67
ENDS = r"[.,;:?!»”…]$"
SENTENCE_END = r"[.?!…][»”]?$"
FUNCTION_WORDS = {"a", "al", "de", "del", "el", "en", "la", "las", "los", "lo", "un", "una", "unos", "unas", "y", "o",
                  "e", "que", "con", "por", "para", "sin", "sobre", "entre", "desde", "como", "si", "tu", "tus", "su",
                  "sus", "mi", "se", "le", "no", "hasta", "hacia",
                  "ni", "cerca", "todo", "toda", "tan", "mismo", "te", "me", "frente", "más",
                  "dos", "tres", "cuatro", "cinco", "doce", "otro", "otra", "ese", "esa", "esos", "esas", "este", "esta", "estos", "estas", "nuestro", "nuestra", "nuestros", "nuestras", "ya"}  # possessives ride with their noun: "Qualcomm y nuestro | favorito" (semana2); demonstratives ride with their noun: "contrastar ese | plan" (Oracle); small spelled numbers ride with their noun: "mirar | tres cosas" (Lula part 2); "no": "Pero el vínculo no | es automático" (Brent); "ni", "cerca", "toda": chips reel; "tan", "mismo", "te", "frente", "más": Lula reel
NAMES = {("wall", "street"), ("street", "easy"), ("trading", "room"), ("washington", "post"), ("new", "york"),
         ("york", "times"), ("casa", "blanca"), ("estados", "unidos"), ("inteligencia", "artificial"),
         ("são", "paulo"), ("banco", "central"), ("flávio", "bolsonaro"), ("cuentas", "públicas"),
         ("itaú", "unibanco"), ("mercado", "libre"), ("mercado", "pago"), ("ahorro", "invertido"), ("hay", "que"), ("ajustes", "contables"), ("ritmo", "previsto"), ("buena", "fama"), ("dar", "frutos"), ("iphone", "18pro"), ("john", "ternus"), ("la", "bolsa"), ("diez", "elecciones"), ("medio", "término"), ("morgan", "stanley"), ("goldman", "sachs"), ("sk", "hynix"), ("habían", "sumado"), ("el", "covid"), ("oportunidad", "generacional")}  # midterms: "para que la | bolsa", "hubo diez | elecciones"
# A date is a name too: "4 | de octubre" never splits (Lula reel).
UNITS = {"días", "años", "meses", "semanas", "veces", "puntos"}
MONTHS = {"enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
          "diciembre"}
# Longer names glue only as a whole, so "de" alone never glues to "petróleo" (Brent reel).
NAME_RUNS = [("reserva", "estratégica", "de", "petróleo"), ("centros", "de", "datos"), ("bolsa", "de", "são", "paulo"), ("banco", "do", "brasil"), ("empresa", "por", "empresa"), ("volumen", "de", "operaciones"),
             ("a", "través", "de"), ("investigación", "y", "desarrollo"), ("salir", "a", "bolsa"),
             ("caja", "e", "inversiones"), ("sala", "de", "trading"), ("flujo", "de", "caja", "libre"),
             ("riesgo", "de", "seguridad"), ("el", "año", "que", "viene"),
             ("fabricantes", "de", "chips"), ("van", "a", "caer"), ("casi", "todos", "los", "trimestres"), ("pero", "no", "con", "lo", "segundo"), ("y", "el", "informe", "de", "empleo"), ("cámara", "de", "representantes"), ("salió", "muy", "mal"), ("dejar", "de", "subir"), ("volvió", "a", "subir"), ("ronda", "el", "70"), ("va", "a", "rendir"), ("apuestas", "a", "la", "baja"), ("apuesta", "a", "la", "baja"), ("una", "de", "cada", "cinco"), ("volver", "a", "comprar"), ("subió", "casi", "5"), ("cayó", "casi", "7"), ("datos", "con", "luz"), ("70", "u", "80"), ("es", "muy", "alta"), ("del", "trabajo", "feo"), ("salió", "a", "bolsa"), ("subió", "su", "pronóstico"), ("que", "las", "de", "entonces"), ("miles", "de", "millones"), ("último", "trimestre"), ("todavía", "más"), ("le", "generó"), ("al", "menos", "de", "corto", "plazo"), ("y", "aun", "con", "esta", "caída"), ("antes", "de", "terminar"), ("al", "cierre", "de", "octubre"), ("fin", "de", "junio"), ("estrecho", "de", "ormuz"), ("la", "fed", "en", "diciembre")]  # fondos: act critics' breaks; nasdaq: "salió | a bolsa."; patron: "más de 13% antes | de terminar", "al cierre | de octubre"


def _core(t: str) -> str:
    return re.sub(r"[^\w]", "", t.lower())


def _n(w: dict) -> int:
    # a {display|spoken} token like "100.000 millones de dólares" shows 4 words; a time's "p. m." counts with it (fed28)
    return len(re.sub(r"\s([ap])\.\s?m\.", r"\1m", w["text"]).split())


def _size(c: list[dict]) -> int:
    return sum(_n(w) for w in c)


def _glued(words: list[dict], j: int) -> bool:
    """Whether words j and j + 1 belong to one name."""
    if j < 0 or j + 1 >= len(words):
        return False
    a, b = _core(words[j]["text"]), _core(words[j + 1]["text"])
    if (a, b) in NAMES:
        return True
    # a figure rides with its unit: "150 | días" split a number from its noun (gigantes reel)
    if re.fullmatch(r"\d[\d.,]*", a) and b in UNITS:
        return True
    # "casi" rides with its figure: "se desplomó casi | 30%." read as "almost collapsed" (semana2 reel)
    if a == "casi" and re.match(r"\d", b):
        return True
    if re.fullmatch(r"\d{1,2}", a) and b == "de" and j + 2 < len(words) and _core(words[j + 2]["text"]) in MONTHS:
        return True
    if a == "de" and b in MONTHS and j >= 1 and re.fullmatch(r"\d{1,2}", _core(words[j - 1]["text"])):
        return True
    for run in NAME_RUNS:
        for k in range(len(run) - 1):
            if run[k] == a and run[k + 1] == b and all(
                    0 <= j - k + m < len(words) and _core(words[j - k + m]["text"]) == x for m, x in enumerate(run)):
                return True
    return False


def _name_size(words: list[dict], i: int) -> int:
    j = i
    while j + 1 < len(words) and _glued(words, j):
        j += 1
    return sum(_n(w) for w in words[i:j + 1])


def _function_run(c: list[dict]) -> int:
    n = 0
    for w in reversed(c):
        if _core(w["text"]) not in FUNCTION_WORDS or re.search(ENDS, w["text"]):
            break
        n += 1
    return n


def chunks(words: list[dict]) -> list[list[dict]]:
    out, cur = [], []
    for i, w in enumerate(words):
        gap = i > 0 and w["start"] - words[i - 1]["end"] > GAP_S
        inside_name = _glued(words, i - 1)
        if cur and not inside_name and (gap or _size(cur) + _name_size(words, i) > MAX_WORDS):
            # Carry the trailing run of function words into the next chunk when it fits there and leaves a word behind
            # (the HSBC script went from 29 dangling chunks to 3).
            run = _function_run(cur)
            # never carry part of a name away from the rest of it ("a través | de sus plataformas", Lula part 2)
            while run > 0 and _glued(cur, len(cur) - run - 1):
                run -= 1
            carry = []
            if not gap and run and len(cur) > run and run + _name_size(words, i) <= MAX_WORDS:
                cur, carry = cur[:-run], cur[-run:]
            out.append(cur)
            cur = carry
        cur.append(w)
        if re.search(ENDS, w["text"]) and not _glued(words, i):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return rebalance(merge_singles(out))


SHORT_S = 0.6


def rebalance(cs: list[list[dict]]) -> list[list[dict]]:
    """A two-word cue on screen under SHORT_S takes the previous cue's last word ("La mejora tiene | que llegar | en los
    plazos" held "que llegar" 0,40 s; now "La mejora | tiene que llegar", Oracle reel), when that cue keeps 2+ words, doesn't
    end a phrase or a name there and wouldn't end on a function word. Keep in sync with Caption.tsx."""
    for k in range(1, len(cs)):
        a, b = cs[k - 1], cs[k]
        if _size(b) != 2 or len(a) < 3 or _size(b) + 1 > MAX_WORDS:
            continue
        until = cs[k + 1][0]["start"] if k + 1 < len(cs) else b[-1]["end"]
        # compared in rounded 30 fps frames, as Caption.tsx sees them (parity on a 0,59 s cue)
        js_round = lambda x: int(x * 30 + 0.5)  # Math.round, not Python's half-to-even
        if js_round(until) - js_round(b[0]["start"]) >= round(SHORT_S * 30) or b[0]["start"] - a[-1]["end"] > GAP_S:
            continue
        # never split a number from its noun ("unos 20 | clientes")
        if re.search(ENDS, a[-1]["text"]) or _glued(a, len(a) - 2) or _core(a[-2]["text"]) in FUNCTION_WORDS or re.search(r"\d", a[-2]["text"]):
            continue
        cs[k - 1], cs[k] = a[:-1], [a[-1], *b]
    return cs


def merge_singles(cs: list[list[dict]]) -> list[list[dict]]:
    """A lone non-number word joins a neighbour: the sentence it ends if it ends one, else the chunk it starts."""
    out: list[list[dict]] = []
    close = lambda a, b: b["start"] - a["end"] <= GAP_S
    i = 0
    while i < len(cs):
        c = cs[i]
        if len(c) == 1 and _n(c[0]) == 1 and not re.search(r"\d", c[0]["text"]):
            # a join never makes a fifth word ("y cuánto financiamiento adicional necesita.", Anthropic reel); a word that
            # can't join takes the previous chunk's tail below
            to_prev = (bool(out) and _size(out[-1]) < MAX_WORDS and close(out[-1][-1], c[0]) and not re.search(SENTENCE_END, out[-1][-1]["text"])
                       and not re.search(r"[:;]$", out[-1][-1]["text"]))
            # never across a sentence end: "dos." had joined "¿Qué significa…" (Brent reel)
            to_next = (i + 1 < len(cs) and _size(cs[i + 1]) < MAX_WORDS and close(c[0], cs[i + 1][0]) and not re.search(SENTENCE_END, c[0]["text"])
                       and not re.search(r"[:;]$", c[0]["text"]))  # a clause end stays with its clause ("giro propio:", Lula part 2)
            if re.search(SENTENCE_END, c[0]["text"]) and to_prev:
                out[-1].append(c[0])
                i += 1
                continue
            if to_next:
                cs[i + 1] = [c[0], *cs[i + 1]]
                i += 1
                continue
            if to_prev:
                out[-1].append(c[0])
                i += 1
                continue
            # A sentence's last word left alone behind a full chunk ("después, uno de los otros | dos.") takes the
            # chunk's tail with it instead ("después, uno | de los otros dos."), never ending the first on a function word.
            # also a clause's last word before a colon or semicolon ("Y falta una última | distinción:", Lula part 2) or a
            # comma ("Para entender | cómo piensa pagarlos,", Anthropic reel)
            if (re.search(SENTENCE_END, c[0]["text"]) or re.search(r"[:;,]$", c[0]["text"])) and out and close(out[-1][-1], c[0]) and not re.search(SENTENCE_END, out[-1][-1]["text"]):
                prev = out[-1]
                # a full chunk gives one word when its second-to-last isn't a function word, so both cues keep 2+ words
                # ("que está | invirtiendo todavía más." flashed "que está" for 0,35 s; now "que está invirtiendo |
                # todavía más.", Oracle reel)
                move = 1 if _size(prev) >= MAX_WORDS and len(prev) >= 3 and _core(prev[-2]["text"]) not in FUNCTION_WORDS else 2
                while len(prev) - move > 1 and _core(prev[len(prev) - move - 1]["text"]) in FUNCTION_WORDS:
                    move += 1
                tail = prev[-move:]
                # taking the tail would leave one word flashing alone ("y | de todo el año.", "a | las grandes empresas
                # estadounidenses.", fed28 reel): the whole chunk takes the last word instead, as a fifth word
                if (_size(prev[:-move]) == 1 and _size(prev) + 1 <= MAX_WORDS + 1
                        and not any(re.search(ENDS, w["text"]) for w in prev)):
                    prev.append(c[0])
                    i += 1
                    continue
                if (len(prev) - move >= 1 and _size(tail) + 1 <= MAX_WORDS and not any(re.search(ENDS, w["text"]) for w in tail)
                        and not _glued(prev, len(prev) - move - 1)):
                    out[-1] = prev[:-move]
                    out.append([*tail, c[0]])
                    i += 1
                    continue
            # last resort: a lone word that can join nothing else rides with the next chunk even as a fifth word, rather
            # than flash alone or cross a clause end ("equipos y centros de datos,", "pagas por lo que usas.", Anthropic reel)
            if (i + 1 < len(cs) and _size(cs[i + 1]) <= MAX_WORDS and close(c[0], cs[i + 1][0])
                    and not re.search(SENTENCE_END, c[0]["text"]) and not re.search(r"[:;,]$", c[0]["text"])):
                cs[i + 1] = [c[0], *cs[i + 1]]
                i += 1
                continue
        out.append(c)
        i += 1
    return out


def stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(timeline: dict) -> str:
    ws = timeline["words"]
    cs = [c for a, b in timeline.get("acts") or [(0, len(ws))] for c in chunks(ws[a:b])]
    blocks = []
    for n, c in enumerate(cs, 1):
        start = c[0]["start"]
        end = c[-1]["end"] + HOLD_S
        if n < len(cs):
            end = min(end, cs[n][0]["start"] - 0.01)
        blocks.append(f"{n}\n{stamp(start)} --> {stamp(end)}\n{' '.join(w['text'] for w in c)}\n")
    return "\n".join(blocks)


def join(timelines: list[dict]) -> dict:
    """Acts back to back on one clock, as a <Series> plays them. `acts` keeps each act's word range, so cues are
    chunked per act exactly as each act's burned-in captions are (a cue once ran across acts 4 and 5, Brent reel)."""
    words, acts, offset = [], [], 0.0
    for tl in timelines:
        start = len(words)
        words += [{**w, "start": w["start"] + offset, "end": w["end"] + offset} for w in tl["words"]]
        acts.append((start, len(words)))
        offset += tl["durationInFrames"] / tl["fps"]
    return {"words": words, "acts": acts}


if __name__ == "__main__":
    # "srt --help" once wrote an empty file named "--help" (chips reel): usage first, and the output must be an .srt
    if len(sys.argv) < 3 or not sys.argv[-1].endswith(".srt"):
        sys.exit("usage: python -m pipeline.srt <act1 timeline.json> [... <actN timeline.json>] <out>.srt")
    *srcs, out = sys.argv[1:]
    tls = [json.loads(open(p, encoding="utf-8").read()) for p in srcs]
    open(out, "w", encoding="utf-8").write(to_srt(tls[0] if len(tls) == 1 else join(tls)))
    print("written", out)
