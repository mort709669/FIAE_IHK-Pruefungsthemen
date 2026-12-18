"""Bausteine und Diagramme für das Kartenset cards_v2 (handyoptimiert, 340 px breit).

Jeder Baustein (ablauf, kreis, schichten, spalten, ...) zeichnet aus einfachen Listen ein
Inline-SVG. Erlaubt sind nur currentColor und halbtransparente Füllungen (Hell- und Dunkelmodus).
Farbkürzel: "" grau, b blau, g grün, o orange, r rot, p lila. "\n" erzwingt einen Umbruch,
"~" erlaubt eine Trennung im Wort, `P = U × I` in Backticks wird als Formel gesetzt.
"""
import re
from html import escape
from math import cos, pi, sin

BLUE = "#0a84ff"
RED = "#ff3b30"
FILL = "rgba(127,127,127,0.12)"
W = 340
FORMELZEICHEN = re.compile(r"(?<![A-Za-zÄÖÜäöüß])(FAZ|FEZ|SAZ|SEZ|GP|FP|[DPUIEt])(?![A-Za-zÄÖÜäöüß])")
MARKE = "\ue001"  # unsichtbares Zeichen vor Wörtern, die in der Lösung farbig erscheinen
FARBE = {
    "": ("rgba(127,127,127,0.14)", "currentColor"),
    "b": ("rgba(10,132,255,0.20)", BLUE),
    "g": ("rgba(52,199,89,0.22)", "#34c759"),
    "o": ("rgba(255,149,0,0.22)", "#ff9500"),
    "r": ("rgba(255,59,48,0.18)", RED),
    "p": ("rgba(175,82,222,0.20)", "#af52de"),
}


# ---------------------------------------------------------------- Grundfunktionen
def _wrap(width: float, height: float, body: str, uid: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'style="width:100%;max-width:{width:.0f}px;height:auto;display:block;margin:8px auto" '
        f'font-size="14" fill="currentColor" stroke="none" role="img">'
        f'<defs><marker id="arrow-{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" '
        f'markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>{body}</svg>'
    )


def _text(x, y, s, anchor="middle", size=None, weight=None, opacity=None):
    attrs = f'x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"'
    if size:
        attrs += f' font-size="{size}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    if opacity:
        attrs += f' opacity="{opacity}"'
    return f"<text {attrs}>{_formeln(escape(str(s)))}</text>"


def _formeln(s: str) -> str:
    """Setzt `Formel` in der Formelschrift (style.css, .formel), Formelzeichen kursiv."""
    if s.count("`") % 2:
        raise ValueError(f"Formel ohne Ende oder umgebrochen: {s}")
    return re.sub("`([^`]+)`", lambda m: '<tspan class="formel">'
                  + FORMELZEICHEN.sub(r'<tspan font-style="italic">\1</tspan>', m[1]) + "</tspan>", s)


def _rect(x, y, w, h, stroke="currentColor", width=1.5, fill=FILL, rx=6):
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'
    )


def _line(x1, y1, x2, y2, stroke="currentColor", width=1.5):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>'


def _tw(s: str, size: float, bold: bool = False) -> float:
    """Geschätzte Textbreite (reicht für Umbruch und Zentrierung)."""
    total = 0.0
    for c in s.replace(MARKE, "").replace("`", ""):
        if c in "iljI.,:;!|'()[]·":
            total += 0.31
        elif c in "ftr- /\"":
            total += 0.38
        elif c in "mwMW%@→←↔⇒":
            total += 0.90
        elif c.isupper():
            total += 0.69
        else:
            total += 0.57
    return total * size * (1.06 if bold else 1)


def _zeilen(s: str, breite: float, size: float, bold: bool = False) -> list[str]:
    """Bricht Text um; "~" markiert eine Trennstelle in langen Wörtern."""
    out = []
    for teil in str(s).split("\n"):
        cur = ""
        for wort in teil.split(" "):
            ganz = wort.replace("~", "")
            neu = f"{cur} {ganz}" if cur else ganz
            if _tw(neu, size, bold) <= breite:
                cur = neu
                continue
            if cur:
                out.append(cur)
                cur = ""
            for silbe in wort.split("~") if _tw(ganz, size, bold) > breite else [ganz]:
                if cur and _tw(cur + silbe + "-", size, bold) > breite:
                    out.append(cur if cur.endswith("-") else cur + "-")
                    cur = ""
                cur += silbe
        out.append(cur)
    return out


def _absatz(x, y, zeilen, size, anchor="middle", bold=False, opacity=None) -> str:
    """Mehrere Textzeilen; y ist die Oberkante."""
    lh = size * 1.28
    return "".join(_text(x, y + size * 0.95 + i * lh, z, anchor, size, 700 if bold else None, opacity)
                   for i, z in enumerate(zeilen))


def _hoehe(zeilen, size) -> float:
    return len(zeilen) * size * 1.28


def _kasten(x, y, w, titel, sub="", farbe="", size=15, h=None, rx=8, pad=9, anchor="middle"):
    """Kasten mit fettem Titel und optionaler Unterzeile. Gibt (svg, höhe) zurück."""
    t = _zeilen(titel, w - 2 * pad, size, True) if titel else []
    s = _zeilen(sub, w - 2 * pad, size - 1.5) if sub else []
    inhalt = _hoehe(t, size) + _hoehe(s, size - 1.5)
    hh = h or inhalt + 2 * pad
    fill, stroke = FARBE[farbe]
    top = y + (hh - inhalt) / 2
    tx = x + w / 2 if anchor == "middle" else x + pad + 2
    body = _rect(x, y, w, hh, stroke=stroke, fill=fill, rx=rx)
    body += _absatz(tx, top, t, size, anchor, True)
    body += _absatz(tx, top + _hoehe(t, size), s, size - 1.5, anchor)
    return body, hh


def _pfeil(x1, y1, x2, y2, uid, stroke="currentColor", width=1.8, dash=False) -> str:
    d = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
            f'stroke-width="{width}"{d} marker-end="url(#arrow-{uid})"/>')


def _split(s: str) -> tuple[str, str, str]:
    """"Titel|Unterzeile|farbe" -> drei Teile."""
    t = (s.split("|") + ["", ""])[:3]
    return t[0], t[1], t[2]


# ---------------------------------------------------------------- Bausteine
def ablauf(uid, *schritte, w=W, size=15, nr=False) -> str:
    """Senkrechter Ablauf: Kästen mit Pfeilen. Schritt = "Titel|Unterzeile|farbe"."""
    body, y = "", 4.0
    for i, s in enumerate(schritte):
        t, sub, f = _split(s)
        if i:
            body += _pfeil(w / 2, y, w / 2, y + 17, uid)
            y += 19
        b, h = _kasten(4, y, w - 8, f"{i + 1}. {t}" if nr else t, sub, f, size)
        body += b
        y += h
    return _wrap(w, y + 4, body, uid)


def kette(uid, *glieder, w=360, size=14) -> str:
    """Waagerechte Kette aus 2 bis 4 Kästen mit Pfeilen."""
    n, gap = len(glieder), 20
    bw = (w - 4 - gap * (n - 1)) / n
    h = max(_kasten(0, 0, bw, *_split(g), size=size, pad=6)[1] for g in glieder)
    body = ""
    for i, g in enumerate(glieder):
        x = 2 + i * (bw + gap)
        body += _kasten(x, 4, bw, *_split(g), size=size, h=h, pad=6)[0]
        if i:
            body += _pfeil(x - gap + 2, 4 + h / 2, x - 2, 4 + h / 2, uid)
    return _wrap(w, h + 8, body, uid)


def kreis(uid, mitte, *punkte, w=W, size=14, bw=118) -> str:
    """Kreislauf im Uhrzeigersinn, Start oben."""
    n = len(punkte)
    r = 100 if n <= 4 else 118
    hs = [_kasten(0, 0, bw, *_split(p), size=size, pad=6)[1] for p in punkte]
    rx, cx = min(r, (w - bw) / 2 - 2), w / 2
    cy = r + max(hs) / 2 + 4
    body = f'<ellipse cx="{cx}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{r}" fill="none" stroke="currentColor" stroke-width="1.8" opacity="0.6"/>'
    for i in range(n):
        a = 2 * pi * (i + 0.5) / n - pi / 2
        x, y = cx + rx * cos(a), cy + r * sin(a)
        grad = 180 / pi * (a + pi / 2)
        body += f'<path d="M-6,-6 L7,0 L-6,6 z" transform="translate({x:.1f},{y:.1f}) rotate({grad:.0f})"/>'
    if mitte:
        z = _zeilen(mitte, 2 * rx - 60, size, True)
        body += _absatz(cx, cy - _hoehe(z, size) / 2, z, size, bold=True)
    for i, p in enumerate(punkte):
        a = 2 * pi * i / n - pi / 2
        x, y = cx + rx * cos(a) - bw / 2, cy + r * sin(a) - hs[i] / 2
        t, s, f = _split(p)
        body += _rect(x, y, bw, hs[i], stroke="none", fill="var(--bg, transparent)", rx=8)
        body += _kasten(x, y, bw, t, s, f, size, h=hs[i], pad=6)[0]
    return _wrap(w, 2 * cy, body, uid)


def schichten(uid, breiten, *zeilen, kopf=None, w=W, size=14) -> str:
    """Gestapelte Zeilen. Zeile = "Spalte|Spalte|...|farbe"; breiten = Anteile der Spalten."""
    ges = sum(breiten)
    ws = [(w - 8) * b / ges for b in breiten]
    body, y = "", 4.0
    if kopf:
        x = 4
        for sp, bw in zip(kopf.split("|"), ws):
            body += _text(x + bw / 2, y + 12, sp, size=13, weight=700, opacity="0.7")
            x += bw
        y += 20
    for z in zeilen:
        *sp, f = z.split("|")
        ls = [_zeilen(s, bw - 12, size, i == 0) for i, (s, bw) in enumerate(zip(sp, ws))]
        h = max(_hoehe(v, size) for v in ls) + 13
        fill, stroke = FARBE[f]
        body += _rect(4, y, w - 8, h, stroke=stroke, fill=fill, rx=5, width=1.3)
        x = 4
        for i, (v, bw) in enumerate(zip(ls, ws)):
            if i:
                body += _line(x, y, x, y + h, stroke, 1)
            body += _absatz(x + bw / 2, y + (h - _hoehe(v, size)) / 2, v, size, bold=i == 0)
            x += bw
        y += h + 4
    return _wrap(w, y + 2, body, uid)


def spalten(uid, *spalte, w=W, size=14) -> str:
    """Vergleich nebeneinander. Spalte = "Titel|Punkt|Punkt|...|farbe"."""
    n, gap = len(spalte), 8
    bw = (w - 4 - gap * (n - 1)) / n
    teile, maxh = [], 0.0
    for s in spalte:
        t, *pkt, f = s.split("|")
        kopf = _zeilen(t, bw - 12, size + 1, True)
        zl = [_zeilen(p, bw - 16, size - 0.5) for p in pkt]
        teile.append((kopf, zl, f))
    kh = max(_hoehe(k, size + 1) for k, _, _ in teile) + 12
    maxh = max(sum(_hoehe(z, size - 0.5) + 7 for z in zl) for _, zl, _ in teile) + 10
    body = ""
    for i, (kopf, zl, f) in enumerate(teile):
        x = 2 + i * (bw + gap)
        fill, stroke = FARBE[f]
        body += _rect(x, 4, bw, kh + maxh, stroke=stroke, fill="rgba(127,127,127,0.06)", rx=8)
        body += _rect(x, 4, bw, kh, stroke=stroke, fill=fill, rx=8)
        body += _absatz(x + bw / 2, 4 + (kh - _hoehe(kopf, size + 1)) / 2, kopf, size + 1, bold=True)
        y = 4 + kh + 8
        for z in zl:
            body += _absatz(x + bw / 2, y, z, size - 0.5)
            y += _hoehe(z, size - 0.5) + 7
    return _wrap(w, kh + maxh + 8, body, uid)


def baum(uid, wurzel, *aeste, w=W, size=15) -> str:
    """Senkrechter Baum. Ast = "Titel|farbe" oder ("Titel|farbe", "Blatt", "Blatt", ...)."""
    def tf(s):
        a = s.split("|")
        return a[0], a[1] if len(a) > 1 else ""
    t, f = tf(wurzel)
    body, h = _kasten(4, 4, w - 8, t, "", f or "b", size)
    y, x0 = 4 + h + 10, 18
    oben, letzte = 4 + h, 4 + h
    for ast in aeste:
        name, blaetter = (ast, ()) if isinstance(ast, str) else (ast[0], ast[1:])
        t, f = tf(name)
        b, h = _kasten(38, y, w - 42, t, "", f, size, pad=6, anchor="start")
        body += b + _line(x0, y + h / 2, 38, y + h / 2)
        letzte = y + h / 2
        y += h + 5
        for bl in blaetter:
            z = _zeilen("• " + bl, w - 70, size - 1)
            body += _absatz(52, y, z, size - 1, "start")
            y += _hoehe(z, size - 1) + 3
        y += 6
    body += _line(x0, oben, x0, letzte)
    return _wrap(w, y, body, uid)


def matrix(uid, oben, links, *zellen, w=W, size=14, lw=74, farben="") -> str:
    """Raster mit Spalten- und Zeilenköpfen. oben/links = "A|B", Zelle = "Titel|Unterzeile"."""
    ko, kl = oben.split("|"), links.split("|")
    cw = (w - lw - 4) / len(ko)
    kz = [_zeilen(k, cw - 8, 13.5, True) for k in ko]
    kh = max(_hoehe(z, 13.5) for z in kz) + 6
    body = "".join(_absatz(lw + cw * (i + 0.5), 2, z, 13.5, bold=True) for i, z in enumerate(kz))
    y, k = kh, 0
    for zl in kl:
        reihe = [_split(c) for c in zellen[k:k + len(ko)]]
        h = max(_kasten(0, 0, cw - 4, t, s, "", size, pad=6)[1] for t, s, _ in reihe)
        lz = _zeilen(zl, lw - 6, 13.5, True)
        h = max(h, _hoehe(lz, 13.5) + 8, 44)
        body += _absatz(lw / 2, y + (h - _hoehe(lz, 13.5)) / 2, lz, 13.5, bold=True)
        for i, (t, s, _) in enumerate(reihe):
            f = farben[k + i] if k + i < len(farben) else ""
            body += _kasten(lw + cw * i + 2, y, cw - 4, t, s, f.strip(), size, h=h, pad=6)[0]
        y += h + 4
        k += len(ko)
    return _wrap(w, y, body, uid)


def pyramide(uid, *stufen, w=W, size=14, hh=46) -> str:
    """Pyramide, erste Stufe ist die Spitze. Stufe = "Text|farbe"."""
    n, body = len(stufen), ""
    spitze = 70
    for i, s in enumerate(stufen):
        t, f = (s.split("|") + [""])[:2]
        y = 4 + i * (hh + 3)
        a = spitze + (w - 8 - spitze) * i / n
        b = spitze + (w - 8 - spitze) * (i + 1) / n
        fill, stroke = FARBE[f]
        body += (f'<polygon points="{w / 2 - a / 2:.1f},{y} {w / 2 + a / 2:.1f},{y} {w / 2 + b / 2:.1f},{y + hh} '
                 f'{w / 2 - b / 2:.1f},{y + hh}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        z = _zeilen(t, (a + b) / 2 - 8, size, True)
        body += _absatz(w / 2, y + (hh - _hoehe(z, size)) / 2, z, size, bold=True)
    return _wrap(w, 4 + n * (hh + 3) + 2, body, uid)


def sequenz(uid, teilnehmer, *nachrichten, w=W, size=13.5) -> str:
    """Nachrichten zwischen Teilnehmern. Nachricht = "von>nach|Text"; "von-->nach" gestrichelt."""
    namen = teilnehmer.split("|")
    n = len(namen)
    bw = min(120, (w - 8) / n - 8)
    xs = [4 + (w - 8) * (i + 0.5) / n for i in range(n)]
    if n == 2:
        xs = [4 + bw / 2, w - 4 - bw / 2]
    hk = max(_kasten(0, 0, bw, t, "", "b", 14, pad=6)[1] for t in namen)
    body = "".join(_kasten(x - bw / 2, 4, bw, t, "", "b", 14, h=hk, pad=6)[0] for x, t in zip(xs, namen))
    y = 4 + hk + 8
    linien = y - 8
    for m in nachrichten:
        weg, text = m.split("|")
        dash = "--" in weg
        a, b = (int(v) - 1 for v in weg.replace("-", "").split(">"))
        if a == b:
            z = _zeilen(text, w - 24, size)
            body += _kasten(8, y + 2, w - 16, "", text, "", size + 1.5, pad=5)[0]
            y += _hoehe(z, size) + 18
            continue
        z = _zeilen(text, abs(xs[a] - xs[b]) - 14, size)
        body += _absatz((xs[a] + xs[b]) / 2, y, z, size)
        y += _hoehe(z, size) + 5
        body += _pfeil(xs[a], y, xs[b] + (3 if b < a else -3), y, uid, BLUE if not dash else "currentColor", 2, dash)
        y += 10
    body = "".join(f'<line x1="{x:.1f}" y1="{linien:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="currentColor" '
                   f'stroke-width="1.2" stroke-dasharray="3 4" opacity="0.5"/>' for x in xs) + body
    return _wrap(w, y + 4, body, uid)


def balken(uid, *werte, w=W, size=14, einheit="", maxwert=None) -> str:
    """Waagerechte Balken. Wert = "Name|Zahl|Beschriftung|farbe"."""
    body, y = "", 4.0
    teile = [(v.split("|") + ["", ""])[:4] for v in werte]
    mx = maxwert or max(float(z) for _, z, _, _ in teile)
    for name, zahl, text, f in teile:
        fill, stroke = FARBE[f or "b"]
        text = text or f"{zahl}{einheit}"
        body += _text(4, y + 13, name, "start", size, 700)
        body += _text(w - 4, y + 13, text, "end", size)
        body += _rect(4, y + 19, max(3, (w - 8) * float(zahl) / mx), 14, stroke=stroke, fill=fill, rx=3, width=1.2)
        y += 43
    return _wrap(w, y, body, uid)


def zeitstrahl(uid, *punkte, w=W, size=14.5, lw=92) -> str:
    """Senkrechter Zeitstrahl. Punkt = "Zeit|Text|farbe"."""
    body, y, erste, letzte = "", 6.0, None, 0.0
    for p in punkte:
        zeit, text, f = _split(p)
        zl, tl = _zeilen(zeit, lw - 12, 13.5, True), _zeilen(text, w - lw - 26, size)
        h = max(_hoehe(zl, 13.5), _hoehe(tl, size))
        m = y + 9
        erste = erste if erste is not None else m
        letzte = m
        body += _absatz(lw - 8, y, zl, 13.5, "end", True) + _absatz(lw + 20, y, tl, size, "start")
        fill, stroke = FARBE[f or "b"]
        body += f'<circle cx="{lw + 4}" cy="{m:.1f}" r="5.5" fill="{stroke}"/>'
        y += h + 12
    body = _line(lw + 4, erste, lw + 4, letzte, width=2) + body
    return _wrap(w, y, body, uid)


def tabelle(uid, breiten, kopf, *zeilen, w=W, size=14, mono=False) -> str:
    """Einfaches Tabellenraster, z. B. für Schreibtischtests. Zeile = "a|b|c"."""
    ges = sum(breiten)
    ws = [(w - 8) * b / ges for b in breiten]
    body, y = "", 4.0
    for r, z in enumerate((kopf, *zeilen)):
        sp = z.split("|")
        ls = [_zeilen(s, bw - 8, size, r == 0) for s, bw in zip(sp, ws)]
        h = max(_hoehe(v, size) for v in ls) + 10
        x = 4
        for v, bw in zip(ls, ws):
            body += _rect(x, y, bw, h, fill=FARBE["b" if r == 0 else ""][0], rx=0, width=1)
            body += _absatz(x + bw / 2, y + (h - _hoehe(v, size)) / 2, v, size, bold=r == 0)
            x += bw
        y += h
    return _wrap(w, y + 4, body, uid)


def _kreis(x, y, r, text="", farbe="", size=13) -> str:
    fill, stroke = FARBE[farbe]
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            + (_text(x, y + size * 0.35, text, size=size, weight=700) if text else ""))


