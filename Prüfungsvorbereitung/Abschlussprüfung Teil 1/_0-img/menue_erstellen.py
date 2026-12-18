"""Erzeugt die Menükarten der AP1-Themenübersicht als SVG.

Titel, Anzahl und "wichtig" liest das Skript aus den alt-Texten der Themenübersicht.
Nach einer Änderung dort also nur neu starten:  python menue_erstellen.py

Jede Karte ist dunkel und schaltet im hellen Design selbst auf helle Farben um.
Die Themenzeilen haben keine feste Breite (kein viewBox): Am Handy wandern Anzahl und "wichtig" unter den Titel.
"""
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
UEBERSICHT = HIER.parent / "AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md"
SYMBOLE = {"1": "📅", "2": "💬", "3": "💻", "4": "🛠️", "5": "✅", "6": "🔒", "7": "🤝", "komplettuebersicht": "🗺️",
           "stichwortverzeichnis": "🔎"}
# Je Farbe: (dunkel, hell)
ZEILE = dict(flaeche=("#1b1b21", "#f7f7fa"), rand=("#38383f", "#d5d5de"), text=("#d6d6de", "#3a3a44"),
             leise=("#9a9aa6", "#6b6b76"), akzent=("#b7a3ea", "#6f4fc0"))
KNOPF = dict(flaeche=("#292340", "#efebf9"), rand=("#4b3f74", "#cfc3ec"), text=("#cfc3f2", "#5a3fa6"))


SCHMAL = 480  # bis zu dieser Breite in Pixeln zweizeilig


def svg_datei(titel, groesse, stil, inhalt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {groesse} font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img"><title>{titel}</title>'
            f"<style>{stil}</style>{inhalt}</svg>\n")


def knopf(name, alt):
    """Komplettübersicht und Stichwortverzeichnis: heben sich durch die violette Fläche von den Themenzeilen ab."""
    f = KNOPF
    stil = f"@media (prefers-color-scheme: light){{.flaeche{{fill:{f['flaeche'][1]};stroke:{f['rand'][1]}}}.text{{fill:{f['text'][1]}}}}}"
    return svg_datei(alt, 'width="360" height="34" viewBox="0 0 360 34"', stil,
        f'<rect class="flaeche" x="0.5" y="0.5" width="359" height="33" rx="7" fill="{f["flaeche"][0]}" stroke="{f["rand"][0]}"/>'
        f'<text x="15" y="22.2" font-size="14">{SYMBOLE[name]}</text>'
        f'<text class="text" x="40" y="21.9" font-size="14" font-weight="600" fill="{f["text"][0]}">{alt}</text>')


def zeile(name, alt):
    """Themenzeile: Titel links, Anzahl und "wichtig" rechts, am Handy darunter."""
    f = ZEILE
    titel, anzahl, *wichtig = alt.split(", ", 2)
    stil = (f"@media (prefers-color-scheme: light){{.flaeche{{fill:{f['flaeche'][1]};stroke:{f['rand'][1]}}}.text{{fill:{f['text'][1]}}}"
            f".leise{{fill:{f['leise'][1]}}}.akzent{{fill:{f['akzent'][1]}}}.etikett{{stroke:{f['akzent'][1]}}}}}"
            f"@media (max-width: {SCHMAL}px){{.breit{{display:none}}.schmal{{display:inline}}}}")
    text = f'font-weight="600" fill="{f["text"][0]}">{titel}</text>'
    inhalt = [
        f'<rect class="flaeche" x="0.5" y="0.5" width="100%" height="39" rx="7" fill="{f["flaeche"][0]}" stroke="{f["rand"][0]}" style="width:calc(100% - 1px)"/>',
        f'<text x="15" y="25.9" font-size="16">{SYMBOLE[name]}</text>',
        f'<text class="text breit" x="46" y="25.6" font-size="16" {text}',
        f'<text class="text schmal" display="none" x="46" y="17.5" font-size="14.5" {text}',
    ]
    rechts = 16
    if wichtig:
        b = round(len(wichtig[0]) * 6.2 + 18)
        inhalt.append(f'<svg class="breit" x="100%" overflow="visible"><rect class="etikett" x="{-rechts - b + 0.5}" y="10.5" width="{b}" height="19" rx="9.5" fill="none" stroke="{f["akzent"][0]}" stroke-opacity="0.45"/>'
                      f'<text class="akzent" x="{-rechts - b / 2}" y="24.3" font-size="12" text-anchor="middle" fill="{f["akzent"][0]}">{wichtig[0]}</text></svg>')
        rechts += b + 12
    inhalt.append(f'<text class="leise breit" x="100%" dx="{-rechts}" y="24.7" font-size="13" text-anchor="end" fill="{f["leise"][0]}">{anzahl}</text>')
    zusatz = f'<tspan class="akzent" fill="{f["akzent"][0]}" dx="8">{wichtig[0]}</tspan>' if wichtig else ""
    inhalt.append(f'<text class="leise schmal" display="none" x="46" y="32" font-size="11.5" fill="{f["leise"][0]}">{anzahl}{zusatz}</text>')
    return svg_datei(alt, 'width="100%" height="40"', stil, "".join(inhalt))


def main():
    bilder = re.findall(r'<img src="_0-img/menue_(\w+)\.svg"[^>]*? alt="([^"]+)"', UEBERSICHT.read_text(encoding="utf-8"))
    if len(bilder) != len(SYMBOLE):
        sys.exit(f"{len(bilder)} statt {len(SYMBOLE)} Menükarten in der Themenübersicht gefunden.")
    for name, alt in bilder:
        ziel = HIER / f"menue_{name}.svg"
        svg = knopf(name, alt) if name in ("komplettuebersicht", "stichwortverzeichnis") else zeile(name, alt)
        ziel.write_text(svg, encoding="utf-8", newline="\n")
        print(ziel.name)


if __name__ == "__main__":
    main()
