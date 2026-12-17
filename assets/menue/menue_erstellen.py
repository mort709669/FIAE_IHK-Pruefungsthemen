"""Erzeugt die Menükarten der README als SVG.

Titel und Untertitel liest das Skript aus den alt-Texten der README ("Titel: Untertitel").
Nach einer Änderung dort also nur neu starten:  python assets/menue/menue_erstellen.py

Das Symbol rechts zeigt, was beim Antippen passiert. Es ergibt sich aus dem Link:
  Pfeil nach rechts       öffnet eine Seite im Repository
  Pfeil nach unten        springt auf derselben Seite
  Pfeil schräg nach oben  führt zu einer anderen Website
  Winkel nach unten       klappt einen Abschnitt auf (Grafik in <summary>)

Die Hinweisbanner (hinweis*.svg) sind keine Links und haben deshalb kein Symbol. Der alt-Text besteht aus dem Titel und
zwei oder vier Sätzen: Die Hälfte bildet je einen Absatz, am PC nebeneinander, am Handy untereinander.

Jede Karte ist dunkel und schaltet im hellen Design selbst auf helle Farben um.
"""
import re
import sys
from html import escape, unescape
from pathlib import Path
from textwrap import wrap

HIER = Path(__file__).resolve().parent
README = HIER.parent.parent / "README.md"
BLAU, GRUEN, ORANGE, LILA, VIOLETT = "#2f9bff", "#2fd08a", "#ff9a1f", "#c06bff", "#9370db"
# Dateiname: (Symbol, Farbe des Balkens)
KARTEN = {
    "start_thema": ("📖", BLAU), "start_zusammenhaenge": ("🗺️", GRUEN), "start_karten": ("🃏", ORANGE),
    "start_neu": ("🆕", LILA), "start_uebungen": ("🧮", BLAU), "start_anki": ("💡", ORANGE),
    "anki_pc": ("💻", ORANGE), "anki_iphone": ("📱", ORANGE), "anki_play": ("📱", ORANGE), "anki_fdroid": ("📱", ORANGE),
    "anki_import": ("📥", ORANGE),
    "klappe_wichtig": ("⭐", None), "klappe_kurz": ("📝", None), "klappe_diagramm": ("🃏", None), "klappe_bauen": ("🛠️", None),
}
# Dateiname: Symbol, Farbe des Balkens, dann Fläche, Rand und Titel als (dunkel, hell)
BANNER = {
    "hinweis": ("⚠️", ORANGE, ("#2a2114", "#fff6e5"), ("#5e4619", "#ecd09a"), ("#ffc266", "#8a5200")),
}
THEMEN = {"1": "📅", "2": "💬", "3": "💻", "4": "🛠️", "5": "✅", "6": "🔒", "7": "🤝"}
PFEILE = {
    "seite": "M343 {a} l7 7 l-7 7",
    "runter": "M345 {b} v14 m-6 -6 l6 6 l6 -6",
    "extern": "M340 {d} l10 -10 m-8 0 h8 v8",
}
HELL = ("@media (prefers-color-scheme: light) { .flaeche { fill: #f7f7fa; stroke: #d5d5de } .text { fill: #3a3a44 } "
        ".leise { fill: #6b6b76 } .akzent { fill: #6f4fc0 } .pfeil { stroke: #6b6b76 } }")
STRICH = 'fill="none" stroke="#9a9aa6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def svg(groesse, alt, stil, zeilen):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" {groesse} font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img">',
                      f"  <title>{escape(alt)}</title>", f"  <style>{stil}</style>", *("  " + z for z in zeilen), "</svg>", ""])


def rahmen(h, farbe):
    return [f'<rect class="flaeche" x="0.5" y="0.5" width="365" height="{h - 1}" rx="8" fill="#1b1b21" stroke="#38383f"/>',
            f'<path d="M8.5 0.5 H5 V{h - 0.5} H8.5 A8 8 0 0 1 0.5 {h - 8.5} V8.5 A8 8 0 0 1 8.5 0.5 Z" fill="{farbe}"/>']


def pfeil_rechts(pfeil, m):
    return f'<path class="pfeil" d="{PFEILE[pfeil].format(a=m - 7, b=m - 7, d=m + 5)}" {STRICH}/>'