# ---------------------------------------------------------------- magisches Dreieck
def dreieck(beschriftet: bool = True) -> str:
    top = "Leistung (Sachziel)" if beschriftet else "?"
    left = "Geld (Kostenziel)" if beschriftet else "?"
    right = "Zeit (Terminziel)" if beschriftet else "?"
    body = (
        f'<polygon points="200,46 80,250 320,250" fill="rgba(10,132,255,0.18)" stroke="{BLUE}" '
        f'stroke-width="3" stroke-linejoin="round"/>'
        + _text(200, 178, "Spannungs-", size=16, weight=700)
        + _text(200, 198, "feld", size=16, weight=700)
        + _text(200, 28, top, size=17, weight=700)
        + _text(80, 280, left, size=17, weight=700)
        + _text(320, 280, right, size=17, weight=700)
    )
    return _wrap(400, 300, body, "dreieck" + ("" if beschriftet else "-leer"))


# ---------------------------------------------------------------- Strukturbaum (PSP)
def tree(root, highlight_leaves: bool = False, uid: str = "tree") -> str:
    """root = (label, [kinder]); Blätter sind (label, [])."""
    cw, padx, bh, vgap, hgap, margin, fs = 8.6, 12, 34, 44, 10, 8, 15
    nodes: list[dict] = []
    edges: list[tuple[int, int]] = []
    cursor = [margin]

    def width(label: str) -> float:
        return len(label) * cw + padx * 2

    def layout(node, depth: int) -> int:
        label, kids = node
        idx = len(nodes)
        nodes.append({"label": label, "depth": depth, "w": width(label), "leaf": not kids})
        if not kids:
            nodes[idx]["cx"] = cursor[0] + nodes[idx]["w"] / 2
            cursor[0] += nodes[idx]["w"] + hgap
        else:
            ids = [layout(k, depth + 1) for k in kids]
            nodes[idx]["cx"] = (nodes[ids[0]]["cx"] + nodes[ids[-1]]["cx"]) / 2
            edges.extend((idx, i) for i in ids)
        return idx

    layout(root, 0)
    maxd = max(n["depth"] for n in nodes)
    total_w = cursor[0] - hgap + margin
    total_h = (maxd + 1) * bh + maxd * vgap + 2 * margin
    body = ""
    for p, c in edges:
        py = margin + nodes[p]["depth"] * (bh + vgap) + bh
        cy = margin + nodes[c]["depth"] * (bh + vgap)
        body += (
            f'<path d="M{nodes[p]["cx"]:.1f},{py:.1f} V{(py + cy) / 2:.1f} H{nodes[c]["cx"]:.1f} V{cy:.1f}" '
            f'fill="none" stroke="currentColor" stroke-width="1.5"/>'
        )
    for n in nodes:
        y = margin + n["depth"] * (bh + vgap)
        hl = highlight_leaves and n["leaf"]
        body += _rect(n["cx"] - n["w"] / 2, y, n["w"], bh, stroke=BLUE if hl else "currentColor",
                      width=3 if hl else 1.5, fill="rgba(10,132,255,0.18)" if hl else FILL)
        body += _text(n["cx"], y + bh / 2 + 5, n["label"], size=fs, weight=600 if hl else None)
    return _wrap(total_w, total_h, body, uid)


PSP_ALLGEMEIN = ("Projekt", [
    ("Teilprojekt A", [("Paket A1", []), ("Paket A2", [])]),
    ("Teilprojekt B", [("Paket B1", []), ("Paket B2", [])]),
])


# ---------------------------------------------------------------- Vorgangsknoten (allgemein)
def knoten(nummeriert: bool = False) -> str:
    x0, y0, w, h = 40, 36, 360, 64
    cw = w / 3
    if nummeriert:
        # bewusst gemischt, damit die Zuordnung nicht erraten werden kann
        t = {k: f"({i})" for i, k in enumerate(
            ["SEZ", "D", "FAZ", "GP", "Nr", "FEZ", "Bez", "SAZ", "FP"], 1)}
    else:
        t = {"FAZ": "`FAZ`", "FEZ": "`FEZ`", "Nr": "Nummer", "Bez": "Vorgangsbezeichnung", "D": "Dauer",
             "FP": "Freier Puffer", "GP": "Gesamtpuffer", "SAZ": "`SAZ`", "SEZ": "`SEZ`"}
    fs = 16
    body = _rect(x0, y0, w, h, rx=2)
    body += _line(x0, y0 + h / 2, x0 + w, y0 + h / 2)
    body += _line(x0 + cw, y0, x0 + cw, y0 + h)
    body += _line(x0 + 2 * cw, y0 + h / 2, x0 + 2 * cw, y0 + h)
    ty1, ty2 = y0 + h / 4 + 5, y0 + 3 * h / 4 + 5
    body += _text(x0 + cw / 2, ty1, t["Nr"], size=fs) + _text(x0 + 2 * cw, ty1, t["Bez"], size=fs)
    body += _text(x0 + cw / 2, ty2, t["D"], size=fs) + _text(x0 + 1.5 * cw, ty2, t["FP"], size=fs)
    body += _text(x0 + 2.5 * cw, ty2, t["GP"], size=fs)
    body += _text(x0 + 4, y0 - 10, t["FAZ"], "start", size=fs, weight=700)
    body += _text(x0 + w - 4, y0 - 10, t["FEZ"], "end", size=fs, weight=700)
    body += _text(x0 + 4, y0 + h + 22, t["SAZ"], "start", size=fs, weight=700)
    body += _text(x0 + w - 4, y0 + h + 22, t["SEZ"], "end", size=fs, weight=700)
    return _wrap(440, 140, body, "knoten" + ("-nr" if nummeriert else ""))


# ---------------------------------------------------------------- Netzplan
# Beispiel aus 1.1.2.2: Nr -> (Bezeichnung, D, Vorgänger, Spalte, Zeile); Spalte 0.5 = mittig
VORGAENGE = {
    1: ("Fundament", 5, [], 0.5, 0),
    2: ("Kanalisation", 9, [1], 0.5, 1),
    3: ("Kellerboden", 5, [2], 0, 2),
    4: ("Kellerwände", 12, [2], 1, 2),
    5: ("Isolierung", 9, [3, 4], 0.5, 3),
}


def _berechne() -> dict[int, dict]:
    res: dict[int, dict] = {}
    for n in sorted(VORGAENGE):
        _, d, pre, *_ = VORGAENGE[n]
        faz = max((res[p]["FEZ"] for p in pre), default=0)
        res[n] = {"D": d, "FAZ": faz, "FEZ": faz + d}
    ende = max(r["FEZ"] for r in res.values())
    for n in sorted(VORGAENGE, reverse=True):
        nach = [m for m in VORGAENGE if n in VORGAENGE[m][2]]
        sez = min((res[m]["SAZ"] for m in nach), default=ende)
        res[n]["SEZ"], res[n]["SAZ"] = sez, sez - res[n]["D"]
        res[n]["GP"] = res[n]["SAZ"] - res[n]["FAZ"]
    for n in VORGAENGE:
        nach = [m for m in VORGAENGE if n in VORGAENGE[m][2]]
        res[n]["FP"] = min((res[m]["FAZ"] for m in nach), default=ende) - res[n]["FEZ"]
    return res


def netzplan(voll: bool) -> str:
    """Vertikales Layout (von oben nach unten), damit der Plan am Handy lesbar bleibt."""
    werte = _berechne()
    nw, nh, colgap, mx, my, pitch = 148, 58, 24, 10, 28, 116
    uid = "netz-" + ("voll" if voll else "leer")
    pos = {n: (mx + c * (nw + colgap), my + r * pitch) for n, (_, _, _, c, r) in VORGAENGE.items()}
    width = mx * 2 + 2 * nw + colgap
    height = my + 3 * pitch + nh + 26
    body = ""
    for n, (_, _, pre, _, _) in VORGAENGE.items():
        for p in pre:
            kritisch = voll and werte[p]["GP"] == 0 and werte[n]["GP"] == 0
            sx, sy = pos[p][0] + nw / 2, pos[p][1] + nh
            tx, ty = pos[n][0] + nw / 2, pos[n][1]
            ym = sy + (ty - sy) / 2
            body += (
                f'<path d="M{sx:.1f},{sy:.1f} V{ym:.1f} H{tx:.1f} V{ty - 2:.1f}" fill="none" '
                f'stroke="{RED if kritisch else "currentColor"}" stroke-width="{3 if kritisch else 1.5}" '
                f'marker-end="url(#arrow-{uid})"/>'
            )
    for n, (name, d, _, _, _) in VORGAENGE.items():
        x, y = pos[n]
        v = werte[n]
        kritisch = voll and v["GP"] == 0
        sc = RED if kritisch else "currentColor"
        sw = 3 if kritisch else 1.5
        body += _rect(x, y, nw, nh, stroke=sc, width=sw, rx=3)
        body += _line(x, y + 29, x + nw, y + 29, sc, 1) + _line(x + 32, y, x + 32, y + 29, sc, 1)
        body += _line(x + 44, y + 29, x + 44, y + nh, sc, 1) + _line(x + 96, y + 29, x + 96, y + nh, sc, 1)
        body += _text(x + 16, y + 20, n, weight=700, size=14) + _text(x + 90, y + 20, name, size=13)
        body += _text(x + 22, y + 49, f"`D={d}`", size=12)
        top, bottom = {}, {}
        if voll:
            body += _text(x + 70, y + 49, f"`FP={v['FP']}`", size=12) + _text(x + 122, y + 49, f"`GP={v['GP']}`", size=12)
            top = {"FAZ": f"`FAZ {v['FAZ']}`", "FEZ": f"`FEZ {v['FEZ']}`"}
            bottom = {"SAZ": f"`SAZ {v['SAZ']}`", "SEZ": f"`SEZ {v['SEZ']}`"}
            wgt, op = 700, None
        else:
            body += _text(x + 70, y + 49, "`FP`", size=12, opacity="0.5") + _text(x + 122, y + 49, "`GP`", size=12, opacity="0.5")
            top = {"FAZ": "`FAZ`", "FEZ": "`FEZ`"}
            bottom = {"SAZ": "`SAZ`", "SEZ": "`SEZ`"}
            wgt, op = None, "0.5"
        body += _text(x + 2, y - 6, top["FAZ"], "start", size=13, weight=wgt, opacity=op)
        body += _text(x + nw - 2, y - 6, top["FEZ"], "end", size=13, weight=wgt, opacity=op)
        body += _text(x + 2, y + nh + 16, bottom["SAZ"], "start", size=13, weight=wgt, opacity=op)
        body += _text(x + nw - 2, y + nh + 16, bottom["SEZ"], "end", size=13, weight=wgt, opacity=op)
    return _wrap(width, height, body, uid)


# ---------------------------------------------------------------- Diagramme
D = {
    "dreieck": lambda: dreieck(True),
    "dreieck-leer": lambda: dreieck(False),
    "psp-allgemein": lambda: tree(PSP_ALLGEMEIN, True, "psp-allgemein"),
    "knoten": lambda: knoten(False),
    "knoten-nr": lambda: knoten(True),
    "netz-leer": lambda: netzplan(False),
    "netz-voll": lambda: netzplan(True),
}


def _luecken(args: tuple, felder: list[str], loesung: bool) -> tuple:
    """Ersetzt Felder in den Argumenten eines Bausteins durch "?" oder markiert sie als Lösung."""
    def glatt(s: str) -> str:
        return s.replace("~", "").replace("\n", " ")

    def neu_text(s: str) -> str:
        if not loesung:
            return MARKE + "?"
        return "|".join(MARKE + t.replace(" ", " " + MARKE).replace("~", "~" + MARKE) for t in s.split("|"))

    treffer = [0] * len(felder)

    def tausch(arg):
        if isinstance(arg, tuple):
            return tuple(tausch(a) for a in arg)
        if not isinstance(arg, str):
            return arg
        teile = arg.split("|")
        for i, feld in enumerate(felder):
            n = feld.count("|") + 1
            for k in range(len(teile) - n + 1):
                stueck = "|".join(teile[k:k + n])
                if glatt(stueck) == feld:
                    treffer[i] += 1
                    teile[k:k + n] = [neu_text(stueck)] if n == 1 or loesung else [neu_text(stueck)] + [""] * (n - 1)
                    break
        return "|".join(teile)

    ergebnis = tausch(args)
    if treffer != [1] * len(felder):
        raise ValueError(f"Lücke nicht eindeutig gefunden: {dict(zip(felder, treffer))}")
    return ergebnis


def _lueckenbild(name: str, art: str, felder: str) -> str:
    """[[svg:name?Feld;Feld]] = Diagramm mit Lücken, [[svg:name!Feld;Feld]] = Lösung in Farbe."""
    if name not in BAUTEILE:
        raise ValueError(f"Diagramm ohne Lücken-Unterstützung: {name}")
    fn, args, kw = BAUTEILE[name]
    svg = fn(name + ("-frage" if art == "?" else "-loesung"), *_luecken(args, felder.split(";"), art == "!"), **kw)

    def farbig(m: re.Match) -> str:
        attr = re.sub(r' font-weight="\d+"', "", m[1])
        if art == "?":
            attr = re.sub(r'font-size="[\d.]+"', 'font-size="18"', attr)
        return f'<text {attr} font-weight="700" fill="var(--term)">{m[2].replace(MARKE, "")}</text>'

    svg = re.sub(rf"<text ([^>]*)>([^<]*{MARKE}[^<]*)</text>", farbig, svg)
    return svg.replace("<svg ", '<svg class="luecke" ', 1) if art == "?" else svg


def render(text: str) -> str:
    """Ersetzt [[svg:name]] durch das jeweilige Diagramm, auch mit Lücken (siehe _lueckenbild)."""
    text = re.sub(r"\[\[svg:([\w-]+)([?!])([^\]]+)\]\]", lambda m: _lueckenbild(m[1], m[2], m[3]), text)
    for name, fn in D.items():
        token = f"[[svg:{name}]]"
        if token in text:
            text = text.replace(token, fn())
    if "[[svg:" in text:
        raise ValueError(f"Unbekanntes Diagramm in: {text[:60]!r}")
    return text


BAUTEILE: dict[str, tuple] = {}


def neu(name, fn, *args, **kw) -> None:
    """Meldet ein Diagramm unter [[svg:name]] an."""
    if name in D:
        raise ValueError(f"Diagrammname doppelt: {name}")
    BAUTEILE[name] = (fn, args, kw)
    D[name] = lambda: fn(name, *args, **kw)


# 1.1 Projekte
neu("planung", ablauf, "PSP|Was ist zu tun?|b", "Netzplan|Was hängt wovon ab? Puffer, kritischer Pfad", "Gantt-Diagramm|Wann passiert es?|g", w=300)
neu("wasserfall", ablauf, "Planung|Lastenheft, Projektplan|b", "Definition|Pflichtenheft", "Entwurf|Architektur, UML", "Implementierung|Programmcode", "Test|Testprotokoll", "Einsatz und Wartung|laufendes System|g", w=280, size=14.5, nr=True)
neu("scrum", ablauf, "Product Backlog|alle Anforderungen, geordnet|b", "Sprint Planning|wählt Aufgaben aus", "Sprint Backlog|Plan für den Sprint|b", "Sprint (höchstens 1 Monat)|jeden Tag: Daily Scrum, 15 Minuten|o", "Increment|nutzbares Teilergebnis|g", "Sprint Review|Produkt zeigen", "Sprint Retrospective|Zusammenarbeit verbessern", w=300, size=14.5)
neu("v-modell", tabelle, [1, 0.35, 1], "Entwickeln ↓| |Testen ↑", "Anforderungen|↔|Abnahmetest", "Systementwurf|↔|Integrations- und Systemtest", "Feinentwurf|↔|Modultest", size=14.5)
neu("tuckman", ablauf, "Forming|Kennenlernen, unsicher", "Storming|Konflikte, Machtkämpfe|r", "Norming|Regeln und Rollen klar|o", "Performing|hohe Leistung|g", "Adjourning|Team löst sich auf", w=260)
neu("kanban", spalten, "Zu tun|Drucker|Konto|", "In Arbeit (max. 2)|VPN|Notebook|b", "Prüfen (max. 1)|Backup|o", "Fertig|Monitor|g", w=360, size=13.5)
neu("eisenhower", matrix, "dringend|nicht dringend", "wichtig|nicht wichtig", "A|sofort selbst erledigen", "B|Termin festlegen", "C|delegieren", "D|nicht bearbeiten", farben="rbo ", size=15)


def gantt(uid) -> str:
    """Balkenplan zum Beispiel A, B, C, D (Wochen)."""
    body, x0, e = "", 96, 29
    for i in range(9):
        body += _line(x0 + i * e, 22, x0 + i * e, 152, width=0.6) + _text(x0 + i * e, 16, i, size=13)
    for i, (n, s, d, f) in enumerate([("A Planung", 0, 2, "b"), ("B Server", 2, 4, "b"), ("C Schulung", 2, 1, ""), ("D Test", 6, 2, "b")]):
        y = 28 + i * 32
        body += _text(4, y + 18, n, "start", 14, 700)
        body += _rect(x0 + s * e, y + 3, d * e, 22, stroke=FARBE[f][1], fill=FARBE[f][0], rx=4)
    return _wrap(W, 158, body, uid)


neu("gantt", gantt)
neu("stakeholder", spalten, "Intern|Geschäftsführung|Projektteam|Betriebsrat|Fachabteilung|b", "Extern|Kunden|Lieferanten|Behörden|Kapitalgeber|o")


# 1.2 Kalkulation
neu("swot", matrix, "positiv|negativ", "intern|extern", "Stärken|Strengths", "Schwächen|Weaknesses", "Chancen|Opportunities", "Risiken|Threats", farben="grgr", size=15)
neu("schema-angebot", schichten, [1.6, 1], "Einzelkosten|8.000,00 €|b", "+ Gemeinkosten 15 %|1.200,00 €|", "= Selbstkosten|9.200,00 €|b", "+ Gewinn 10 %|920,00 €|", "= Nettopreis|10.120,00 €|b", "+ USt 19 %|1.922,80 €|", "= Bruttopreis|12.042,80 €|g", size=14.5)
neu("schema-handel", schichten, [1.75, 1], "Listeneinkaufspreis|500,00 €|b", "− Lieferrabatt 10 %|50,00 €|", "= Zieleinkaufspreis|450,00 €|b", "− Lieferskonto 2 %|9,00 €|", "= Bareinkaufspreis|441,00 €|b", "+ Bezugskosten|9,00 €|", "= Bezugspreis|450,00 €|o", "+ Handlungskosten 20 %|90,00 €|", "= Selbstkosten|540,00 €|o", "+ Gewinn 10 %|54,00 €|", "= Barverkaufspreis|594,00 €|b", "+ Kundenskonto 1 %|6,00 €|", "= Zielverkaufspreis|600,00 €|b", "+ Kundenrabatt 4 %|25,00 €|", "= Listenverkaufspreis|625,00 €|g", size=13.5)


# 1.3 Support
neu("incident-problem", ablauf, "Incident|„Drucker druckt nicht“ → schnell wieder arbeiten (Workaround)|r", "Problem|Ursache suchen: Warum jede Woche?|o", "Known Error|Ursache bekannt: fehlerhaftes Treiber-Update|b", "Request for Change|dauerhafte Änderung beantragen|g", w=320)
neu("support-level", pyramide, "3rd Level|r", "2nd Level: schwierige Fälle|o", "1st Level: erste Anlaufstelle|g", hh=48)
neu("ticket-status", ablauf, "offen||r", "zugewiesen", "in Arbeit|Wiedervorlage möglich|o", "gelöst||g", w=230)
neu("ki-risiko", pyramide, "ver-\nboten|r", "hohes Risiko|o", "begrenztes Risiko|b", "kein oder geringes Risiko|g", hh=50)
neu("temperatur", balken, "„offline“|78||b", "„langsam“|20||", "„müde“|2||", einheit=" %", maxwert=100)


# 2.1 Märkte
neu("marktformen", matrix, "ein Nachfrager|wenige|viele", "ein Anbieter|wenige|viele", "zweiseitiges Monopol", "beschr. Angebots~monopol", "Monopol", "beschr. Nachfrage~monopol", "zweiseitiges Oligopol", "Oligopol", "Nachfrage~monopol", "Nachfrage~oligopol", "Polypol", farben="  r  o  g", size=12.5, lw=66, w=356)


def marktpreis(uid) -> str:
    """Angebots- und Nachfragekurve mit Gleichgewichtspreis."""
    body = _pfeil(44, 236, 44, 12, uid) + _pfeil(44, 236, 328, 236, uid)
    body += _text(50, 22, "Preis", "start", 14, 700) + _text(326, 256, "Menge", "end", 14, 700)
    body += _line(64, 214, 290, 44, "#34c759", 3) + _line(64, 44, 290, 214, BLUE, 3)
    body += _text(294, 40, "Angebot", "end", 14, 700) + _text(262, 182, "Nachfrage", "start", 14, 700)
    body += _line(44, 129, 177, 129, width=1)
    body += _kreis(177, 129, 6, "", "r") + _text(40, 134, "p", "end", 15, 700)
    body += _text(177, 74, "Angebotsüberhang", size=13.5) + _text(177, 90, "→ Preis sinkt", size=13.5)
    body += _text(177, 186, "Nachfrageüberhang", size=13.5) + _text(177, 202, "→ Preis steigt", size=13.5)
    return _wrap(W, 262, body, uid)


neu("marktpreis", marktpreis)


def kreislauf(uid) -> str:
    """Einfacher Wirtschaftskreislauf: Geld- und Güterstrom entgegengesetzt."""
    body = _kasten(90, 4, 160, "Haushalte", "", "b", 16)[0] + _kasten(90, 216, 160, "Unternehmen", "", "o", 16)[0]
    body += _pfeil(100, 44, 100, 212, uid) + _pfeil(130, 214, 130, 46, uid, "#34c759", 2.5)
    body += _pfeil(210, 44, 210, 212, uid, "#34c759", 2.5) + _pfeil(240, 214, 240, 46, uid)
    body += _text(92, 126, "Arbeit", "end", 14) + _text(137, 108, "Lohn", "start", 14, 700)
    body += _text(203, 152, "Konsum", "end", 14, 700) + _text(248, 126, "Waren", "start", 14)
    body += _text(170, 272, "grün = Geldstrom, sonst Güterstrom", size=13.5)
    return _wrap(W, 280, body, uid)


neu("kreislauf", kreislauf)


# 2.2 Bedarf
neu("bedarf-angebot", ablauf, "Anfrage des Kunden|unverbindlich", "Bedarfsanalyse|Ist, Soll, Anforderungen|b", "Lastenheft|Was und wofür? (Auftraggeber)", "Pflichtenheft|Wie und womit? (Auftragnehmer)", "Angebot|verbindlich|o", "Auftrag||g", w=290)
neu("marktforschung", spalten, "Primär-~forschung|neue Daten erheben|Befragung|Beobachtung|teurer, passgenau|b", "Sekundär-~forschung|vorhandene Daten auswerten|Statistiken|Studien|günstig, schnell|o")


# 2.3 Beratung
neu("sender-empfaenger", ablauf, "Sender|hat eine Information|b", "Kodierung|in Worte fassen", "Kanal|Telefon, E-Mail, Gespräch – hier stört Lärm|r", "Dekodierung|Worte deuten", "Empfänger|gibt Feedback zurück an den Sender|g", w=300)


def vier_ohren(uid) -> str:
    """Vier-Seiten-Modell am Beispielsatz."""
    body = _kasten(95, 92, 150, "„Der Drucker druckt schon wieder nicht.“", "", "", 14, h=76)[0]
    for x, y, t, s, f in ((85, 4, "Sachinhalt", "Er funktioniert nicht.", "b"), (2, 178, "Selbst-offenbarung", "Ich bin genervt.", "g"),
                          (176, 178, "Beziehung", "Ihr bekommt das nicht hin.", "o")):
        body += _kasten(x, y, 162 if y > 100 else 170, t.replace("-o", "o"), s, f, 14, h=66)[0]
    body += _kasten(85, 258, 170, "Appell", "Repariert ihn sofort!", "r", 14, h=62)[0]
    body += _line(170, 70, 170, 92) + _line(120, 168, 100, 178) + _line(220, 168, 240, 178) + _line(170, 168, 170, 258)
    return _wrap(W, 326, body, uid)


neu("vier-ohren", vier_ohren)
neu("gespraech", ablauf, "Kontakt|begrüßen, Vertrauen schaffen", "Bedarf ermitteln|offene Fragen, zuhören|b", "Lösung anbieten|Nutzen zeigen", "Einwände klären|ernst nehmen|o", "Abschluss|zusammenfassen, nächste Schritte|g", w=300)
neu("nutzwert", tabelle, [1.35, 1, 0.9, 1.1], "Kriterium|Gewicht|Punkte|Teilwert", "Preis|40 %|4|1,60", "Leistung|35 %|3|1,05", "Service|25 %|5|1,25", "Summe|100 %||3,90", size=14)
neu("ich-botschaft", ablauf, "Beobachtung|„Du warst zweimal 10 Minuten später da.“|b", "Wirkung|„Ich musste allein anfangen.“|o", "Wunsch|„Bitte sag mir vorher Bescheid.“|g", w=320)


def din5008(uid) -> str:
    """Aufbau eines Geschäftsbriefs (schematisch)."""
    body = _rect(20, 4, 300, 372, rx=2, fill="rgba(127,127,127,0.06)")
    for x, y, w, h, t, f in ((30, 12, 280, 30, "Briefkopf", "b"), (30, 52, 150, 54, "Anschriftfeld", "o"), (190, 52, 120, 54, "Bezugszeichen, Datum", ""),
                             (30, 118, 280, 26, "Betreff", "b"), (30, 160, 140, 24, "Anrede", ""), (30, 192, 280, 62, "Text", ""),
                             (30, 262, 170, 24, "Grußformel", ""), (30, 294, 170, 34, "Firma, Unterschrift", "g"), (210, 294, 100, 34, "Anlagen", ""),
                             (30, 340, 280, 28, "Geschäftsangaben (Fußzeile)", "")):
        body += _kasten(x, y, w, t, "", f, 13.5, h=h, rx=4, pad=4)[0]
    return _wrap(W, 382, body, uid)


neu("din5008", din5008)


# 2.4 Präsentation
def diagrammwahl(uid) -> str:
    """Welches Diagramm passt wozu? Vier Minibilder."""
    body, fl, st = "", FARBE["b"][0], BLUE
    for i, (t, s) in enumerate((("Kreisdiagramm", "Anteile an 100 %"), ("Säulendiagramm", "Werte vergleichen"), ("Liniendiagramm", "Verlauf über die Zeit"), ("Flussdiagramm", "Ablauf zeigen"))):
        y = 6 + i * 72
        body += _rect(4, y, 332, 66, fill="rgba(127,127,127,0.06)") + _text(118, y + 29, t, "start", 15, 700) + _text(118, y + 48, s, "start", 14)
        if i == 0:
            body += f'<circle cx="56" cy="{y + 33}" r="25" fill="{fl}" stroke="{st}" stroke-width="1.6"/><path d="M56,{y + 33} L56,{y + 8} A25,25 0 0 1 79,{y + 43} z" fill="{FARBE["o"][0]}" stroke="#ff9500" stroke-width="1.6"/>'
        if i == 1:
            for k, h in enumerate((22, 44, 32)):
                body += _rect(26 + k * 22, y + 57 - h, 16, h, stroke=st, fill=fl, rx=1)
        if i == 2:
            body += f'<polyline points="22,{y + 50} 40,{y + 34} 58,{y + 40} 88,{y + 14}" fill="none" stroke="{st}" stroke-width="3"/>' + _line(20, y + 57, 92, y + 57) + _line(20, y + 10, 20, y + 57)
        if i == 3:
            body += _rect(16, y + 22, 30, 22, stroke=st, fill=fl, rx=3) + _rect(66, y + 22, 30, 22, stroke=st, fill=fl, rx=3) + _pfeil(46, y + 33, 65, y + 33, uid)
    return _wrap(W, 298, body, uid)


neu("diagrammwahl", diagrammwahl)


# 2.5 Marketing
neu("aida", ablauf, "Attention|Aufmerksamkeit: auffälliger Betreff|r", "Interest|Interesse: Vorteile der Software|o", "Desire|Wunsch: zufriedene Kunden zeigen|b", "Action|Handlung: „Jetzt testen“|g", w=300)
neu("marketing-mix", matrix, "Produkt|Preis", " | ", "Product|Sortiment, Qualität, Service", "Price|Preis, Rabatt, Abo", "Place|Vertrieb, Shop, Händler", "Promotion|Werbung, PR, Messe", farben="bogp", lw=2, size=15)
neu("vertriebswege", spalten, "Direkt|Hersteller|↓|Kunde|Onlineshop, Außendienst|b", "Indirekt|Hersteller|↓|Händler|↓|Kunde|Fachhandel, Reseller|o")


# 3.1 Netze
neu("osi", schichten, [0.45, 1.6, 1.9], "7|Anwendung|HTTP, DNS, SMTP|g", "6|Darstellung|TLS, JPEG|g", "5|Sitzung|NetBIOS, RPC|g", "4|Transport|TCP, UDP|o", "3|Vermittlung|IP, ICMP – Router|b", "2|Sicherung|Ethernet, MAC – Switch|b", "1|Bitübertragung|Kabel, Funk – Hub|b", size=14)
neu("osi-pdu", schichten, [0.4, 1.5, 1.3, 1.2], "7–5|obere Schichten|Daten|–|g", "4|Transport|Segment|Port|o", "3|Vermittlung|Paket|IP-Adresse|b", "2|Sicherung|Frame|MAC-Adresse|b", "1|Bitübertr.|Bits|–|b", kopf="|Schicht|Einheit|Adresse", size=13)


def osi_tcpip(uid) -> str:
    """OSI (7) links, TCP/IP (4) rechts."""
    body = _text(84, 14, "OSI", size=15, weight=700) + _text(256, 14, "TCP/IP", size=15, weight=700)
    for i, (n, f) in enumerate((("7 Anwendung", "g"), ("6 Darstellung", "g"), ("5 Sitzung", "g"), ("4 Transport", "o"), ("3 Vermittlung", "b"), ("2 Sicherung", ""), ("1 Bitübertragung", ""))):
        body += _kasten(4, 22 + i * 36, 160, n, "", f, 14, h=33, rx=4)[0]
    for y, k, n, f in ((0, 3, "Anwendung", "g"), (3, 1, "Transport", "o"), (4, 1, "Internet", "b"), (5, 2, "Netzzugang", "")):
        body += _kasten(176, 22 + y * 36, 160, n, "", f, 15, h=36 * k - 3, rx=4)[0]
    return _wrap(W, 278, body, uid)


neu("osi-tcpip", osi_tcpip)


def kapselung(uid) -> str:
    """Jede Schicht setzt ihren Header davor."""
    body = ""
    for i, (name, teile) in enumerate((("Anwendung", [("Daten", "")]), ("Transport", [("Port", "o"), ("Daten", "")]),
                                       ("Vermittlung", [("IP", "b"), ("Port", "o"), ("Daten", "")]), ("Sicherung", [("MAC", "g"), ("IP", "b"), ("Port", "o"), ("Daten", "")]))):
        y = 4 + i * 46
        body += _text(4, y + 22, name, "start", 14, 700)
        x = 336
        for t, f in reversed(teile):
            w = 70 if t == "Daten" else 50
            x -= w
            body += _kasten(x, y, w, t, "", f, 14, h=34, rx=2, pad=3)[0]
    body += _text(4, 200, "↓ Sender packt ein, Empfänger packt aus ↑", "start", 13.5)
    return _wrap(W, 208, body, uid)


neu("kapselung", kapselung)
neu("handshake", sequenz, "Client|Server", "1>2|SYN – „Verbindung?“", "2>1|SYN + ACK – „Ja!“", "1>2|ACK – „Los geht's.“")
neu("dora", sequenz, "Client|DHCP-Server", "1>2|Discover: Wer vergibt Adressen? (Broadcast)", "2>1|Offer: Ich biete 192.168.1.50", "1>2|Request: Die möchte ich", "2>1|Acknowledge: Bestätigt")
neu("arp", sequenz, "PC A|PC B", "1>2|Broadcast: Wer hat 192.168.1.20?", "2>1|Unicast: Ich! Meine MAC ist …", "1>1|A merkt sich die MAC im ARP-Cache")
neu("client-server", sequenz, "Client|Server", "1>2|Request (Anfrage)", "2>1|Response (Antwort)")
neu("mac-adresse", tabelle, [1, 1], "Hersteller (24 Bit)|Gerät (24 Bit)", "00:1A:2B|3C:4D:5E", size=15)
neu("ipv6-aufbau", schichten, [1.2, 1.7], "Präfix|2001:0db8:0012 (48 Bit)|b", "Subnetz|0001 (16 Bit)|o", "Interface-ID|021a:2bff:fe3c:4d5e (64 Bit)|g", size=14)
neu("ipv6-subnetz-52", schichten, [0.5, 0.95, 2.2], "1|0000|2001:db8:10::|b", "2|1000|2001:db8:10:1000::|g", "3|2000|2001:db8:10:2000::|o", "…|…|…|", "16|f000|2001:db8:10:f000::|p", kopf="Nr.|4. Block|Bereich (/52)", size=15)
neu("subnetz-26", schichten, [1, 1.3, 1], ".0|.1 bis .62|.63|b", ".64|.65 bis .126|.127|g", ".128|.129 bis .190|.191|o", ".192|.193 bis .254|.255|p", kopf="Netz|Hosts|Broadcast", size=15)
neu("ping-suche", ablauf, "ping 127.0.0.1|eigener Netzwerk-Stack", "ping Gateway|lokales Netz, Kabel, WLAN|b", "ping 8.8.8.8|Internetverbindung|o", "ping www.example.org|Namensauflösung (DNS)|g", w=290, nr=True)
neu("cloud-modelle", matrix, "IaaS|PaaS|SaaS", "Daten|Anwendung|Laufzeit|Betriebs-~system|Hardware, Netz", "Kunde", "Kunde", "Kunde", "Kunde", "Kunde", "Anbieter", "Kunde", "Anbieter", "Anbieter", "Kunde", "Anbieter", "Anbieter", "Anbieter", "Anbieter", "Anbieter", farben="ooooobobbobbbbb", size=13.5, lw=84)


def vlan(uid) -> str:
    """Ein Switch, drei VLANs."""
    body = _kasten(60, 4, 220, "Switch", "eine Hardware", "", 15, h=48)[0]
    for x, t, s, f in ((2, "VLAN 10", "Verwaltung", "b"), (117, "VLAN 20", "Telefonie", "g"), (232, "VLAN 30", "Gäste: nur Internet", "o")):
        body += _line(170, 52, x + 53, 92) + _kasten(x, 92, 106, t, s, f, 14, h=66, pad=5)[0]
    return _wrap(W, 164, body, uid)


neu("vlan", vlan)
neu("vdi", ablauf, "Thin Client|zeigt nur das Bild", "Connection Broker|verteilt die Nutzer|b", "Server im Rechenzentrum|eigene VM je Person|g", w=280)
neu("bereitstellung", schichten, [1, 1.5, 1.3], "BYOD|der Person|ja|o", "COPE|der Firma|ja|b", "COBO|der Firma|nein|g", kopf="Modell|Gerät gehört|privat nutzen?", size=14)


def fqdn(uid) -> str:
    """Aufbau eines Domainnamens."""
    body = ""
    for x, w, t, s, f in ((4, 80, "www.", "Host", "b"), (88, 132, "beispiel.", "Second-~Level-~Domain", "o"), (224, 112, "de", "Top-~Level-~Domain", "g")):
        body += _kasten(x, 4, w, t, s, f, 17, h=72, pad=4)[0]
    return _wrap(W, 80 + 20, body + _text(336, 94, "← von rechts nach links lesen", "end", 13.5), uid)


neu("fqdn", fqdn)
neu("ki-arten", spalten, "Generativ|erzeugt Neues|Text, Bild, Code|b", "Diskriminativ|ordnet ein|Spam oder kein Spam|o")


# 3.2 Software
neu("software-baum", baum, "Software|b", ("Systemsoftware|o", "Betriebssystem", "Treiber, Firmware (UEFI)", "Dienstprogramme, Hypervisor"), ("Anwendungssoftware|g", "Standard: Office, Browser", "Branche: Arztpraxis, Handwerk", "Individual: für eine Firma"), w=310)
neu("os-schichten", schichten, [1, 1.3], "Anwendungen|Browser, Office|g", "Betriebssystem|verteilt CPU, RAM, Geräte|b", "Treiber|Übersetzer zur Hardware|o", "Hardware|CPU, RAM, SSD, Drucker|", size=14.5)
neu("erp-crm-scm", spalten, "ERP|nach innen|Welche Ressourcen haben wir?|b", "CRM|zum Kunden|Was braucht der Kunde?|g", "SCM|Lieferkette|Kommt die Ware rechtzeitig?|o", size=13.5)


def hypervisor(uid) -> str:
    """Typ 1, Typ 2 und Container im Vergleich."""
    body = ""
    for k, (titel, lagen) in enumerate((("Typ 1", [("VM", "g"), ("Hypervisor", "o"), ("Hardware", "")]),
                                        ("Typ 2", [("VM", "g"), ("Hypervisor", "o"), ("Host-OS", "b"), ("Hardware", "")]),
                                        ("Container", [("Container", "g"), ("Docker", "o"), ("Host-OS", "b"), ("Hardware", "")]))):
        x = 4 + k * 113
        body += _text(x + 53, 16, titel, size=15, weight=700)
        for i, (t, f) in enumerate(reversed(lagen)):
            body += _kasten(x, 150 - i * 40, 106, t, "", f, 14, h=36, rx=4, pad=4)[0]
    return _wrap(W, 192, body, uid)


neu("hypervisor", hypervisor)


# 3.3 Hardware
neu("speicherhierarchie", pyramide, "Cache|r", "RAM|o", "SSD|b", "HDD, NAS, Band|g", hh=44)


def raid(uid) -> str:
    """RAID 0, 1, 5, 6 und 10 mit Datenblöcken."""
    body, y = "", 0
    for titel, platten in (("RAID 0 – schnell, kein Schutz", [["A1", "A3"], ["A2", "A4"]]), ("RAID 1 – gespiegelt", [["A1", "A2"], ["A1", "A2"]]),
                           ("RAID 5 – eine Platte darf ausfallen", [["A1", "B1", "P"], ["A2", "P", "C1"], ["P", "B2", "C2"]]),
                           ("RAID 6 – zwei Platten dürfen ausfallen", [["A1", "P", "Q"], ["A2", "Q", "C1"], ["P", "B1", "C2"], ["Q", "B2", "P"]]),
                           ("RAID 10 – gespiegelt und verteilt", [["A1", "A3"], ["A1", "A3"], ["A2", "A4"], ["A2", "A4"]])):
        body += _text(4, y + 18, titel, "start", 14.5, 700)
        for i, p in enumerate(platten):
            x = 4 + i * 84
            h = 8 + 24 * len(p)
            body += _rect(x, y + 26, 76, h, rx=8)
            for j, b in enumerate(p):
                f = FARBE["o" if b in "PQ" else "b"]
                body += _rect(x + 6, y + 31 + j * 24, 64, 21, stroke=f[1], fill=f[0], rx=2, width=1)
                body += _text(x + 38, y + 46 + j * 24, b, size=13)
        y += 26 + 8 + 24 * len(platten[0]) + 8
    return _wrap(W, y + 18, body + _text(4, y + 12, "orange = Prüfdaten (Parität)", "start", 13.5), uid)


neu("raid", raid)


def topologien(uid) -> str:
    """Stern, Ring, Bus, Baum und Vermascht."""
    body = ""

    def netz(ox, oy, titel, pkt, kanten, zentral=()):
        s = "".join(_line(ox + pkt[a][0], oy + pkt[a][1], ox + pkt[b][0], oy + pkt[b][1]) for a, b in kanten)
        for i, (x, y) in enumerate(pkt):
            s += f'<circle cx="{ox + x}" cy="{oy + y}" r="8" fill="{FARBE["o" if i in zentral else "b"][1]}"/>'
        return s + _text(ox + 52, oy + 112, titel, size=14.5, weight=700)

    ring = [(52, 10), (90, 38), (76, 82), (28, 82), (14, 38)]
    body += netz(0, 6, "Stern", [(52, 48)] + ring, [(0, i) for i in range(1, 6)], (0,))
    body += netz(116, 6, "Ring", ring, [(i, (i + 1) % 5) for i in range(5)])
    body += netz(232, 6, "Vermascht", ring, [(i, j) for i in range(5) for j in range(i)])
    bus = [(14, 20), (52, 20), (90, 20), (33, 76), (71, 76)]
    body += _line(60, 180, 164, 180, width=3)
    body += "".join(_line(60 + x, 132 + y, 60 + x, 180) for x, y in bus)
    body += "".join(f'<circle cx="{60 + x}" cy="{132 + y}" r="8" fill="{BLUE}"/>' for x, y in bus)
    body += _text(112, 244, "Bus", size=14.5, weight=700)
    body += netz(176, 132, "Baum", [(52, 10), (24, 44), (80, 44), (8, 82), (38, 82), (66, 82), (96, 82)],
                 [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)], (0, 1, 2))
    return _wrap(W, 254, body, uid)


neu("topologien", topologien)
neu("eva", ablauf, "Eingabe|Tastatur, Maus, Scanner|b", "Verarbeitung|CPU und RAM|o", "Ausgabe|Monitor, Drucker|g", w=260)