def karte(symbol, farbe, alt, pfeil):
    """Große Karte mit farbigem Balken, Titel und Untertitel."""
    titel, _, unter = alt.partition(": ")
    return svg('width="374" height="68" viewBox="0 0 374 68"', alt, HELL, [
        *rahmen(68, farbe),
        f'<text x="18" y="42" font-size="22">{symbol}</text>',
        f'<text class="text" x="58" y="30" font-size="16.5" font-weight="600" fill="#d6d6de">{escape(titel)}</text>',
        f'<text class="leise" x="58" y="51" font-size="14" fill="#9a9aa6">{escape(unter)}</text>',
        pfeil_rechts(pfeil, 34),
    ])


def flach(symbol, farbe, alt, pfeil, zweizeilig):
    """Flache Karte für lange Listen. Zweizeilig steht unten der Untertitel, "wichtig: …" darin farbig."""
    titel, _, unter = alt.partition(": ")
    h = 54 if zweizeilig else 44
    zeilen = [
        *rahmen(h, farbe),
        f'<text x="16" y="{h // 2 + 6}" font-size="17">{symbol}</text>',
        f'<text class="text" x="46" y="{23 if zweizeilig else 27.5}" font-size="15.5" font-weight="600" fill="#d6d6de">{escape(titel)}</text>',
    ]
    if zweizeilig:
        unter, _, wichtig = unter.partition(", wichtig: ")
        zusatz = f'<tspan class="akzent" dx="10" fill="#b7a3ea">wichtig: {escape(wichtig)}</tspan>' if wichtig else ""
        zeilen.append(f'<text class="leise" x="46" y="42" font-size="13" fill="#9a9aa6">{escape(unter.replace(", ", " · "))}{zusatz}</text>')
    return svg(f'width="374" height="{h}" viewBox="0 0 374 {h}"', alt, HELL, [*zeilen, pfeil_rechts(pfeil, h // 2)])


def klappe(symbol, alt):
    """Zeile zum Aufklappen: ohne Balken und ohne feste Breite (kein viewBox)."""
    stil = HELL + " @media (max-width: 480px) { .breit { display: none } }"
    return svg('width="100%" height="44"', alt, stil, [
        '<rect class="flaeche" x="0.5" y="0.5" width="100%" height="43" rx="8" fill="#1b1b21" stroke="#38383f" style="width:calc(100% - 1px)"/>',
        f'<text x="13" y="28.5" font-size="17">{symbol}</text>',
        f'<text class="text" x="44" y="27.5" font-size="15" font-weight="600" fill="#d6d6de">{escape(alt)}</text>',
        '<svg x="100%" overflow="visible"><text class="leise breit" x="-38" y="26.8" font-size="13" text-anchor="end" fill="#9a9aa6">aufklappen</text>'
        f'<path class="pfeil" d="M-28 19 l6 6 l6 -6" {STRICH}/></svg>',
    ])


def knopf(alt):
    """Kleiner Knopf zurück zum Schnelleinstieg."""
    return svg('width="190" height="38" viewBox="0 0 190 38"', alt, HELL, [
        '<rect class="flaeche" x="0.5" y="0.5" width="189" height="37" rx="8" fill="#1b1b21" stroke="#38383f"/>',
        f'<path class="pfeil" d="M20 25 v-12 m-5 5 l5 -5 l5 5" {STRICH}/>',
        f'<text class="text" x="36" y="24" font-size="14" font-weight="600" fill="#d6d6de">{escape(alt)}</text>',
    ])


def banner(name, alt):
    """Hinweisbanner ohne feste Breite (kein viewBox), damit die Schrift am Handy nicht schrumpft."""
    symbol, balken, flaeche, rand, farbe = BANNER[name]
    titel, _, text = alt.partition(": ")
    saetze = re.split(r"(?<=\.) ", text)
    h = len(saetze) // 2
    absaetze = [" ".join(saetze[:h]), " ".join(saetze[h:])]
    stil = (f"@media (prefers-color-scheme: light) {{ .flaeche {{ fill: {flaeche[1]}; stroke: {rand[1]} }} .titel {{ fill: {farbe[1]} }} .text {{ fill: #3a3a44 }} }} "
            "@media (max-width: 720px) { .breit { display: none } .schmal { display: inline } .kopf { transform: none } }")

    def zeilen(absatz, breite, x, y, abstand):
        return "".join(f'<tspan x="{x}" y="{y + i * abstand}">{escape(z)}</tspan>' for i, z in enumerate(wrap(absatz, breite)))

    schmal, y = "", 60
    for absatz in absaetze:
        schmal += zeilen(absatz, 38, 20, y, 18)
        y += len(wrap(absatz, 38)) * 18 + 8
    hoehe = y - 8
    # Am PC ist der Text kürzer als die Grafik, deshalb steht er mittig (k = Grundlinie des Titels)
    k = (hoehe - 36 - 24 * (max(len(wrap(a, 44)) for a in absaetze) - 1)) // 2 + 6
    return svg(f'width="100%" height="{hoehe}"', alt, stil, [
        f'<rect class="flaeche" x="0.5" y="0.5" width="100%" height="{hoehe - 1}" rx="8" fill="{flaeche[0]}" stroke="{rand[0]}" style="width:calc(100% - 1px)"/>',
        f'<path d="M8.5 0.5 H5 V{hoehe - 0.5} H8.5 A8 8 0 0 1 0.5 {hoehe - 8.5} V8.5 A8 8 0 0 1 8.5 0.5 Z" fill="{balken}"/>',
        f'<g class="kopf" transform="translate(6 {k - 32})"><text x="18" y="33" font-size="18">{symbol}</text>'
        f'<text class="titel" x="48" y="32" font-size="17" font-weight="600" fill="{farbe[0]}">{escape(titel)}</text></g>',
        f'<text class="text schmal" display="none" font-size="13" fill="#d6d6de">{schmal}</text>',
        f'<text class="text breit" font-size="15.5" fill="#d6d6de">{zeilen(absaetze[0], 44, 26, k + 36, 24)}</text>',
        f'<svg class="breit" x="51%" overflow="visible"><text class="text" font-size="15.5" fill="#d6d6de">{zeilen(absaetze[1], 44, 0, k + 36, 24)}</text></svg>',
    ])


def main():
    text = README.read_text(encoding="utf-8")
    bilder = re.findall(r'<(a|summary)(?: (?:href|name)="([^"]*)")?>(?:<a name="[^"]*">)?<img src="assets/menue/(\w+)\.svg"[^>]*? alt="([^"]+)"', text)
    hinweise = re.findall(r'<img src="assets/menue/(hinweis\w*)\.svg" width="100%" height="(\d+)" alt="([^"]+)"', text)
    if len(bilder) + len(hinweise) != text.count('src="assets/menue/'):
        sys.exit("Nicht jede Menükarte der README hat die Form <a href><img alt>, <summary><a name><img alt> oder (Banner) <img width height alt>.")
    for tag, link, name, alt in bilder:
        alt = unescape(alt)
        if name == "knopf_oben":
            inhalt = knopf(alt)
        elif tag == "summary":
            inhalt = klappe(KARTEN[name][0], alt)
        else:
            pfeil = "runter" if link.startswith("#") else "extern" if link.startswith("http") else "seite"
            if name.startswith("thema_"):
                inhalt = flach(THEMEN[name[-1]], VIOLETT, alt, pfeil, True)
            elif name.startswith("kurz_"):
                inhalt = flach(THEMEN[name[-1]], BLAU, alt, pfeil, False)
            elif name.startswith("uebung_"):
                inhalt = flach("🧮", GRUEN, alt, pfeil, False)
            else:
                inhalt = karte(*KARTEN[name], alt, pfeil)
        (HIER / f"{name}.svg").write_text(inhalt, encoding="utf-8", newline="\n")
    namen = {b[2] for b in bilder}
    for name, hoehe, alt in hinweise:
        inhalt = banner(name, unescape(alt))
        (HIER / f"{name}.svg").write_text(inhalt, encoding="utf-8", newline="\n")
        namen.add(name)
        neu = re.search(r'height="(\d+)"', inhalt)[1]
        if neu != hoehe:
            print(f'Achtung: In der README bei {name}.svg height="{neu}" eintragen.')
    unbenutzt = {f.stem for f in HIER.glob("*.svg")} - namen
    print(f"{len(namen)} Grafiken erzeugt." + (f" Nicht mehr verwendet: {', '.join(sorted(unbenutzt))}" if unbenutzt else ""))


if __name__ == "__main__":
    main()