def von_neumann(uid) -> str:
    """Bestandteile der Von-Neumann-Architektur am Bus."""
    body = _rect(8, 6, 324, 84, stroke=BLUE, fill="rgba(10,132,255,0.06)") + _text(170, 24, "CPU", size=15, weight=700)
    body += _kasten(18, 32, 148, "Steuerwerk", "regelt die Befehle", "b", 14, h=50)[0]
    body += _kasten(174, 32, 148, "Rechenwerk", "ALU: rechnet", "b", 14, h=50)[0]
    body += _kasten(8, 112, 324, "Bussystem", "", "o", 14, h=30, rx=3)[0]
    body += _line(170, 90, 170, 112) + _line(86, 142, 86, 160) + _line(254, 142, 254, 160)
    body += _kasten(8, 160, 156, "Speicherwerk", "Programme und Daten", "g", 14, h=56)[0]
    body += _kasten(176, 160, 156, "Ein-/Ausgabe", "Tastatur, Monitor", "", 14, h=56)[0]
    return _wrap(W, 222, body, uid)


neu("von-neumann", von_neumann)
neu("verkabelung", ablauf, "Standortverteiler", "Primär|zwischen Gebäuden: Glasfaser|b", "Gebäudeverteiler", "Sekundär|zwischen Stockwerken|o", "Stockwerkverteiler", "Tertiär|bis zur Dose: Kupfer, höchstens 100 m|g", w=300, size=14.5)
neu("patchweg", ablauf, "PC", "Netzwerkdose|im Raum, z. B. 2.14-A", "Patchfeld|im Schrank, passiv|b", "Switch|aktiv|g", w=240)
neu("wlan-baender", spalten, "2,4 GHz|große Reichweite|langsamer|viele Störungen|o", "5 GHz|mittlere Reichweite|schneller|weniger Störungen|b", "6 GHz|kleine Reichweite|am schnellsten|kaum Störungen|g", size=13.5)
neu("stellenwerte", tabelle, [1] * 8, "128|64|32|16|8|4|2|1", "1|0|1|0|0|1|1|0", size=14.5)
neu("restwert", tabelle, [1.3, 0.8, 0.8], "Rechnung|Ergebnis|Rest ↑", "`93 : 2`|46|1", "`46 : 2`|23|0", "`23 : 2`|11|1", "`11 : 2`|5|1", "`5 : 2`|2|1", "`2 : 2`|1|0", "`1 : 2`|0|1", size=14.5, w=300)
neu("lwl", spalten, "Singlemode|Kern ca. 9 µm|ein Lichtweg|viele Kilometer|zwischen Gebäuden|b", "Multimode|Kern 50 µm|viele Lichtwege|einige 100 m|im Gebäude|o")


def stecker(uid) -> str:
    """Umrisse wichtiger Anschlüsse."""
    f = f'fill="{FARBE["b"][0]}" stroke="{BLUE}" stroke-width="2"'
    g = 'fill="currentColor" opacity="0.55"'
    body = ""
    for i, (name, text, form) in enumerate((
            ("USB-A", "Daten, Strom", f'<rect x="0" y="4" width="54" height="24" rx="2" {f}/><rect x="6" y="8" width="42" height="7" {g}/>'),
            ("USB-C", "Daten, Strom, oft Bild", f'<rect x="4" y="8" width="46" height="17" rx="8.5" {f}/><rect x="13" y="14.5" width="28" height="4" rx="2" {g}/>'),
            ("HDMI", "Bild und Ton", f'<path d="M0,5 H54 V17 L46,27 H8 L0,17 z" {f}/><rect x="9" y="12" width="36" height="5" {g}/>'),
            ("DisplayPort", "Bild und Ton", f'<path d="M0,5 H54 V27 H9 L0,18 z" {f}/><rect x="9" y="12" width="36" height="5" {g}/>'),
            ("RJ45 (LAN)", "Netzwerk, PoE", f'<path d="M6,2 H48 V24 H38 V31 H16 V24 H6 z" {f}/>'
             '<path d="M13,4 V11 M19,4 V11 M25,4 V11 M31,4 V11 M37,4 V11 M42,4 V11" stroke="currentColor" stroke-width="2"/>'))):
        y = 8 + i * 44
        body += f'<g transform="translate(14,{y})">{form}</g>' + _text(88, y + 14, name, "start", 15, 700)
        body += _text(88, y + 31, text, "start", 13.5)
    return _wrap(300, 232, body, uid)


neu("stecker", stecker)
neu("leistung", tabelle, [1, 1, 1.4], "Größe|Einheit|Formel", "Leistung `P`|Watt|`P = U × I`", "Strom `I`|Ampere|`I = P : U`", "Spannung `U`|Volt|`U = P : I`", "Energie `E`|kWh|`E = P × t`", size=14.5)
neu("daisy-chain", kette, "PC", "Monitor 1", "Monitor 2|MST|b")



def einheiten(uid) -> str:
    """Zwei Reihen von Einheiten: links mit 1.000, rechts mit 1.024, verbunden nur über Byte."""
    body = _kasten(90, 4, 160, "Byte", "`1 Byte = 8 Bit`", "o", 15)[0]
    for x, faktor, namen, f in ((4, "1.000", ("KB", "MB", "GB", "TB"), "b"), (206, "1.024", ("KiB", "MiB", "GiB", "TiB"), "g")):
        m = x + 65
        links = x < 100
        body += _pfeil(m + (40 if links else -40), 57, m, 90, uid)
        body += _text(m + 36 if links else m - 36, 79, f"`: {faktor}`", "start" if links else "end", 13.5)
        for i, t in enumerate(namen):
            y = 92 + i * 60
            body += _kasten(x, y, 130, t, "", f, 15, h=34)[0]
            if i:
                body += _pfeil(m, y - 25, m, y - 2, uid) + _text(m + 8, y - 8, f"`: {faktor}`", "start", 13.5)
    body += _text(170, 198, "kein", size=13.5) + _text(170, 215, "direkter", size=13.5) + _text(170, 232, "Weg", size=13.5)
    return _wrap(W, 312, body, uid)


neu("einheiten", einheiten)


# 3.4 Kosten
def eisberg(uid) -> str:
    """TCO als Eisberg: kleiner sichtbarer Teil, großer verdeckter Teil."""
    body = ('<polygon points="170,6 232,84 108,84" fill="rgba(10,132,255,0.20)" stroke="#0a84ff" stroke-width="1.6"/>'
            '<polygon points="84,92 256,92 322,170 268,282 120,290 22,186" fill="rgba(255,149,0,0.20)" stroke="#ff9500" stroke-width="1.6"/>')
    body += '<line x1="2" y1="88" x2="338" y2="88" stroke="#0a84ff" stroke-width="2" stroke-dasharray="6 4"/>'
    body += _text(170, 66, "Kaufpreis", size=14, weight=700)
    body += _text(4, 80, "sofort sichtbar", "start", 13) + _text(4, 106, "versteckt", "start", 13)
    for i, t in enumerate(("Strom, Wartung, Support", "Administration, Schulung", "Lizenzen, Verbrauchsmaterial", "Ausfallzeiten", "Entsorgung")):
        body += _text(172, 136 + i * 29, t, size=14.5, weight=700 if i == 0 else None)
    return _wrap(W, 296, body, uid)


def break_even_kosten(uid) -> str:
    """Erlös- und Kostengerade mit Gewinnschwelle (App-Beispiel)."""
    x0, y0, x1, y1 = 40, 230, 326, 20
    body = _pfeil(x0, y0, x1 + 8, y0, uid) + _pfeil(x0, y0, x0, y1 - 12, uid)
    # Menge 0..2000, Euro 0..50000
    px = lambda m: x0 + (x1 - x0) * m / 2000
    py = lambda e: y0 - (y0 - y1) * e / 50000
    bx, by = px(1000), py(25000)
    body += f'<polygon points="{bx},{by} {px(2000)},{py(50000)} {px(2000)},{py(32000)}" fill="rgba(52,199,89,0.22)"/>'
    body += f'<polygon points="{x0},{y0} {bx},{by} {x0},{py(18000)}" fill="rgba(255,59,48,0.18)"/>'
    body += _line(x0, py(18000), px(2000), py(18000), "#ff9500", 1.6)
    body += _line(x0, py(18000), px(2000), py(32000), RED, 2.4) + _line(x0, y0, px(2000), py(50000), "#34c759", 2.4)
    body += f'<circle cx="{bx}" cy="{by}" r="6" fill="currentColor"/>'
    body += f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{y0}" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 4"/>'
    body += _text(bx, y0 + 18, "1.000 Stück", size=13.5, weight=700)
    body += _text(x1 + 8, y0 + 18, "Menge", "end", 13)
    body += _text(bx - 10, by - 14, "Break-even", "end", 14, 700)
    body += _text(px(1560), py(50000) + 14, "Erlös", "end", 13.5, 700)
    body += _text(px(1990), py(32000) + 38, "Gesamtkosten", "end", 13.5, 700)
    body += _text(px(1990), py(18000) + 17, "Fixkosten", "end", 13.5)
    body += _text(px(1970), py(38000), "Gewinn", "end", 13.5)
    body += _text(x0 + 8, py(9500), "Verlust", "start", 13.5)
    body += _text(x0 + 6, y1 - 4, "€", "start", 13.5)
    return _wrap(W, 254, body, uid)


def drucker(uid) -> str:
    """Kostengeraden zweier Drucker."""
    x0, y0, x1, y1 = 40, 210, 326, 18
    px = lambda m: x0 + (x1 - x0) * m / 20000
    py = lambda e: y0 - (y0 - y1) * e / 1300
    body = _pfeil(x0, y0, x1 + 8, y0, uid) + _pfeil(x0, y0, x0, y1 - 10, uid)
    body += _line(x0, py(200), px(20000), py(1200), BLUE, 2.4) + _line(x0, py(500), px(20000), py(900), "#ff9500", 2.4)
    body += f'<circle cx="{px(10000)}" cy="{py(700)}" r="6" fill="currentColor"/>'
    body += f'<line x1="{px(10000)}" y1="{py(700)}" x2="{px(10000)}" y2="{y0}" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 4"/>'
    body += _text(px(10000), y0 + 18, "10.000 Seiten", size=13.5, weight=700)
    body += _text(px(19000), py(1200), "Drucker A", "end", 13.5, 700) + _text(px(19900), py(680), "Drucker B", "end", 13.5, 700)
    body += _text(x0 + 8, py(90), "A günstiger", "start", 13) + _text(px(19900), py(90), "B günstiger", "end", 13)
    return _wrap(W, 234, body, uid)


neu("tco-eisberg", eisberg)
neu("break-even-kosten", break_even_kosten)
neu("drucker-vergleich", drucker)
neu("kostenkategorien", baum, "Kosten eines IT-Systems", ("Anschaffung|b", "Kaufpreis, Lieferung, Installation"), ("Finanzierung|p", "Zinsen, Bearbeitungsgebühr"),
    ("Betrieb|o", "Strom, Wartung, Support, Personal"), ("Lizenzen|g", "Einmalkauf oder Abo pro Benutzer"))
neu("finanzierung-matrix", matrix, "Innen|Außen", "Eigen~kapital|Fremd~kapital|weder noch",
    "Selbst~finan~zierung|Gewinn einbehalten", "Beteili~gung|Gesellschafter zahlen ein", "Rück~stellungen|Geld liegt noch im Betrieb", "Kredit|Bank oder Lieferant",
    "Ab~schrei~bungen|Rückfluss über die Preise", "Leasing, Factoring|Sonderformen", farben="gbgb  ", lw=66)


def tilgung(uid) -> str:
    """Zusammensetzung der Raten bei drei Darlehensarten."""
    body, y = "", 4
    for name, jahre in (("Tilgungsdarlehen", ((8000, 1440), (8000, 960), (8000, 480))),
                        ("Annuitätendarlehen", ((7538, 1440), (7991, 988), (8470, 508))),
                        ("Endfälliges Darlehen", ((0, 1440), (0, 1440), (24000, 1440)))):
        body += _text(4, y + 14, name, "start", 14.5, 700)
        y += 22
        for i, (t, z) in enumerate(jahre):
            mx = 25440
            wt, wz = 262 * t / mx, max(262 * z / mx, 5)
            body += _text(4, y + 13, f"Jahr {i + 1}", "start", 13)
            if wt:
                body += _rect(58, y, wt, 16, stroke=BLUE, fill="rgba(10,132,255,0.30)", rx=0, width=1)
            body += _rect(58 + wt, y, wz, 16, stroke="#ff9500", fill="rgba(255,149,0,0.55)", rx=0, width=1)
            y += 20
        y += 10
    body += _rect(58, y, 14, 14, stroke=BLUE, fill="rgba(10,132,255,0.30)", rx=0, width=1) + _text(78, y + 12, "Tilgung", "start", 13.5)
    body += _rect(150, y, 14, 14, stroke="#ff9500", fill="rgba(255,149,0,0.55)", rx=0, width=1) + _text(170, y + 12, "Zinsen", "start", 13.5)
    return _wrap(W, y + 20, body, uid)


neu("darlehensarten", tilgung)
neu("leasing-dreieck", sequenz, "Leasing~geber|Leasing~nehmer", "1>2|überlässt das Gerät zur Nutzung", "2>1|zahlt monatliche Rate", "1>1|Leasinggeber bleibt Eigentümer",
    "2>1|am Ende: Rückgabe, Verlängerung oder Kauf")
neu("factoring", ablauf, "Rechnung über 30.000 €|fällig in 30 Tagen", "Verkauf an den Factor|zahlt sofort `90 % = 27.000 €`|b", "Kunde zahlt an den Factor|nach 30 Tagen", "Rest minus Kosten|`3.000 € − 435 € = 2.565 €`|g", w=310)
neu("wirtschaftlich", schichten, [1, 1.6], "`> 1`|wirtschaftlich|g", "`= 1`|kostendeckend|o", "`< 1`|unwirtschaftlich|r", kopf="`Ertrag : Aufwand`|Bewertung")
neu("abschreibung-linear", balken, "Anschaffung|1200|1.200 €|b", "nach Jahr 1|800|800 €|o", "nach Jahr 2|400|400 €|o", "nach Jahr 3|0|0 €|r")


# 4.1 Konzeption
neu("lasten-pflichten", spalten, "Lastenheft|WAS und WOFÜR?|vom Auftraggeber (Kunde)|Anforderungen, Ist-Zustand, Abnahmekriterien|„Daten unterwegs abrufen“|b",
    "Pflichtenheft|WIE und WOMIT?|vom Auftragnehmer (Dienstleister)|technische Umsetzung|„Web-App über HTTPS mit MFA“|g")
neu("testpyramide", pyramide, "Abnahme|r", "Systemtest|o", "Integrationstest|b", "Komponententest (Unit-Test)|g")


def box_tests(uid) -> str:
    """Blackbox- und Whitebox-Test nebeneinander."""
    body = ""
    for x, t, f in ((4, "Blackbox", "#1c1c1e"), (174, "Whitebox", None)):
        body += _text(x + 81, 18, t, size=15, weight=700)
        body += _rect(x + 41, 30, 80, 84, fill="rgba(0,0,0,0.75)" if f else "rgba(10,132,255,0.14)", stroke="currentColor", rx=6)
        body += _pfeil(x + 2, 72, x + 38, 72, uid) + _pfeil(x + 123, 72, x + 159, 72, uid)
        body += _text(x + 18, 62, "Ein", size=13) + _text(x + 142, 62, "Aus", size=13)
    body += '<text x="85" y="82" text-anchor="middle" font-size="26" font-weight="700" fill="#ffffff">?</text>'
    for i, t in enumerate(("if (x > 5)", "  a()", "else", "  b()")):
        body += f'<text x="{220 + (10 if t.startswith(" ") else 0)}" y="{50 + i * 18}" font-size="12.5" font-family="monospace" fill="currentColor">{t.strip().replace(">", "&gt;")}</text>'
    body += _text(85, 136, "Code unbekannt,", size=13.5) + _text(85, 153, "nur Verhalten prüfen", size=13.5)
    body += _text(255, 136, "Code bekannt,", size=13.5) + _text(255, 153, "Pfade gezielt prüfen", size=13.5)
    return _wrap(W, 160, body, uid)


neu("blackbox-whitebox", box_tests)


def _raute(x, y, w, h, zeilen, farbe="o", size=13.5) -> str:
    """Raute mit Text in der Mitte (x, y = Mittelpunkt)."""
    fill, stroke = FARBE[farbe]
    t = _absatz(x, y - len(zeilen) * size * 0.64, zeilen, size)
    return f'<polygon points="{x},{y - h / 2} {x + w / 2},{y} {x},{y + h / 2} {x - w / 2},{y}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>' + t


def pap_rabatt(uid) -> str:
    """PAP: Rabatt ab 1.000 €."""
    body = _kasten(105, 4, 130, "Start", "", "g", 14, h=30, rx=15, pad=4)[0] + _pfeil(170, 34, 170, 48, uid)
    body += _kasten(85, 51, 170, "summe einlesen", "", "", 14, h=32, rx=2, pad=4)[0] + _pfeil(170, 83, 170, 97, uid)
    body += _raute(170, 135, 170, 70, ["summe", ">= 1000?"])
    body += _pfeil(170, 170, 170, 194, uid) + _text(178, 187, "ja", "start", 13.5, 700)
    body += _kasten(60, 197, 220, "summe = summe * 0,9", "", "b", 14, h=32, rx=2, pad=4)[0]
    body += _pfeil(170, 229, 170, 252, uid)
    body += f'<polyline points="255,135 318,135 318,240 176,240" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>' + _text(262, 128, "nein", "start", 13.5, 700)
    body += _kasten(85, 255, 170, "summe ausgeben", "", "", 14, h=32, rx=2, pad=4)[0] + _pfeil(170, 287, 170, 301, uid)
    body += _kasten(105, 304, 130, "Ende", "", "r", 14, h=30, rx=15, pad=4)[0]
    return _wrap(W, 338, body, uid)


def struktogramm(uid) -> str:
    """Struktogramm: Summe bilden, dann Rabatt ab 1.000 €."""
    b = lambda x, y, w, h, t, f="": _rect(x, y, w, h, stroke="currentColor", fill=FARBE[f][0], rx=0, width=1.3) + (_text(x + 9, y + h / 2 + 5, t, "start", 14) if t else "")
    body = b(4, 4, 332, 32, "summe = 0")
    body += b(4, 36, 332, 68, "", "b") + _text(13, 57, "für i = 0 bis anzahl − 1", "start", 14, 700) + b(40, 68, 296, 36, "summe = summe + preise[i]")
    body += _rect(4, 104, 332, 56, stroke="currentColor", fill=FARBE["o"][0], rx=0, width=1.3)
    body += _line(4, 104, 170, 160, width=1.3) + _line(336, 104, 170, 160, width=1.3)
    body += _text(170, 124, "summe >= 1000?".replace(">", "&gt;") if False else "summe >= 1000?", size=14, weight=700)
    body += _text(16, 153, "ja", "start", 14, 700) + _text(324, 153, "nein", "end", 14, 700)
    body += b(4, 160, 166, 36, "summe = summe * 0,9") + b(170, 160, 166, 36, "∅ (nichts tun)")
    body += b(4, 196, 332, 32, "summe ausgeben")
    return _wrap(W, 232, body, uid)


neu("pap-rabatt", pap_rabatt)
neu("struktogramm-rabatt", struktogramm)


def schleifen(uid) -> str:
    """Kopf- und fußgesteuerte Schleife im Vergleich."""
    body = _text(85, 16, "kopfgesteuert", size=14.5, weight=700) + _text(255, 16, "fußgesteuert", size=14.5, weight=700)
    body += _raute(85, 62, 120, 58, ["Bedingung?"]) + _pfeil(85, 91, 85, 117, uid) + _text(92, 109, "ja", "start", 13.5, 700)
    body += _kasten(30, 120, 110, "Anweisung", "", "b", 14, h=34, pad=4)[0]
    body += f'<polyline points="30,137 12,137 12,62 22,62" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>'
    body += f'<polyline points="145,62 160,62 160,186" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>' + _text(156, 52, "nein", "middle", 13.5, 700)
    body += _pfeil(255, 26, 255, 40, uid) + _kasten(200, 43, 110, "Anweisung", "", "b", 14, h=34, pad=4)[0] + _pfeil(255, 77, 255, 90, uid)
    body += _raute(255, 122, 120, 58, ["fertig?"]) + _pfeil(255, 151, 255, 186, uid) + _text(262, 173, "ja", "start", 13.5, 700)
    body += f'<polyline points="315,122 332,122 332,60 314,60" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>' + _text(318, 142, "nein", "middle", 13.5, 700)
    body += _text(85, 206, "0-mal oder öfter", size=14) + _text(255, 206, "mindestens 1-mal", size=14)
    return _wrap(W, 212, body, uid)


neu("schleifen", schleifen)
neu("bubblesort", tabelle, [1.05, 2.1, 1.1], "Durch~lauf|Vergleiche|Liste", "Start||5 3 8 1", "1|5↔3, 5–8, 8↔1|3 5 1 8", "2|3–5, 5↔1|3 1 5 8", "3|3↔1|1 3 5 8")


def _klasse(x, y, w, name, attribute, methoden, farbe="b", size=13.5) -> tuple[str, float]:
    """UML-Klasse mit drei Feldern."""
    fill, stroke = FARBE[farbe]
    zh = size * 1.35
    hs = [zh + 8, len(attribute) * zh + 8, len(methoden) * zh + 8]
    body, yy = _rect(x, y, w, hs[0], stroke=stroke, fill=fill, rx=0, width=1.5), y + hs[0]
    body += _text(x + w / 2, y + 4 + size, name, size=size + 1, weight=700)
    for zl, h in ((attribute, hs[1]), (methoden, hs[2])):
        if not zl:
            continue
        body += _rect(x, yy, w, h, stroke=stroke, fill="rgba(127,127,127,0.06)", rx=0, width=1.5)
        for i, z in enumerate(zl):
            body += _text(x + 8, yy + 4 + size + i * zh, z, "start", size)
        yy += h
    return body, yy - y


def uml_klasse(uid) -> str:
    body, h = _klasse(96, 4, 238, "Ticket", ["- nummer : int", "- status : String"], ["+ schliessen() : void", "+ getStatus() : String"], size=14.5)
    for y, t in ((24, "Name"), (58, "Attribute"), (105, "Methoden")):
        body += _text(4, y, t, "start", 14.5, 700) + _line(82, y - 5, 93, y - 5)
    return _wrap(W, h + 8, body, uid)


def uml_beziehungen(uid) -> str:
    """Vier Beziehungsarten mit Beispiel."""
    body = ""
    for i, (a, b, art, info) in enumerate((("Kunde", "Ticket", "Assoziation", "stehen in Beziehung"), ("Team", "Techniker", "Aggregation", "Teil lebt auch allein"),
                                           ("Ticket", "Kommentar", "Komposition", "Teil stirbt mit dem Ganzen"), ("Person", "Kunde", "Vererbung", "Kunde „ist eine“ Person"))):
        y = 4 + i * 74
        body += _text(4, y + 14, art, "start", 14.5, 700) + _text(336, y + 14, info, "end", 13.5)
        body += _kasten(4, y + 22, 96, a, "", "b", 14, h=32, rx=0, pad=4)[0] + _kasten(236, y + 22, 100, b, "", "", 14, h=32, rx=0, pad=4)[0]
        m, x = y + 38, 100
        if i in (1, 2):
            body += f'<polygon points="100,{m} 113,{m - 8} 126,{m} 113,{m + 8}" fill="{"currentColor" if i == 2 else "none"}" stroke="currentColor" stroke-width="1.6"/>'
            x = 126
        if i == 3:
            body += f'<polygon points="100,{m} 118,{m - 10} 118,{m + 10}" fill="none" stroke="currentColor" stroke-width="1.6"/>'
            x = 118
        body += _line(x, m, 236, m)
        if i == 0:
            body += _text(106, m - 5, "1", "start", 13.5) + _text(230, m - 5, "0..*", "end", 13.5)
    return _wrap(W, 296, body, uid)


def _akteur(x, y, name) -> str:
    """Strichmännchen mit Namen darunter."""
    return (f'<circle cx="{x}" cy="{y + 8}" r="8" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            + _line(x, y + 16, x, y + 40, width=1.8) + _line(x - 14, y + 25, x + 14, y + 25, width=1.8)
            + _line(x, y + 40, x - 11, y + 56, width=1.8) + _line(x, y + 40, x + 11, y + 56, width=1.8)
            + _text(x, y + 73, name, size=13.5, weight=700))


def _ellipse(x, y, rx, ry, zeilen, farbe="b") -> str:
    fill, stroke = FARBE[farbe]
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>' + _absatz(x, y - len(zeilen) * 8.6, zeilen, 13.5)


def use_case(uid) -> str:
    """Anwendungsfalldiagramm mit include und extend."""
    body = _rect(72, 4, 264, 262, stroke="currentColor", fill="rgba(127,127,127,0.06)", rx=0) + _text(204, 22, "Ticketsystem", size=14, weight=700)
    body += _akteur(30, 72, "Kunde") + _line(48, 102, 100, 102, width=1.6)
    body += _ellipse(168, 102, 68, 27, ["Ticket", "erstellen"])
    body += _ellipse(266, 196, 62, 27, ["Anmelden"], "g") + _ellipse(136, 226, 58, 27, ["Datei", "anhängen"], "o")
    body += _pfeil(202, 126, 240, 169, uid, dash=True) + _text(230, 146, "«include»", "start", 13.5)
    body += _pfeil(138, 198, 154, 132, uid, dash=True) + _text(138, 170, "«extend»", "end", 13.5)
    return _wrap(W, 270, body, uid)


def aktivitaet(uid) -> str:
    """Symbole des Aktivitätsdiagramms mit Bedeutung."""
    body = '<circle cx="50" cy="22" r="10" fill="currentColor"/>'
    body += '<circle cx="50" cy="62" r="11" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="50" cy="62" r="6" fill="currentColor"/>'
    body += _kasten(14, 90, 72, "", "Aktion", "b", 15, h=30, rx=12, pad=4)[0]
    body += '<polygon points="50,136 72,154 50,172 28,154" fill="rgba(255,149,0,0.22)" stroke="#ff9500" stroke-width="1.6"/>'
    body += '<rect x="10" y="199" width="80" height="6" fill="currentColor"/>' + _pfeil(28, 205, 28, 224, uid) + _pfeil(72, 205, 72, 224, uid)
    for y, t, s in ((22, "Startknoten", ""), (62, "Endknoten", ""), (105, "Aktion", ""), (148, "Entscheidung oder", "Zusammenführung"), (204, "Gabelung: ab hier parallel", "umgekehrt: Synchronisation")):
        body += _text(112, y + 5, t, "start", 14.5, 700) + (_text(112, y + 23, s, "start", 14) if s else "")
    return _wrap(W, 232, body, uid)


def zustaende(uid) -> str:
    """Zustandsdiagramm eines Tickets."""
    body = '<circle cx="60" cy="14" r="8" fill="currentColor"/>' + _pfeil(60, 22, 60, 42, uid)
    for y, t, f in ((45, "offen", "b"), (125, "in Bearbeitung", "o"), (205, "gelöst", "g")):
        body += _kasten(6, y, 140, t, "", f, 14.5, h=36, rx=16, pad=4)[0]
    body += _pfeil(60, 81, 60, 122, uid) + _text(70, 107, "Techniker übernimmt", "start", 13.5)
    body += _pfeil(60, 161, 60, 202, uid) + _text(70, 187, "Fehler behoben", "start", 13.5)
    body += f'<polyline points="146,223 300,223 300,143 150,143" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>'
    body += _text(292, 165, "Fehler tritt", "end", 13.5) + _text(292, 181, "wieder auf", "end", 13.5).replace("wieder auf", "wieder auf")
    body += _pfeil(60, 241, 60, 262, uid) + '<circle cx="60" cy="277" r="11" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="60" cy="277" r="6" fill="currentColor"/>'
    body += _text(80, 282, "Ticket geschlossen", "start", 13.5)
    return _wrap(W, 292, body, uid)


neu("uml-klasse", uml_klasse)
neu("uml-beziehungen", uml_beziehungen)
neu("use-case", use_case)
neu("aktivitaet-symbole", aktivitaet)
neu("zustand-ticket", zustaende)
neu("sequenz-login", sequenz, "Browser|Server|Datenbank", "1>2|Login-Daten", "2>3|Benutzer suchen", "3-->2|Datensatz", "2>2|Server prüft den Passwort-Hash", "2-->1|angemeldet")
neu("entwurfsstufen", ablauf, "Scribble|grobe Skizze von Hand", "Wireframe|Anordnung, ohne Farben", "Mock-up|Aussehen mit Farben und Schrift", "Prototyp|bedienbar, zum Testen|g", w=300)


def steuerelemente(uid) -> str:
    """Optionsfeld, Kontrollkästchen, Auswahlliste, Schaltfläche."""
    body = '<circle cx="18" cy="20" r="8" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="18" cy="20" r="4" fill="#0a84ff"/>' + _text(32, 25, "hoch", "start", 14)
    body += '<circle cx="18" cy="44" r="8" fill="none" stroke="currentColor" stroke-width="1.8"/>' + _text(32, 49, "normal", "start", 14)
    body += _rect(10, 78, 16, 16, rx=3, fill="rgba(10,132,255,0.3)") + '<path d="M13,86 l4,4 l7,-9" fill="none" stroke="currentColor" stroke-width="2"/>' + _text(32, 91, "Maus", "start", 14)
    body += _rect(10, 102, 16, 16, rx=3, fill="rgba(10,132,255,0.3)") + '<path d="M13,110 l4,4 l7,-9" fill="none" stroke="currentColor" stroke-width="2"/>' + _text(32, 115, "Monitor", "start", 14)
    body += _rect(8, 142, 112, 28, rx=4, fill="rgba(127,127,127,0.1)") + _text(18, 161, "Standort", "start", 14) + '<path d="M100,152 l6,8 l6,-8 z" fill="currentColor"/>'
    body += _kasten(8, 194, 112, "Absenden", "", "b", 14, h=30, rx=6, pad=4)[0]
    for y, t, s in ((28, "Optionsfelder", "genau eine von wenigen"), (94, "Kontrollkästchen", "mehrere gleichzeitig"), (152, "Auswahlliste", "eine von vielen"), (206, "Schaltfläche", "löst eine Aktion aus")):
        body += _text(142, y, t, "start", 14.5, 700) + _text(142, y + 18, s, "start", 14)
    return _wrap(W, 232, body, uid)


neu("steuerelemente", steuerelemente)
neu("corporate-identity", baum, "Corporate Identity (gesamter Auftritt)", ("Corporate Design|b", "Logo, Farben, Schrift, Website"), ("Corporate Behaviour|g", "Verhalten, z. B. bei Beschwerden"),
    ("Corporate Communication|o", "Werbung, Pressemitteilung"), ("Corporate Language|p", "einheitliche Sprache, „du“ oder „Sie“"))
neu("wcag", schichten, [1, 1.7], "Wahr~nehmbar|Alternativtext, Untertitel, Kontrast|b", "Bedienbar|alles per Tastatur, sichtbarer Fokus|g", "Verständ~lich|klare Sprache, hilfreiche Fehlermeldungen|o", "Robust|sauberes HTML, läuft mit Screenreader|p")


# 4.2 Hardware-Wahl
neu("hardware-auswahl", ablauf, "Aufgaben und Software erfassen||b", "Empfohlene Anforderungen nachlesen|nicht die minimalen", "Reserve für die Nutzungsdauer", "Muss-Kriterien prüfen|nicht erfüllt = scheidet aus|r", "Rest vergleichen|Nutzwert und Gesamtkosten|g", w=310, nr=True)


def arbeitsplatz(uid) -> str:
    """Ergonomischer Bildschirmarbeitsplatz mit Maßen."""
    body = _line(4, 262, 336, 262, width=2.4)
    body += _rect(168, 150, 150, 8, rx=2, fill="rgba(127,127,127,0.35)") + _line(300, 158, 300, 262, width=3)
    body += _rect(252, 70, 10, 62, rx=2, fill="rgba(10,132,255,0.35)", stroke=BLUE) + _line(262, 110, 278, 110, width=2.4) + _line(278, 110, 278, 150, width=2.4)
    body += _rect(182, 144, 34, 6, rx=2, fill="rgba(255,149,0,0.5)", stroke="#ff9500")
    # Person
    body += '<circle cx="118" cy="72" r="17" fill="rgba(52,199,89,0.22)" stroke="#34c759" stroke-width="2"/>'
    for a, b, c, d in ((112, 90, 108, 178), (108, 178, 168, 182), (168, 182, 168, 256), (168, 256, 190, 256), (112, 106, 122, 146), (122, 146, 186, 144)):
        body += _line(a, b, c, d, "#34c759", 5)
    # Stuhl
    body += _line(92, 110, 94, 190, width=4) + _line(94, 190, 152, 190, width=4) + _line(122, 190, 122, 250, width=3) + _line(98, 256, 146, 256, width=3)
    # Maße
    body += f'<line x1="138" y1="74" x2="248" y2="84" stroke="{RED}" stroke-width="1.6" stroke-dasharray="5 4"/>'
    body += _text(192, 72, "50–80 cm", size=13.5, weight=700)
    body += _text(336, 34, "oberste Zeile", "end", 13.5, 700) + _text(336, 51, "max. auf Augenhöhe", "end", 13.5)
    body += _text(4, 34, "Fenster seitlich", "start", 13.5, 700) + _text(4, 51, "500 Lux", "start", 13.5)
    body += _text(4, 140, "Lehne", "start", 13.5) + _text(4, 156, "stützt", "start", 13.5)
    body += _text(216, 200, "Knie und", "middle", 13.5) + _text(216, 217, "Ellenbogen", "middle", 13.5) + _text(216, 234, "etwa 90°", "middle", 13.5, 700)
    body += _text(170, 281, "Füße stehen ganz auf dem Boden", size=13.5, weight=700)
    return _wrap(W, 288, body, uid)


neu("arbeitsplatz-ergonomie", arbeitsplatz)
neu("arbeitsplatzprofile", schichten, [1.15, 0.8, 1.35], "Büro|16 GB|SSD 512 GB, zwei Monitore|", "Ent~wicklung|32 GB|viele Kerne, NVMe 1 TB|b", "CAD, Video|32–64 GB|eigene Grafikkarte|o", "Außen~dienst|16 GB|leicht, Akku, Mobilfunk|g", "Empfang|8 GB|Thin Client möglich|", kopf="Arbeitsplatz|RAM|wichtig")


# 4.3 Software-Wahl
neu("software-entscheidung", ablauf, "Deckt Standardsoftware den Bedarf?|ja → Standardsoftware|b", "Fehlen nur einzelne Funktionen?|ja → Customizing oder Erweiterung|o", "Ist der Prozess einzigartig?|ja → Individualsoftware prüfen|g", "Gesamtkosten vergleichen", w=320, nr=True)


def einfuehrung(uid) -> str:
    """Big Bang, schrittweise Einführung und Parallelbetrieb auf einer Zeitachse."""
    body, gr, bl = "", "rgba(127,127,127,0.30)", "rgba(10,132,255,0.35)"
    def z(y, x, w, f, t):
        return _rect(x, y, w, 24, rx=2, fill=f, width=1) + _text(x + w / 2, y + 17, t, size=13.5)
    body += _text(4, 16, "Big Bang (Stichtag)", "start", 14.5, 700) + z(24, 4, 160, gr, "alt") + z(24, 164, 172, bl, "neu")
    body += _text(4, 76, "Schrittweise", "start", 14.5, 700)
    for i in range(3):
        x = 100 + 70 * i
        body += z(84 + i * 24, 4, x - 4, gr, f"Modul {i + 1} alt") + z(84 + i * 24, x, 336 - x, bl, "neu")
    body += _text(4, 184, "Parallelbetrieb", "start", 14.5, 700) + z(192, 4, 250, gr, "alt läuft weiter") + z(216, 110, 226, bl, "neu")
    body += _pfeil(4, 254, 336, 254, uid) + _text(336, 272, "Zeit", "end", 13.5)
    return _wrap(W, 278, body, uid)


neu("software-einfuehrung", einfuehrung)
neu("os-vergleich", schichten, [0.85, 1.2, 1.35], "Windows|proprietär, Microsoft|Büro-PC, Active Directory|b", "Linux|meist Open Source|Server, Cloud, alte PCs|g", "macOS|nur auf Apple-Geräten|Grafik, iOS-Apps|p", kopf="System|Lizenz|typisch für")


# 4.4 Lizenzen
neu("copyleft", schichten, [1, 0.8, 1.5], "starkes Copyleft|GPL|eigenes Programm muss auch unter die GPL|r", "schwaches Copyleft|LGPL|nur Änderungen an der Bibliothek offenlegen|o", "permissiv|MIT, BSD, Apache|nur Lizenztext und Urheber nennen|g", kopf="Art|Beispiel|Pflicht bei Weitergabe")
neu("lizenz-management", kreis, "Lizenzen", "Inventar|Was ist installiert?|b", "Abgleich|mit gekauften Lizenzen", "Korrigieren|nachkaufen oder kündigen|o", "Nachweise|aufbewahren, Laufzeit prüfen|g")
neu("nutzungsrecht", baum, "Urheber (nicht übertragbar)", ("einfaches Nutzungsrecht|b", "du darfst nutzen, andere auch"), ("ausschließliches Nutzungsrecht|o", "nur du darfst nutzen und weitere Rechte vergeben"))


# 4.5 Installation
neu("installation", ablauf, "Vorbereiten|Anforderungen, Backup, Lizenz, Treiber|b", "Installieren|Partition, System, Treiber", "Konfigurieren|Netzwerk, Domäne, Benutzer, Updates", "Testen|mit Standardkonto, nach Neustart|o", "Dokumentieren und übergeben||g", w=310, nr=True)
neu("dateisysteme", schichten, [0.8, 1.1, 1.3], "FAT32|USB-Stick, EFI-Partition|Datei höchstens 4 GiB|r", "exFAT|Stick für Windows und macOS|große Dateien, keine Rechte|o", "NTFS|Windows|Rechte, Journaling|b", "ext4|Linux|Rechte, Journaling|g", "APFS|macOS, iOS|Rechte, Snapshots|p", kopf="System|typisch für|Merkmal")
neu("mbr-gpt", spalten, "MBR|alter Standard (BIOS)|bis 2 TiB|höchstens 4 primäre Partitionen|", "GPT|moderner Standard (UEFI)|sehr große Datenträger|128 Partitionen unter Windows|g")
neu("image-rechnung", balken, "von Hand|1800|`20 × 90 min = 30 Stunden`|r", "mit Image|540|`240 + 20 × 15 min = 9 Stunden`|g")


def domaene(uid) -> str:
    """Arbeitsgruppe (jeder PC einzeln) und Domäne (zentraler Server)."""
    body = _text(80, 16, "Arbeitsgruppe", size=14.5, weight=700) + _text(255, 16, "Domäne", size=14.5, weight=700)
    for i in range(3):
        body += _kasten(18, 30 + i * 46, 124, f"PC {i + 1}", "eigene Konten", "", 14, h=40, pad=4)[0]
        body += _kasten(174 + i * 56, 124, 50, f"PC {i + 1}", "", "", 13.5, h=40, pad=3)[0]
    body += _kasten(186, 30, 138, "Domain Controller", "alle Konten zentral", "b", 14, h=50, pad=3)[0]
    for i in range(3):
        body += _pfeil(255, 80, 199 + i * 56, 121, uid)
    body += _text(80, 186, "wenige PCs", size=13.5) + _text(255, 186, "Unternehmen,", size=13.5) + _text(255, 203, "Gruppenrichtlinien", size=13.5)
    return _wrap(W, 210, body, uid)


neu("domaene", domaene)
neu("freigabe-ntfs", tabelle, [1.1, 1.1, 1.2], "Freigabe|NTFS|über Netzwerk", "Lesen|Vollzugriff|Lesen", "Vollzugriff|Ändern|Ändern", "Ändern|Lesen|Lesen")


def chmod(uid) -> str:
    """rwxr-x--- als Oktalzahl 750."""
    body = ""
    for i, (wer, rechte, f, z) in enumerate((("Eigentümer", "rwx", "b", "7"), ("Gruppe", "r-x", "g", "5"), ("andere", "---", "", "0"))):
        x = 4 + i * 112
        body += _text(x + 54, 16, wer, size=14, weight=700)
        for k, c in enumerate(rechte):
            body += _kasten(x + k * 36, 26, 34, c, "", f, 17, h=34, rx=4, pad=2)[0]
            body += _text(x + k * 36 + 17, 80, str([4, 2, 1][k]) if c != "-" else "0", size=14)
            if k:
                body += _text(x + k * 36 - 1, 80, "+", size=13)
        body += _pfeil(x + 53, 88, x + 53, 108, uid)
        body += _kasten(x + 28, 111, 50, z, "", f, 19, h=36, rx=6, pad=2)[0]
    return _wrap(W, 152, body, uid)


neu("chmod", chmod)
neu("vpn-arten", schichten, [1, 1.5, 1.2], "End-to-Site|ein Gerät ↔ Firmennetz|Home~office|b", "Site-to-Site|Netz ↔ Netz|Zentrale und Filiale|g", "End-to-End|Gerät ↔ Gerät|Admin und Server|o", kopf="Art|verbindet|Beispiel")
neu("kabel-suche", ablauf, "LED an der Netzwerkkarte aus?", "Patchkabel tauschen||b", "andere Netzwerkdose testen", "Patchfeld prüfen|Ist die Dose mit dem Switch verbunden?", "anderen Switch-Port nutzen||o", "erst danach: IP, DNS, Anwendung||g", w=320)


def ls_l(uid) -> str:
    """Ausgabe von ls -l erklärt."""
    m = lambda x, t, f="currentColor": f'<text x="{x}" y="26" font-size="17" font-family="monospace" font-weight="700" fill="{f}">{t}</text>'
    body = m(6, "d", "#ff9500") + m(20, "rwx", BLUE) + m(54, "r-x", "#34c759") + m(88, "---", RED) + m(140, "anna") + m(196, "vertrieb")
    for x, y, t in ((11, 144, "d = Verzeichnis, - = Datei"), (35, 120, "Rechte des Eigentümers"), (69, 96, "Rechte der Gruppe"), (103, 72, "Rechte aller anderen"), (160, 50, "Eigentümer"), (244, 50, "Gruppe")):
        if y > 60:
            body += f'<polyline points="{x},32 {x},{y - 5} 116,{y - 5}" fill="none" stroke="currentColor" stroke-width="1.3" opacity="0.7"/>' + _text(122, y, t, "start", 14)
        else:
            body += _line(x, 32, x, 38, width=1.3) + _text(x, y + 2, t, size=13.5)
    return _wrap(W, 152, body, uid)


neu("ls-l", ls_l)


# 4.6 Programmieren
neu("prozedural-oop", spalten, "Prozedural|Daten und Funktionen getrennt|einfacher Einstieg|kleine Skripte|C, Pascal|", "Objekt~orientiert|Daten und Methoden im Objekt|gut wartbar, mehr Planung|große Anwendungen|Java, C#|b")


def klasse_objekt(uid) -> str:
    """Klasse als Bauplan, zwei Objekte mit eigenen Werten."""
    a, h = _klasse(90, 4, 160, "Artikel", ["- name : String", "- preis : double"], ["+ getPreis()"], size=14)
    b1, h1 = _klasse(4, h + 60, 160, "maus : Artikel", ['name = "Maus"', "preis = 20.00"], [], "g", 14)
    b2, _ = _klasse(176, h + 60, 160, "tastatur : Artikel", ['name = "Tastatur"', "preis = 50.00"], [], "g", 14)
    body = a + b1 + b2 + _pfeil(130, h + 4, 90, h + 56, uid) + _pfeil(210, h + 4, 250, h + 56, uid)
    body += _text(170, h + 36, "new", size=14, weight=700)
    body += _text(84, 24, "Klasse", "end", 14, 700) + _text(84, 41, "(Bauplan)", "end", 13)
    y = h + 60 + h1 + 20
    body += _text(170, y, "Objekte: jedes mit eigenen Werten", size=14, weight=700)
    return _wrap(W, y + 8, body, uid)


def referenz(uid) -> str:
    """Zwei Referenzvariablen zeigen auf dasselbe Objekt."""
    body = _kasten(4, 10, 70, "a", "", "b", 16, h=36)[0] + _kasten(4, 64, 70, "b", "", "b", 16, h=36)[0]
    body += _kasten(170, 24, 166, "Artikel „Maus“", "preis: 20 → 22", "g", 15, h=62)[0]
    body += _pfeil(74, 28, 167, 46, uid) + _pfeil(74, 82, 167, 66, uid)
    return _wrap(W, 108, body, uid)


def stack_queue(uid) -> str:
    """Stapel (LIFO) und Warteschlange (FIFO)."""
    body = _text(70, 16, "Stapel (Stack)", size=14.5, weight=700) + _text(235, 16, "Warteschlange (Queue)", size=14.5, weight=700)
    for i, c in enumerate("CBA"):
        body += _kasten(34, 62 + i * 32, 72, c, "", "o" if c == "C" else "", 15, h=28, rx=3, pad=3)[0]
        body += _kasten(178 + i * 40, 80, 36, c, "", "o" if c == "A" else "", 15, h=36, rx=3, pad=3)[0]
    body += f'<path d="M14,34 Q22,30 50,30 L50,56" fill="none" stroke="currentColor" stroke-width="1.8" marker-end="url(#arrow-{uid})"/>'
    body += _pfeil(90, 58, 90, 32, uid, "#ff9500")
    body += _text(12, 50, "push", "start", 13.5) + _text(98, 46, "pop", "start", 13.5)
    body += _pfeil(148, 98, 175, 98, uid) + _pfeil(296, 98, 324, 98, uid, "#ff9500")
    body += _text(152, 70, "rein", "start", 13.5) + _text(334, 70, "raus", "end", 13.5)
    body += _text(70, 178, "LIFO: C, B, A", size=14.5, weight=700) + _text(235, 178, "FIFO: A, B, C", size=14.5, weight=700)
    body += _text(70, 197, "z. B. Rückgängig", size=13.5) + _text(235, 197, "z. B. Druckaufträge", size=13.5)
    return _wrap(W, 204, body, uid)


def array(uid) -> str:
    body = _text(4, 20, "Index", "start", 14, 700) + _text(4, 54, "Wert", "start", 14, 700)
    for i, v in enumerate((120, 80, 200, 100)):
        body += _text(94 + i * 66, 20, str(i), size=15, weight=700) + _kasten(62 + i * 66, 30, 64, str(v), "", "b" if i in (0, 3) else "", 16, h=38, rx=2, pad=3)[0]
    body += _text(94, 88, "erstes: [0]", size=13.5) + _text(328, 88, "letztes: [length − 1]", "end", 13.5)
    return _wrap(W, 96, body, uid)


neu("klasse-objekt", klasse_objekt)
neu("referenz", referenz)
neu("stack-queue", stack_queue)
neu("array", array)
neu("paradigmen", baum, "Programmierstile", ("imperativ: WIE geht es?|b", "prozedural: C", "objektorientiert: Java, C#"), ("deklarativ: WAS will ich?|g", "SQL, HTML", "funktional: Haskell, Lambdas"))


# 4.7 Werkzeuge
neu("bibliothek-framework", spalten, "Bibliothek|mein Code ruft sie auf|Architektur frei wählbar|einzelne Aufgaben|NumPy, jQuery|b", "Framework|ruft meinen Code auf|gibt Architektur vor|Gerüst der ganzen App|Spring, Angular, Django|o")


def git(uid) -> str:
    """Branch und Merge als Commit-Graph."""
    body = _line(24, 100, 316, 100, BLUE, 2.6) + f'<polyline points="84,100 124,44 204,44 250,100" fill="none" stroke="#34c759" stroke-width="2.6"/>'
    for x, y, f in ((24, 100, "b"), (84, 100, "b"), (144, 100, "b"), (250, 100, "o"), (310, 100, "b"), (124, 44, "g"), (204, 44, "g")):
        body += f'<circle cx="{x}" cy="{y}" r="9" fill="{FARBE[f][1]}" stroke="currentColor" stroke-width="1.4"/>'
    body += _text(164, 24, "Branch „rabatt-funktion“", size=14, weight=700)
    body += _text(4, 130, "main", "start", 14, 700) + _text(250, 130, "Merge", size=14, weight=700) + _text(115, 130, "Commits", size=13.5)
    return _wrap(W, 138, body, uid)


neu("git-branch", git)
neu("git-ablauf", ablauf, "git clone|Repository kopieren", "git switch -c name|neuen Branch anlegen|g", "git add|Änderungen vormerken", "git commit|Stand lokal speichern|b", "git push|zum Server übertragen|o", w=300)
neu("compiler-linker", ablauf, "Quellcode (.c)|vom Menschen geschrieben", "Compiler|übersetzt, meldet Syntaxfehler|b", "Objektdateien (.o)|Maschinencode in Teilen", "Linker|verbindet Teile und Bibliotheken|o", "ausführbares Programm||g", w=300)
neu("java-jvm", ablauf, "Quellcode .java", "Compiler javac||b", "Bytecode .class|auf jedem System gleich|o", "JVM mit JIT-Compiler|für jedes Betriebssystem eigene|b", "Maschinencode läuft||g", w=300)
neu("compiler-interpreter", spalten, "Compiler|übersetzt alles vorher|Programm läuft schnell|Syntaxfehler sofort sichtbar|an die Plattform gebunden|C, C++, Rust|b", "Interpreter|führt Zeile für Zeile aus|langsamer|Fehler oft erst beim Lauf|läuft, wo es den Interpreter gibt|Shell-Skripte|g")
neu("debugging", ablauf, "Reproduzieren|Mit welcher Eingabe?", "Eingrenzen|Meldung, Zeile, Log lesen|b", "Vermutung aufstellen", "Prüfen|Haltepunkt, Werte ansehen|o", "Beheben|nur eine Änderung auf einmal|g", "Erneut testen, dokumentieren", w=300, nr=True)
neu("trace-gerade", tabelle, [0.7, 0.9, 1.1, 1], "i|i MOD 2|= 0 ?|summe", "–|–|–|0", "1|1|falsch|0", "2|0|wahr|2", "3|1|falsch|2", "4|0|wahr|6", "5|1|falsch|6")
neu("trace-max", tabelle, [0.6, 1.1, 1.3, 0.9], "i|werte[i]|> max ?|max", "–|–|–|4", "1|9|wahr|9", "2|2|falsch|9", "3|7|falsch|9")
neu("trace-ggt", tabelle, [1.2, 1, 0.8, 0.8], "b <> 0 ?|rest|a|b", "–|–|20|12", "wahr|8|12|8", "wahr|4|8|4", "wahr|0|4|0", "falsch|–|4|0")


# 4.8 Datenbanken
def schluessel(uid) -> str:
    """Primär- und Fremdschlüssel an zwei Tabellen."""
    def tab(x, y, ws, zeilen, rot, gruen):
        out = ""
        for r, z in enumerate(zeilen):
            xx = x
            for k, (t, w) in enumerate(zip(z, ws)):
                f = FARBE["b" if r == 0 else "o" if k == rot else "g" if k == gruen else ""][0]
                out += _rect(xx, y + r * 26, w, 26, fill=f, rx=0, width=1) + _text(xx + w / 2, y + r * 26 + 18, t, size=13.5, weight=700 if r == 0 else None)
                xx += w
        return out
    body = _text(4, 14, "Kunde", "start", 14.5, 700) + tab(4, 20, (92, 80, 70), (("KundenNr", "Name", "Ort"), ("1", "Demir", "Köln"), ("2", "Novak", "Bonn")), 0, -1)
    body += _text(4, 134, "Bestellung", "start", 14.5, 700) + tab(4, 140, (92, 104, 92), (("BestellNr", "Datum", "KundenNr"), ("101", "02.03.", "1"), ("102", "05.03.", "1"), ("103", "09.03.", "2")), 0, 2)
    body += f'<polyline points="296,179 320,179 320,120 50,120 50,102" fill="none" stroke="#34c759" stroke-width="2" marker-end="url(#arrow-{uid})"/>'
    body += _text(332, 40, "PK", "end", 14, 700) + _rect(296, 28, 14, 14, rx=2, fill=FARBE["o"][0], stroke="#ff9500") + _text(332, 62, "FK", "end", 14, 700) + _rect(296, 50, 14, 14, rx=2, fill=FARBE["g"][0], stroke="#34c759")
    return _wrap(W, 250, body, uid)


neu("schluessel", schluessel)
neu("anomalien", schichten, [1, 1.9], "Einfügen|neuer Kunde ohne Bestellung lässt sich nicht speichern|b", "Ändern|Umzug: mehrere Zeilen müssen geändert werden|o", "Löschen|mit der letzten Bestellung verschwindet der Kunde|r", kopf="Anomalie|Problem")
neu("normalformen", ablauf, "1. Normalform|ein Wert je Feld (atomar)|b", "2. Normalform|abhängig vom ganzen Schlüssel, keine Teilabhängigkeit|o", "3. Normalform|abhängig nur vom Schlüssel, nicht über andere Felder|g", w=320)


def normal_tabellen(uid) -> str:
    """Ergebnis der Normalisierung: vier Tabellen mit Beziehungen."""
    body = ""
    for x, y, t, z, f in ((4, 4, "Kunde", ["KundenNr", "Name"], "b"), (196, 4, "Bestellung", ["BestellNr", "Datum", "KundenNr (FK)"], "b"),
                          (4, 130, "Artikel", ["ArtikelNr", "Bezeichnung"], "g"), (196, 130, "Position", ["BestellNr (FK)", "ArtikelNr (FK)", "Menge"], "o")):
        body += _rect(x, y, 140, 28, stroke=FARBE[f][1], fill=FARBE[f][0], rx=4) + _text(x + 70, y + 19, t, size=14.5, weight=700)
        body += _rect(x, y + 28, 140, len(z) * 20 + 8, stroke=FARBE[f][1], fill="rgba(127,127,127,0.06)", rx=4)
        for i, s in enumerate(z):
            pk = i == 0 or (t == "Position" and i == 1)
            body += _text(x + 10, y + 46 + i * 20, s, "start", 13.5, 700 if pk else None)
            if pk:
                body += _line(x + 10, y + 49 + i * 20, x + 10 + _tw(s, 13.5, True) * 0.94, y + 49 + i * 20, width=1.2)
    for x1, y1, x2, y2, a, b in ((144, 40, 196, 40, (148, 34), (184, 34)), (144, 166, 196, 166, (148, 160), (184, 160))):
        body += _line(x1, y1, x2, y2, width=1.6) + _text(a[0] + 4, a[1], "1", size=13.5) + _text(b[0] + 3, b[1], "n", size=13.5)
    body += _line(266, 100, 266, 130, width=1.6) + _text(276, 113, "1", size=13.5) + _text(276, 127, "n", size=13.5)
    return _wrap(W, 232, body, uid)


neu("normal-tabellen", normal_tabellen)
neu("sql-gruppen", schichten, [0.7, 1.2, 1.6], "DDL|Struktur|CREATE, ALTER, DROP|b", "DML|Daten ändern|INSERT, UPDATE, DELETE|o", "DQL|abfragen|SELECT|g", "DCL|Rechte|GRANT, REVOKE|p", kopf="Gruppe|Zweck|Befehle")
neu("sql-ablauf", ablauf, "FROM, JOIN|Tabellen holen und verbinden|b", "WHERE|Zeilen filtern|o", "GROUP BY|Gruppen bilden|b", "HAVING|Gruppen filtern|o", "SELECT|Spalten auswählen und berechnen|g", "ORDER BY|sortieren", "LIMIT|Anzahl begrenzen", w=290, size=14.5, nr=True)
neu("sql-join", spalten, "INNER JOIN|nur Kunden mit Bestellung|Demir – 101|Novak – 103|b", "LEFT JOIN|alle Kunden|Demir – 101|Novak – 103|Weber – NULL|g")


def er_chen(uid) -> str:
    """ER-Modell nach Chen: Kunde erteilt Bestellung."""
    body = _kasten(4, 78, 92, "Kunde", "", "b", 14.5, h=40, rx=0, pad=3)[0] + _kasten(240, 78, 96, "Bestellung", "", "b", 14.5, h=40, rx=0, pad=3)[0]
    body += _raute(168, 98, 98, 62, ["erteilt"]) + _line(96, 98, 119, 98, width=1.8) + _line(217, 98, 240, 98, width=1.8)
    body += _text(107, 90, "1", size=15, weight=700) + _text(229, 90, "n", size=15, weight=700)
    for x, y, t, zx, zy, u in ((50, 22, "KundenNr", 50, 78, 1), (50, 176, "Name", 50, 118, 0), (284, 22, "BestellNr", 284, 78, 1), (284, 176, "Datum", 284, 118, 0)):
        body += _ellipse(x, y, 46, 18, [t], "g") + _line(x, y + (18 if y < 98 else -18), zx, zy, width=1.5)
        if u:
            body += _line(x - 30, y + 8, x + 30, y + 8, width=1.2)
    body += _text(168, 24, "Ellipse = Attribut", size=13.5) + _text(168, 158, "Raute =", size=13.5) + _text(168, 175, "Beziehung", size=13.5)
    return _wrap(W, 198, body, uid)


neu("er-chen", er_chen)
neu("kardinalitaeten", schichten, [0.6, 1.4, 1.6], "1 : 1|Mitarbeiter – Dienstausweis|Fremdschlüssel in einer Tabelle, eindeutig|", "1 : n|Abteilung – Mitarbeiter|Fremdschlüssel auf der n-Seite|b", "n : m|Schüler – Kurs|eigene Zwischentabelle|o", kopf="Art|Beispiel|in Tabellen")
neu("drei-ebenen", ablauf, "Extern|Was sieht eine Person? (View)|b", "Konzeptionell|Welche Daten gibt es? (Tabellen)|o", "Intern|Wie wird gespeichert? (Dateien, Index)|g", w=320)
neu("transaktion", ablauf, "BEGIN", "Konto 1: − 100 €||o", "Konto 2: + 100 €||o", "Alles geklappt?|ja → COMMIT (speichern)|g", "Fehler?|ROLLBACK (alles zurück)|r", w=300)


# 5.1 Qualität Begriffe
neu("iso-familie", schichten, [0.9, 2], "ISO 9000|Grundlagen und Begriffe|", "ISO 9001|Anforderungen – danach wird zertifiziert|g", "ISO 9004|Leitfaden, Selbstbewertung|", "ISO 19011|Leitfaden für Audits|o", kopf="Norm|Inhalt")
neu("zertifizierung", ablauf, "Voraudit|freiwillige Generalprobe", "Zertifizierungsaudit|Dokumente und Praxis prüfen|b", "Zertifikat|3 Jahre gültig|g", "Überwachungsaudit|jedes Jahr|o", "Rezertifizierung|nach 3 Jahren|b", w=300)
neu("audit-arten", schichten, [1.1, 1.3, 1.3], "intern (1st party)|eigene Mitarbeitende|QM-Beauftragte prüft Support|", "Lieferant (2nd party)|Kunde prüft Lieferanten|Großkunde prüft IT-Dienstleister|o", "extern (3rd party)|unabhängige Stelle|TÜV prüft nach ISO 9001|g", kopf="Audit|Wer prüft?|Beispiel")


# 5.2 Qualität prüfen
neu("pdca", kreis, "PDCA", "Plan|Ist prüfen, Ziel und Konzept|b", "Do|im Kleinen testen|o", "Check|Ergebnis prüfen|p", "Act|für alle einführen, Standard|g", size=14.5, bw=124)
neu("qs-funktionen", ablauf, "Planung|Was wollen wir erreichen? (Soll)|b", "Prüfung|Was haben wir erreicht? (Ist)|o", "Lenkung|Wie reagieren wir auf Abweichungen?|g", w=310)
neu("testprotokoll", tabelle, [1.35, 1.2, 1.2, 1], "Prüfpunkt|Soll|Ist|Status", "Anmeldung|klappt|klappt|✓", "falsches Passwort|abge~lehnt|abge~lehnt|✓", "Testseite|Druck|Treiber fehlt|✗", size=14)


# 6.1 Schutzziele und Datenschutz
def cia(uid) -> str:
    """CIA-Triade als Dreieck mit Maßnahmen."""
    body = f'<polygon points="170,62 70,192 270,192" fill="rgba(127,127,127,0.08)" stroke="currentColor" stroke-width="1.8"/>'
    body += _kasten(70, 4, 200, "Vertraulichkeit", "nur Befugte lesen mit", "b", 15, h=56)[0]
    body += _kasten(2, 200, 164, "Integrität", "nichts wird unbemerkt verändert", "g", 15, h=76)[0]
    body += _kasten(174, 200, 164, "Verfügbarkeit", "nutzbar, wenn man es braucht", "o", 15, h=76)[0]
    body += _text(170, 146, "Informations-", size=14.5, weight=700) + _text(170, 165, "sicherheit", size=14.5, weight=700)
    return _wrap(W, 280, body, uid)


neu("cia", cia)
neu("verfuegbarkeit", balken, "99 %|87.6|87,6 h pro Jahr|r", "99,5 %|43.8|43,8 h|o", "99,9 %|8.76|8,76 h|b", "99,99 %|0.876|0,88 h (53 min)|g")
neu("datenschutz-sicherheit", spalten, "Datenschutz|schützt Menschen|nur personenbezogene Daten|„Dürfen wir das?“|b", "Daten~sicherheit|schützt Daten|alle Daten, auch Pläne|„Sind sie sicher?“|g")
neu("zutritt-zugang-zugriff", ablauf, "Zutritt|Raum betreten – Schloss, Chipkarte|b", "Zugang|System benutzen – Passwort, MFA|o", "Zugriff|Daten lesen oder ändern – Rechte|r", w=310)
neu("isb-dsb", spalten, "ISB|schützt alle Informationen|nach ISMS (BSI, ISO 27001)|steuert Sicherheitsprozess|„Sind unsere Infos sicher?“|o", "DSB|schützt personenbezogene Daten|nach DSGVO und BDSG|berät und überwacht, weisungsfrei|„Dürfen wir das verarbeiten?“|b")
neu("dokumente-sicherheit", pyramide, "Leitlinie|r", "Richtlinien (Policies)|o", "Sicherheitskonzept mit Maßnahmen|b")
neu("dsgvo-grundsaetze", schichten, [1.15, 1.7], "Recht~mäßig, transparent|erlaubt und nachvollziehbar|b", "Zweck~bindung|Lieferadresse nicht für Werbung|b", "Daten~minimierung|nur nötige Felder abfragen|g", "Richtigkeit|falsche Daten korrigieren|g", "Speicher~begrenzung|löschen, wenn nicht mehr nötig|o", "Integrität, Ver~traulich~keit|verschlüsseln, Rechte|o", "Rechen~schafts~pflicht|alles nachweisen können|r")
neu("datenpanne", ablauf, "Panne bemerkt|sofort intern melden|r", "Risiko für Betroffene?|nein → nur dokumentieren", "Aufsichtsbehörde informieren|möglichst binnen 72 Stunden|o", "Hohes Risiko?|ja → auch Betroffene informieren|r", "Dokumentieren, Ursache beheben||g", w=310)
neu("pseudonym-anonym", spalten, "Pseudo~nymisiert|Kunde 4711 statt Demir|mit Schlüssel rückführbar|DSGVO gilt weiter|o", "Anonymi~siert|„Umsatz je Region“|nicht mehr rückführbar|DSGVO gilt nicht|g")
neu("nis2-fristen", zeitstrahl, "Kenntnis|Vorfall entdeckt|r", "24 Stunden|frühe Erstmeldung an das BSI|o", "72 Stunden|Meldung mit erster Bewertung|o", "+ 1 Monat|Abschlussmeldung|g")
neu("bussgelder", schichten, [0.8, 1.2, 1.6], "Stufe 1|10 Mio. € oder 2 %|fehlende TOM, keine Meldung, kein DSB|o", "Stufe 2|20 Mio. € oder 4 %|keine Rechtsgrundlage, Betroffenenrechte verletzt|r", kopf="|bis zu|zum Beispiel")


# 6.2 Schutzbedarf
neu("schutzbedarf-kategorien", schichten, [0.9, 1.3, 1.4], "normal|begrenzt, überschaubar|unter 50.000 €, Ausfall über 24 h hinnehmbar|g", "hoch|beträchtlich|50.000 bis 500.000 €, höchstens 24 h|o", "sehr hoch|existenz~bedrohend|über 500.000 €, höchstens 2 h|r", kopf="Stufe|Schaden|Beispiel")
neu("schutzbedarf-vererbung", ablauf, "Geschäftsprozess|Lohnabrechnung: hoch|r", "Anwendung|Personalverwaltung: hoch|r", "IT-System|PC und Server: hoch|r", "Raum, Netzverbindung|Serverraum: hoch|r", w=300)


def effekte(uid) -> str:
    """Maximum-, Kumulations- und Verteilungseffekt an Servern."""
    body = ""
    for i, (t, apps, erg, f, info) in enumerate((("Maximumprinzip", ("normal", "hoch"), "hoch", "o", "höchster Wert zählt"),
                                               ("Kumulation", ("normal", "normal", "normal"), "hoch", "o", "viele kleine Schäden"),
                                               ("Verteilung", ("Teil von hoch",), "normal", "g", "auf mehrere Server verteilt"))):
        y = 4 + i * 84
        body += _text(4, y + 14, t, "start", 14.5, 700) + _text(336, y + 14, info, "end", 13.5)
        n = len(apps)
        bw = (206 - 6 * (n - 1)) / n
        for k, a in enumerate(apps):
            body += _kasten(4 + k * (bw + 6), y + 24, bw, "", a, {"normal": "g", "hoch": "o"}.get(a, "o"), 15, h=34, pad=3)[0]
        body += _pfeil(212, y + 41, 236, y + 41, uid) + _kasten(240, y + 24, 96, erg, "", f, 15, h=34, pad=3)[0]
    return _wrap(W, 246, body, uid)


neu("schutzbedarf-effekte", effekte)


def risikomatrix(uid) -> str:
    """Risikomatrix nach BSI-Standard 200-3."""
    zeilen = (("existenz-", "bedrohend", "mhss"), ("beträcht-", "lich", "mmhs"), ("begrenzt", "", "ggmh"), ("vernach-", "lässigbar", "gggg"))
    name = {"g": ("gering", "rgba(52,199,89,0.35)"), "m": ("mittel", "rgba(255,204,0,0.38)"), "h": ("hoch", "rgba(255,149,0,0.45)"), "s": ("sehr hoch", "rgba(255,59,48,0.45)")}
    body = ""
    for r, (a, b, w) in enumerate(zeilen):
        y = 22 + r * 44
        body += _text(70, y + (26 if not b else 18), a, "end", 13.5, 700) + (_text(70, y + 34, b, "end", 13.5, 700) if b else "")
        for k, c in enumerate(w):
            body += _rect(76 + k * 65, y, 63, 42, rx=3, fill=name[c][1], width=1) + _text(76 + k * 65 + 31.5, y + 26, name[c][0], size=13.5)
    for k, t in enumerate(("selten", "mittel", "häufig", "sehr häufig")):
        z = t.split(" ")
        for j, p in enumerate(z):
            body += _text(76 + k * 65 + 31.5, 214 + j * 16, p, size=13.5, weight=700)
    body += _text(4, 14, "Schaden ↑", "start", 13.5) + _text(336, 250, "Häufigkeit →", "end", 13.5)
    return _wrap(W, 256, body, uid)


neu("risikomatrix", risikomatrix)
neu("risikooptionen", baum, "Risiko behandeln", ("Vermeiden|r", "alten Dienst abschalten"), ("Reduzieren|o", "MFA, Backup, Verschlüsselung"), ("Übertragen|b", "Cyberversicherung, Dienstleister"), ("Akzeptieren|g", "kurzer Ausfall ist tragbar"))
neu("risikoanalyse", ablauf, "Gefährdungen sammeln|aus der Liste des BSI und per Workshop", "Risiko einschätzen|`Häufigkeit × Schaden`|o", "Risiko behandeln|vermeiden, reduzieren, übertragen, akzeptieren|b", "Restrisiko tragen|Leitung entscheidet und unterschreibt|r", "ins Sicherheitskonzept aufnehmen||g", w=320)


# 6.3 Sicherheitskonzept
neu("bsi-standards", schichten, [0.75, 2], "200-1|ISMS: Wie steuert die Leitung Sicherheit?|", "200-2|Methodik: Basis-, Kern-, Standard-Absicherung|b", "200-3|Risikoanalyse|o", "200-4|Notfallmanagement (BCM)|r", kopf="Standard|Inhalt")
neu("absicherung", spalten, "Basis|alles schnell in der Breite|Einstieg|", "Kern|das Wichtigste zuerst|„Kron~juwelen“|o", "Standard|alles vollständig|vom BSI empfohlen|g", size=14)
neu("grundschutz-ablauf", ablauf, "Strukturanalyse|Was haben wir?", "Schutzbedarf feststellen|Wie wichtig ist es?|b", "Modellierung|passende Bausteine wählen", "Grundschutz-Check|Soll-Ist-Vergleich|o", "Risikoanalyse|nur bei erhöhtem Bedarf|r", "Maßnahmen umsetzen||g", w=310, nr=True)
neu("isms-pdca", kreis, "ISMS", "Plan|Ziele, Leitlinie, Konzept|b", "Do|Maßnahmen umsetzen|o", "Check|Audits, Übungen|p", "Act|Mängel beheben|g", size=14.5, bw=124)
neu("by-design-default", spalten, "Security by Design|sicher gebaut|von Anfang an geplant|Beispiel: Eingaben prüfen|b", "Security by Default|sicher eingestellt|sicher ab Werk|Beispiel: Gastkonto ist aus|g")
neu("need-least", spalten, "Need-to-know|Welche Infos brauche ich?|Support sieht nur Kunden seiner Tickets|b", "Least Privilege|Welche Rechte brauche ich?|Alltag mit Standardkonto, nicht als Admin|o")


def zwiebel(uid) -> str:
    """Defense in Depth: Schutzschichten um die Daten."""
    body = ""
    for r, f in ((132, ""), (104, "b"), (74, "o"), (42, "r")):
        body += f'<circle cx="170" cy="138" r="{r}" fill="{FARBE[f][0]}" stroke="{FARBE[f][1]}" stroke-width="1.6"/>'
    for y, t in ((24, "Schulung"), (52, "Firewall"), (84, "Login, MFA")):
        body += _text(170, y, t, size=13.5, weight=700)
    body += _text(170, 123, "verschlüsselt", size=12.5) + _text(170, 146, "Daten", size=15, weight=700)
    body += _text(170, 290, "Fällt eine Schicht aus, schützen die anderen.", size=14)
    return _wrap(W, 298, body, uid)


neu("defense-in-depth", zwiebel)
neu("on-offboarding", zeitstrahl, "Eintritt|einweisen, Verschwiegenheit unterschreiben|g", "laufend|regelmäßig schulen|b", "Wechsel|alte Rechte entfernen, neue vergeben|o", "Austritt|Konten sperren, Geräte, Schlüssel, Ausweis einziehen|r")


# 6.4 Sicherheitsmaßnahmen
def dmz(uid) -> str:
    """DMZ zwischen zwei Firewalls mit erlaubten und verbotenen Richtungen."""
    body = ""
    for y, t, s, f, h in ((4, "Internet", "", "", 40), (76, "Firewall 1", "", "r", 34),
                          (142, "DMZ", "Webserver, Mailserver", "o", 56), (230, "Firewall 2", "", "r", 34),
                          (296, "LAN", "Clients, Dateien, Datenbanken", "g", 56)):
        body += _kasten(10, y, 226, t, s, f, 15, h=h)[0]
    for y1, y2 in ((44, 74), (110, 140)):
        body += _pfeil(123, y1, 123, y2, uid)
    body += _pfeil(70, 296, 70, 266, uid) + _pfeil(70, 230, 70, 200, uid)
    body += _pfeil(176, 198, 176, 228, uid, stroke=RED, dash=True)
    body += _text(248, 131, "erlaubt:", "start", 13.5, 700) + _text(248, 149, "Dienste der", "start", 13) + _text(248, 166, "Server", "start", 13)
    body += _text(248, 222, "verboten:", "start", 13.5, 700) + _text(248, 240, "von der DMZ", "start", 13) + _text(248, 257, "ins LAN", "start", 13)
    return _wrap(W, 358, body, uid)


neu("dmz", dmz)
neu("firewall-techniken", schichten, [1.25, 0.7, 2], "Paketfilter|3–4|IP, Port, Protokoll je Paket|", "Stateful Inspection|3–4|merkt sich zusätzlich die Verbindung|b", "Application-~Level-~Gateway|7|liest den Inhalt, zum Beispiel HTTP|o", kopf="Technik|Schicht|prüft")
neu("stateful", sequenz, "Client|Firewall|Webserver", "1>2|Anfrage an Port 443", "2>2|merkt sich die Verbindung", "2>3|Anfrage", "3>2|Antwort", "2>1|passt, darf durch", "3-->2|neue Verbindung: blockiert")
neu("drop-reject", spalten, "DROP|Paket wird still verworfen|Absender erfährt nichts|r", "REJECT|Paket wird verworfen|Absender bekommt eine Ablehnung|o")
neu("firewall-arten", spalten, "Netzwerk-Firewall|eigenes Gerät|schützt das ganze Netz|sieht keinen Verkehr im LAN|b", "Personal Firewall|Software auf dem PC|schützt nur diesen PC|kennt die Programme|o")
neu("virus-wurm-trojaner", spalten, "Virus|braucht eine Wirts~datei|Nutzer startet sie|r", "Wurm|eigen~ständig|verbreitet sich selbst im Netz|o", "Trojaner|tarnt sich als nützlich|verbreitet sich nicht selbst|p", size=13.5)
neu("ransomware", ablauf, "Infektion|Mail-Anhang, Link oder Lücke", "Daten kopieren|Double Extortion|o", "Daten verschlüsseln|auch Netzlaufwerke und Backups|r", "Erpressung|Lösegeld gegen Schlüssel|r", w=300)
neu("infektion", ablauf, "Gerät vom Netz trennen|Kabel ziehen, WLAN aus|r", "Melden|IT-Support anrufen|r", "Untersuchen|aktueller Virenscanner|o", "Neu aufsetzen|System komplett neu installieren|b", "Daten zurückspielen|aus einem sauberen Backup|b", "Passwörter ändern, Anzeige erstatten||g", w=320, nr=True)
neu("virenscan", schichten, [1.1, 2], "Signatur|vergleicht mit bekannten Mustern|b", "Heuristik|sucht verdächtige Merkmale im Code|o", "Verhalten|beobachtet das laufende Programm|o", "Sandbox|startet die Datei abgeschottet|p", kopf="Verfahren|Arbeitsweise")


def _schloss(x, y, farbe, text):
    """Kleiner Schlüssel mit Beschriftung."""
    c = FARBE[farbe][1]
    body = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="none" stroke="{c}" stroke-width="3"/>'
    body += _line(x + 7, y, x + 28, y, c, 3) + _line(x + 21, y, x + 21, y + 7, c, 3) + _line(x + 28, y, x + 28, y + 7, c, 3)
    return body + _text(x + 38, y + 5, text, "start", 13.5, 700)


def krypto(uid, oben, unten) -> str:
    """Klartext -> Geheimtext -> Klartext mit den benutzten Schlüsseln. Schlüssel = "Text|farbe"."""
    body = _kasten(30, 4, 190, "Klartext", "„Hallo“", "", 15)[0]
    body += _kasten(30, 128, 190, "Geheimtext", "„x8#kQ“", "p", 15)[0]
    body += _kasten(30, 252, 190, "Klartext", "„Hallo“", "", 15)[0]
    for y, (t, f), wort in ((62, oben.split("|"), "verschlüsseln"), (186, unten.split("|"), "entschlüsseln")):
        body += _pfeil(60, y, 60, y + 62, uid)
        body += _text(78, y + 24, wort, "start", 13.5)
        body += _schloss(86, y + 44, f, t)
    return _wrap(W, 310, body, uid)


neu("symmetrisch", krypto, "gemeinsamer Schlüssel|g", "derselbe Schlüssel|g")
neu("asymmetrisch", krypto, "öffentlich (Empfänger)|b", "privat (Empfänger)|r")
neu("hybrid", ablauf, "Sitzungsschlüssel erzeugen|zufällig, symmetrisch|g", "Daten verschlüsseln|mit dem Sitzungsschlüssel (schnell)|g", "Sitzungsschlüssel verschlüsseln|mit dem öffentlichen Schlüssel des Empfängers|b", "Beides senden", "Empfänger entschlüsselt|erst den Sitzungsschlüssel mit seinem privaten Schlüssel, dann die Daten|r", w=320, nr=True)
neu("verschluesselungs-vergleich", schichten, [1.2, 1.2, 1.4], "Schlüssel|einer, geheim|Paar: öffentlich + privat|", "Tempo|schnell|langsam|", "Problem|sicherer Schlüssel~austausch|Echtheit des öffentlichen Schlüssels|", "Beispiele|AES, ChaCha|RSA, ECC|", kopf="|symmetrisch|asymmetrisch", size=13.5)
neu("hash-vergleich", schichten, [1.15, 1, 1.35], "Hash|keiner|nein|", "Verschlüsselung|ja|ja, mit Schlüssel|b", "Signatur|privat signiert, öffentlich prüft|nur Prüfung|o", kopf="|Schlüssel|umkehrbar?", size=13.5)
neu("pruefsumme", ablauf, "Datei herunterladen||", "Hashwert selbst berechnen|Get-FileHash setup.exe|b", "Mit dem Wert auf der Webseite vergleichen||b", "Gleich = unverändert|verschieden = nicht öffnen|g", w=310, nr=True)


def salt(uid) -> str:
    """Gleiches Passwort, verschiedene Salts, verschiedene Hashwerte."""
    body = _text(60, 18, "Passwort", size=14, weight=700) + _text(168, 18, "Salt", size=14, weight=700)
    body += _text(278, 18, "Hash", size=14, weight=700)
    for y, n, s, h in ((28, "Anna", "a1f9", "697b2c…"), (104, "Ben", "7c2e", "f092f9…")):
        body += _kasten(4, y, 116, n, "Sommer2026", "", 14, h=54)[0]
        body += _text(130, y + 33, "+", size=16, weight=700)
        body += _kasten(140, y, 62, s, "", "o", 14, h=54)[0]
        body += _pfeil(204, y + 27, 226, y + 27, uid)
        body += _kasten(230, y, 106, h, "", "b", 14, h=54)[0]
    body += _text(170, 182, "gleiches Passwort, verschiedene Hashwerte", size=14)
    return _wrap(W, 192, body, uid)


neu("salt", salt)


def signatur(uid) -> str:
    """Signieren beim Absender, Prüfen beim Empfänger."""
    body = _text(84, 16, "Absender signiert", size=14.5, weight=700) + _text(256, 16, "Empfänger prüft", size=14.5, weight=700)
    for x, teile in ((4, (("Nachricht", "", ""), ("Hashwert", "berechnen", "o"), ("Signatur", "mit eigenem privaten Schlüssel", "r"))),
                     (176, (("Nachricht + Signatur", "", ""), ("Hashwert", "selbst berechnen", "o"), ("Vergleich", "mit öffentlichem Schlüssel des Absenders", "b")))):
        for i, (t, s, f) in enumerate(teile):
            y = (28, 98, 172)[i]
            body += _kasten(x, y, 160, t, s, f, 14, h=(46, 50, 76)[i], pad=6)[0]
            if i:
                body += _pfeil(x + 80, (74, 148)[i - 1], x + 80, y - 2, uid)
    body += _text(170, 272, "Passt es: unverändert und vom Absender", size=14, weight=700)
    return _wrap(W, 280, body, uid)


neu("signatur", signatur)
neu("signieren-verschluesseln", matrix, "Verschlüsseln|Signieren", "Absender|Empfänger|Schutzziel", "öffentlicher Schlüssel|des Empfängers", "privater Schlüssel|des Absenders", "privater Schlüssel|des Empfängers", "öffentlicher Schlüssel|des Absenders", "Vertraulichkeit", "Integrität, Authentizität", size=14, lw=80)
neu("vertrauenskette", ablauf, "Root-CA|Wurzelzertifikat, im Browser hinterlegt|g", "Intermediate-CA|von der Root-CA signiert|b", "Serverzertifikat|www.beispiel.de, von der Intermediate-CA signiert|o", w=320)
neu("pki", ablauf, "Antrag (CSR)|öffentlicher Schlüssel und Angaben|", "Registrierungsstelle (RA)|prüft die Identität|o", "Zertifizierungsstelle (CA)|signiert das Zertifikat|b", "Zertifikat im Einsatz|zum Beispiel HTTPS|g", "Sperrliste (CRL) oder OCSP|zeigt, was zurückgezogen wurde|r", w=320)
neu("tls-zertifikate", schichten, [0.6, 2.2], "DV|nur Kontrolle über die Domain|", "OV|zusätzlich der Firmenname|b", "EV|strengste Prüfung des Inhabers|g", kopf="Stufe|Die CA prüft", size=14)
neu("eidas", schichten, [1.2, 2], "einfach|Name unter der E-Mail, Scan der Unterschrift|", "fort~geschritten|kryptografische Signatur, zum Beispiel PGP|b", "qualifiziert (QES)|ersetzt die Unterschrift auf Papier|g", kopf="Stufe|Beispiel, Wirkung", size=14)
neu("anmeldung", ablauf, "Identifikation|Ich bin Anna. (Benutzername)|", "Authentisierung|Anna weist es nach: Passwort, Chipkarte|b", "Authentifizierung|Das System prüft den Nachweis.|o", "Autorisierung|Das System gibt Rechte frei: Was darf Anna?|g", w=330, nr=True)
neu("faktoren", spalten, "Wissen|Passwort|PIN|Sicher~heits~frage|b", "Besitz|Chip~karte|Smart~phone|Token|o", "Biometrie|Finger~abdruck|Gesicht|Stimme|g", size=14)
neu("sso", baum, "Einmal anmelden beim Identity Provider", ("Token|b", "E-Mail", "Ticketsystem", "Wiki", "Zeiterfassung"))
neu("passkey", sequenz, "Smartphone|Online-Dienst", "1>1|privater Schlüssel bleibt im Gerät", "2>1|zufällige Aufgabe", "1>1|Fingerabdruck gibt frei", "1>2|signierte Antwort", "2>2|prüft mit öffentlichem Schlüssel")


def sicherungsarten(uid) -> str:
    """Wochenplan: was an jedem Tag gesichert wird (20 GB Änderung pro Tag)."""
    tage = ("Fr", "Mo", "Di", "Mi", "Do")
    body = ""
    for k, (titel, f, bloecke) in enumerate((("Inkrementell: seit der letzten Sicherung", "b", (0, 1, 1, 1, 1)),
                                             ("Differenziell: seit der letzten Vollsicherung", "o", (0, 1, 2, 3, 4)))):
        y0 = 6 + k * 162
        body += _text(170, y0 + 12, titel, size=14, weight=700)
        boden = y0 + 130
        for i, t in enumerate(tage):
            x = 14 + i * 64
            if i == 0:
                body += _rect(x, boden - 104, 54, 104, stroke=FARBE["g"][1], fill=FARBE["g"][0], rx=4)
                body += _text(x + 27, boden - 48, "Voll", size=14, weight=700)
            for j in range(bloecke[i]):
                body += _rect(x, boden - 22 * (j + 1), 54, 19, stroke=FARBE[f][1], fill=FARBE[f][0], rx=3)
                tag = tage[i] if bloecke == (0, 1, 1, 1, 1) else tage[j + 1]
                body += _text(x + 27, boden - 22 * (j + 1) + 14, tag, size=12.5)
            body += _text(x + 27, boden + 16, t, size=13.5, weight=700)
        body += _line(8, boden + 1, 332, boden + 1)
    return _wrap(W, 322, body, uid)


neu("sicherungsarten", sicherungsarten)
neu("restore-kette", spalten, "Inkrementell|1. Voll (Fr)|2. Inkrement Mo|3. Inkrement Di|4. Inkrement Mi|b", "Differenziell|1. Voll (Fr)|2. Differenz Mi|o")
neu("regel-321", ablauf, "3 Kopien|Original und zwei Sicherungen|b", "2 Medientypen|zum Beispiel Festplatte und Band|o", "1 Kopie außer Haus|schützt vor Brand und Diebstahl|g", w=290)
neu("generationen", schichten, [1.1, 1.3, 1], "Sohn|täglich Mo–Do|4|", "Vater|wöchentlich Fr|4|b", "Großvater|monatlich|12|g", kopf="Generation|Sicherung|Medien", size=14)


def rpo_rto(uid) -> str:
    """Zeitachse: letzte Sicherung - Ausfall - System läuft wieder."""
    body = _line(10, 96, 330, 96, width=2.5)
    for x, f in ((46, "g"), (170, "r"), (294, "g")):
        body += _kreis(x, 96, 9, "", f)
    body += _absatz(46, 112, ["letzte", "Sicherung"], 14) + _absatz(170, 112, ["Ausfall"], 14, bold=True) + _absatz(290, 112, ["läuft", "wieder"], 14)
    for x, t, s, f in ((52, "RPO", "Datenverlust", "o"), (178, "RTO", "Ausfallzeit", "b")):
        body += _kasten(x, 8, 110, t, s, f, 15, h=52, pad=4)[0]
        body += _pfeil(x + 55, 78, x + (6 if t == "RPO" else 104), 78, uid, FARBE[f][1]) + _line(x + 55, 78, x + (104 if t == "RPO" else 6), 78, FARBE[f][1], 1.8)
    return _wrap(W, 156, body, uid)


neu("rpo-rto", rpo_rto)
neu("datensicherungsplan", spalten, "Sichern|Was?|Wie?|Wann?|Wer?|b", "Lagern|Wohin?|Wie lange?|Wie geschützt?|o", "Prüfen|Wie zurück?|Wann getestet?|g", size=14)
neu("usv-klassen", schichten, [1.2, 2], "Offline (VFD)|schaltet bei Ausfall um, bis ca. 10 ms|", "Line-Interactive (VI)|regelt auch Spannung, ca. 2–4 ms|b", "Online (VFI)|Strom läuft immer über den Wandler, ohne Unterbrechung|g", kopf="Bauart|Verhalten", size=14)
neu("schutz-wovor", schichten, [0.9, 1.5, 1.5], "Backup|Defekt, Löschen, Ransomware|Daten seit der letzten Sicherung|g", "RAID|Ausfall einer Platte|Löschen, Ransomware|b", "Snapshot|Fehler seit dem Snapshot|Ausfall des Speichers|o", "USV|Strom~ausfall|Defekt, Malware|", kopf="|schützt vor|schützt nicht vor", size=13.5)
neu("haertung", ablauf, "Bedarf klären|Programme, Dienste, Ports|", "Backup anlegen||b", "Aktualisieren, Unnötiges entfernen||b", "Konten und Rechte einschränken||b", "Testen|Laufen alle nötigen Programme?|o", "Dokumentieren, als Vorlage ausrollen||g", "Regelmäßig prüfen||g", w=320, nr=True)


# 7 Auftragsabschluss
neu("vertragsarten", schichten, [1, 1.7, 1.4], "Kauf|Sache und Eigentum|Notebook|", "Miete|Nutzung auf Zeit|Server im Monatsabo|", "Leasing|Nutzung gegen Raten|Kopierer, Notebooks|", "Dienst|Tätigkeit|Beratung, Schulung|b", "Werk|fertiges Ergebnis|Webseite, App|o", "Lizenz|Nutzungs~recht|Software|g", kopf="Vertrag|geschuldet|Beispiel", size=13.5)
neu("dienst-werk", spalten, "Dienstvertrag|Arbeit, kein Erfolg|Geld nach Zeit|keine Abnahme|§ 611 BGB|b", "Werkvertrag|fertiges Ergebnis|Geld nach Abnahme|Abnahme nötig|§ 631 BGB|o")
neu("vertragsstoerungen", baum, "Vertragsstörung", ("Verkäufer verursacht|r", "Mangelhafte Lieferung", "Lieferverzug", "Unmöglichkeit"), ("Käufer verursacht|o", "Zahlungsverzug", "Annahmeverzug"))
neu("mahnverfahren", ablauf, "Zahlungserinnerung|freundlich|", "Mahnung|neue Frist, Folgen nennen|o", "Mahnbescheid|vom Gericht auf Antrag|r", "Vollstreckungsbescheid|wenn kein Widerspruch kommt|r", "Zwangsvollstreckung|Gerichtsvollzieher, Kontopfändung|r", w=310, nr=True)
neu("lieferverzug-rechte", ablauf, "Lieferung fällig und gemahnt|Mahnung entfällt bei festem Kalendertermin|", "Weiter auf Lieferung bestehen|plus Ersatz des Verzugsschadens|b", "Nachfrist setzen|angemessen, zum Beispiel 10 Tage|o", "Rücktritt und/oder Schadensersatz|Schadensersatz nur bei Verschulden|r", w=320)
neu("widerruf", zeitstrahl, "Tag 0|Ware kommt an, Belehrung liegt vor|b", "bis Tag 14|Widerruf absenden, ohne Grund|o", "+ 14 Tage|Ware zurück, Geld zurück samt Standard~versand|g", lw=96)
neu("sla-zeiten", zeitstrahl, "8:00|Störung gemeldet|r", "8:30|Erste Antwort = Reaktionszeit 30 min|o", "11:00|Dienst läuft = Wiederherstellungs~zeit 3 h|g")

neu("leitbild", ablauf, "Vision|Wohin wollen wir?|b", "Mission|Wofür sind wir da?|b", "Werte|Wie handeln wir?|b", "Unternehmensziele|messbar, zum Beispiel 10 % mehr Umsatz|g", w=300)
neu("zielarten", spalten, "Öko~nomisch|Gewinn|Umsatz|Liquidität|b", "Sozial|sichere Arbeits~plätze|Weiter~bildung|o", "Öko~logisch|Energie sparen|Geräte länger nutzen|g", size=13.5)
neu("zielbeziehungen", schichten, [1, 1.9], "Harmonie|Schulung → weniger Fehler → mehr Gewinn|g", "Neutralität|neues Logo und Lagerumbau|", "Konflikt|Kosten senken gegen Umweltschutz|r", kopf="Beziehung|Beispiel")

neu("make-or-buy", spalten, "Selbst machen|volle Kontrolle|Daten bleiben im Haus|eigenes Personal nötig|b", "Outsourcing|Fachwissen einkaufen|planbare Kosten|abhängig vom Anbieter|o")


def betrieb(uid) -> str:
    """Wer stellt was: On-Premises, Housing, Hosting, SaaS."""
    sp = ("On-Prem.", "Housing", "Hosting", "SaaS")
    ze = (("Anwendung", "kkka"), ("Server", "kkaa"), ("Raum", "kaaa"))
    body = ""
    for i, s in enumerate(sp):
        body += _text(106 + i * 62 + 1, 16, s, size=13, weight=700)
    for j, (n, wer) in enumerate(ze):
        y = 28 + j * 46
        body += _text(72, y + 25, n, "end", 13)
        for i, w in enumerate(wer):
            f = "b" if w == "k" else "o"
            body += _rect(78 + i * 62 + 1, y, 56, 40, stroke=FARBE[f][1], fill=FARBE[f][0])
            body += _text(106 + i * 62 + 1, y + 25, "Kunde" if w == "k" else "Anbieter", size=12.5)
    return _wrap(W, 168, body, uid)


neu("betriebsmodelle", betrieb)
neu("vorgaben-leistung", schichten, [1, 2.1], "Geld|8.000 € Festpreis, Zahlung in 30 Tagen|g", "Zeit|Umzug am Wochenende, fertig bis Montag 6 Uhr|b", "Ort|beim Kunden, Daten nur in der EU|o", "Technik|Verfügbarkeit 99,9 %, Backup vorher|p", kopf="Vorgabe|Beispiel Server-Umzug")
neu("preismodelle", schichten, [1.1, 1.5, 1.3], "Festpreis|klar beschriebene Leistung|Anbieter|o", "Nach Aufwand|Umfang noch unklar|Kunde|b", "Pauschale|laufende Wartung|eher Anbieter|", "Pay-per-Use|Cloud, Last schwankt|Kunde|g", kopf="Modell|passt bei|Risiko hat", size=13.5)


def _org(x, y, t, f="", w=54):
    return _rect(x - w / 2, y, w, 26, stroke=FARBE[f][1], fill=FARBE[f][0], rx=5) + _text(x, y + 18, t, size=12.5, weight=700)


def einlinie(uid) -> str:
    """Einlinien- und Mehrliniensystem nebeneinander."""
    body = _text(82, 16, "Einlinie", size=15, weight=700) + _text(258, 16, "Mehrlinie", size=15, weight=700)
    for a, b in ((82, 44), (82, 120)):
        body += _line(a, 56, b, 88)
    for a, b in ((44, 24), (44, 64), (120, 100), (120, 140)):
        body += _line(a, 114, b, 146)
    body += _org(82, 30, "Chef", "b", 60) + _org(44, 88, "IT", "o") + _org(120, 88, "Vertrieb", "o", 62)
    for x in (24, 64, 100, 140):
        body += _kreis(x, 155, 10, "", "g")
    for a in (200, 258, 316):
        for b in (214, 258, 302):
            body += _line(a, 56, b, 146, width=1.1)
    for x, t in ((200, "Netz"), (258, "Software"), (316, "Recht")):
        body += _org(x, 30, t, "o", {"Software": 64}.get(t, 44))
    for x in (214, 258, 302):
        body += _kreis(x, 155, 10, "", "g")
    body += _text(82, 188, "1 Vorgesetzter", size=14) + _text(258, 188, "mehrere Vorgesetzte", size=14)
    return _wrap(W, 196, body, uid)


neu("einlinie-mehrlinie", einlinie)


def stablinie(uid) -> str:
    """Stabsstelle neben der Linie."""
    body = _line(110, 36, 110, 92) + _line(110, 62, 214, 62, width=1.5)
    body += _line(50, 92, 170, 92) + _line(50, 92, 50, 104) + _line(170, 92, 170, 104)
    body += _kasten(50, 4, 120, "Leitung", "", "b", 15, h=34)[0]
    body += _kasten(214, 38, 122, "Stabsstelle", "Datenschutz", "p", 14, h=48, pad=4)[0]
    body += _kasten(4, 104, 96, "IT", "", "o", 15, h=34)[0] + _kasten(122, 104, 96, "Vertrieb", "", "o", 15, h=34)[0]
    body += _text(170, 164, "berät die Leitung, gibt aber keine Anweisungen", size=14)
    return _wrap(W, 172, body, uid)


neu("stablinie", stablinie)


def matrixorg(uid) -> str:
    """Matrixorganisation: Abteilungen mal Projekte."""
    body = ""
    for i, t in enumerate(("Entwicklung", "Netzwerk")):
        body += _line(152 + i * 124, 40, 152 + i * 124, 176, FARBE["o"][1], 2)
        body += _kasten(96 + i * 124, 4, 112, t, "", "o", 14, h=36)[0]
    for j, t in enumerate(("Projekt A", "Projekt B")):
        y = 60 + j * 66
        body += _line(84, y + 25, 276, y + 25, FARBE["b"][1], 2)
        body += _kasten(2, y, 82, t, "", "b", 14, h=50, pad=4)[0]
        for i, n in enumerate((("Anna", "Ben"), ("Cem", "Dana"))[j]):
            body += f'<rect x="{118 + i * 124}" y="{y + 8}" width="68" height="34" rx="17" fill="var(--bg,#2c2c2e)" stroke="none"/>'
            body += _rect(118 + i * 124, y + 8, 68, 34, stroke=FARBE["g"][1], fill=FARBE["g"][0], rx=17)
            body += _text(152 + i * 124, y + 30, n, size=14, weight=700)
    body += _text(170, 200, "Anna hat zwei Vorgesetzte", size=14)
    return _wrap(W, 208, body, uid)


neu("matrixorganisation", matrixorg)
neu("raci", schichten, [0.4, 1.3, 2], "R|Responsible|führt aus|b", "A|Accountable|verantwortet und entscheidet|r", "C|Consulted|wird vorher gefragt|o", "I|Informed|wird informiert|", kopf="|Rolle|Aufgabe")
neu("change-request", ablauf, "Wunsch aufschreiben|Was soll anders werden?|", "Folgen bewerten|Aufwand, Kosten, Termin|o", "Schriftlich freigeben|Kunde entscheidet|b", "Plan und Vertrag anpassen||g", "Umsetzen||g", w=290, nr=True)
neu("rechtsformen", baum, "Wer haftet?", ("Privatvermögen haftet mit|r", "e. K. (Einzelunternehmen)", "GbR, OHG: alle", "KG: nur der Komplementär voll"), ("Nur das Gesellschaftsvermögen|g", "GmbH ab 25.000 €", "UG ab 1 €", "AG ab 50.000 €"))
neu("prokura", schichten, [1.2, 1.4, 1.5], "Unterschrift|ppa.|i. V.|", "Umfang|fast alle Geschäfte|übliche Geschäfte|", "Handels~register|ja|nein|", "Darlehen aufnehmen|erlaubt|nur mit Extra-Befugnis|", kopf="|Prokura|Vollmacht", size=13.5)

neu("lewin", ablauf, "1. Unfreeze – Auftauen|erklären, warum sich etwas ändern muss|b", "2. Change – Verändern|Neues einführen, schulen, ausprobieren|o", "3. Refreeze – Einfrieren|Neues zur Gewohnheit machen|g", w=320)
neu("change-umsetzung", ablauf, "Ist-Analyse|Was läuft schlecht?|", "Soll festlegen|SMARTes Ziel|b", "Betroffene einbinden|Warum? Was ändert sich?|o", "Pilotphase|erst eine Abteilung|o", "Roll-out mit Schulung|dann alle|g", "Erfolg prüfen|Kennzahlen, Feedback|g", w=290, nr=True)


def streich(uid) -> str:
    """7-Phasen-Modell nach Streich: gefühlte Kompetenz über der Zeit."""
    pk = ((34, 96), (78, 44), (122, 84), (166, 132), (212, 104), (258, 70), (306, 30))
    body = _line(12, 8, 12, 156) + _pfeil(12, 156, 332, 156, uid)
    body += _text(18, 18, "gefühlte Kompetenz", "start", 13) + _text(330, 174, "Zeit", "end", 13)
    d = f"M{pk[0][0]},{pk[0][1]}"
    for (x1, y1), (x2, y2) in zip(pk, pk[1:]):
        m = (x1 + x2) / 2
        d += f" C{m},{y1} {m},{y2} {x2},{y2}"
    body += f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
    farben = ("r", "r", "o", "o", "b", "b", "g")
    for i, (x, y) in enumerate(pk):
        body += f'<circle cx="{x}" cy="{y}" r="12" fill="var(--bg,#2c2c2e)"/>' + _kreis(x, y, 12, str(i + 1), farben[i], 13.5)
    for i, t in enumerate(("Schock", "Verneinung", "Einsicht", "Akzeptanz", "Ausprobieren", "Erkenntnis", "Integration")):
        x, y = (20, 200 + i * 22) if i < 4 else (180, 200 + (i - 4) * 22)
        body += _text(x, y, f"{i + 1}  {t}", "start", 14)
    return _wrap(W, 276, body, uid)


neu("streich", streich)
neu("haltungen", schichten, [1.05, 1.5, 1.7], "Promotor|treibt voran|als Vorbild einsetzen|g", "Skeptiker|zweifelt sachlich|Fakten, Testlauf|b", "Bremser|verzögert aus Sorge|Einzelgespräch, Hilfe|o", "Wider~ständler|lehnt offen ab|ernst nehmen, Grenzen|r", kopf="Typ|Haltung|Umgang", size=13.5)
neu("schulungsablauf", ablauf, "Bedarf ermitteln|Was können die Leute, was brauchen sie?|", "Planen|Zielgruppe, Methode, Termin|b", "Durchführen|vor dem Start des Systems|o", "Erfolg prüfen|Übung, Feedback, weniger Tickets|g", w=320, nr=True)

neu("uebergabe", ablauf, "Eigener Abschlusstest|Testprotokoll|", "Abnahmetest mit dem Kunden|gegen die Abnahmekriterien|b", "Leistung und Dokumente übergeben|Zugangsdaten sicher|b", "Einweisen|Anwender und Admins|o", "Abnahmeprotokoll unterschreiben||g", "Rechnung stellen, Support beginnt||g", w=320, nr=True)
neu("abnahme-folgen", baum, "Abnahme erklärt", ("Rechtsfolgen|b", "Rechnung wird fällig", "Gewährleistungsfrist beginnt", "Gefahr geht auf den Kunden über", "Kunde muss Mängel beweisen"))
neu("maengelarten", schichten, [1.3, 2], "Schlecht~leistung|Display hat Pixelfehler|r", "Minder~lieferung|8 statt 10 Notebooks|o", "Falsch~lieferung|Modell B statt Modell A|b", kopf="Mangel|Beispiel")
neu("maengelrechte", ablauf, "1. Nacherfüllung|Reparatur oder Ersatz, immer zuerst|b", "Frist erfolglos abgelaufen||", "2. Rücktritt oder Minderung|Geld zurück oder Preis senken|o", "zusätzlich: Schadensersatz|nur bei Verschulden|r", w=320)
neu("rechnungspruefung", schichten, [1.1, 2], "sachlich|Stimmen Menge, Qualität und Preis mit Bestellung und Lieferschein?|b", "rechnerisch|Stimmen Summe, Rabatt und Umsatzsteuer?|o", "formal|Sind alle Pflichtangaben da?|p", kopf="Prüfung|Frage")
neu("e-rechnung", schichten, [1.1, 1.5, 1.1], "XRechnung|nur XML|ja|g", "ZUGFeRD|PDF mit XML|ja|g", "PDF per Mail|nur Bild für Menschen|nein|r", "Papier|–|nein|r", kopf="Format|Aufbau|E-Rechnung?")

neu("vor-nachkalkulation", balken, "Vorkalkulation|5940|5.940 €|b", "Nachkalkulation|7051|7.051 €|r", "Festpreis|6534|6.534 €|g")
neu("start-stop", spalten, "Start|Was fangen wir an?|Testdaten früher anlegen|g", "Stop|Womit hören wir auf?|Absprachen nur am Telefon|r", "Con~tinue|Was behalten wir?|tägliches Kurz~treffen|b", size=13.5)
neu("cross-up", spalten, "Cross-Selling|passende Ergänzung|Server → dazu Backup-Lösung|b", "Upselling|bessere Variante|Basis-Support → Support 24/7|o")
