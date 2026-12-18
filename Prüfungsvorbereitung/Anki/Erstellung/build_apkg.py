"""Erzeugt aus den JSON-Karten ein Anki-Paket (.apkg).

Voraussetzung: pip install genanki anki
Aufruf:        python build_apkg.py                              -> ../Import/FIAE-AP1_anki-cards_v<VERSION>.apkg
               python build_apkg.py --check cards_v2/datei.json  -> nur prüfen

Vor dem Bauen VERSION prüfen (Regeln in instructions/versioning.md). Die Importdatei der vorigen Version wird gelöscht.

Kartentypen ("type" in der JSON, Standard "basic"):
  basic      Frage -> Antwort, Notiztyp "**Simple Modern**"
             (Question, Note, Front, Definition, Example, Warning, Back)
  cloze      Lückentext, optional mit Frage und Diagramm (Question, Front, Text, Warning, Back Extra)
  typecloze  Lückentext, bei dem die Lücke eingetippt wird (Question, Text, Warning, Back Extra)
  eingabe    Frage mit kurzer, getippter Antwort, z. B. Zahl oder Buchstabenfolge
             (Question, Note, Front, Answer, Example, Warning, Back)
  reverse    Begriff <-> Bedeutung, erzeugt zwei Karten (Term, Meaning, Note)

Jede Karte erhält automatisch das Tag "Typ::<Art>". Platzhalter in Feldern:
  [[svg:name]]               Diagramm aus diagrams_v2.py
  [[svg:name?Feld;Feld]]     Diagramm mit Lücken (nur in "Front"); die Rückseite zeigt automatisch die Lösung
  [[wiki:Titel|Text]]        Link auf die deutsche Wikipedia ("|Text" ist optional)
  [[link:https://…|Text]]    Link auf eine andere Seite
  [[f:P = U × I]]            Formel oder Rechnung, siehe formeln(): ^ für Hochzahlen, FAZ(D) für FAZ mit Index D

Die Antwort wird beim Bauen gegliedert (siehe gliedern()): Absätze, nummerierte Zeilen ("1) …"),
Vor- und Nachteile ("+ …", "− …", "✔ …", "✘ …"), Begriffe ("<b>Begriff:</b> …") und Signalwörter
("Nachteil: …"). Zeilen wie "Merke: …", "Achtung: …" oder "Beispiel: …" werden ein Kasten (siehe KASTEN). Darunter stehen automatisch die ausgeschriebenen Abkürzungen der Karte
(aus abkuerzungen.json, zugeklappt), die Links nach "Mehr:" und der Hefteintrag aus dem Tag "Quelle::X.Y.Z"
als Link ins GitHub-Repo (siehe REPO).

Die Tags "Rechnen", "FehlerFinden" und "Prüfungsfalle" erscheinen als Etikett in der Kopfzeile
(siehe .etikett in style.css).

"Tipp" (bei basic und eingabe) erscheint auf der Vorderseite zugeklappt unter der Frage.

Jede Karte braucht eine eindeutige Nummer ("nr"), sie steht rechts oben und ist in Anki mit Nr:75 suchbar. Hat eine Abkürzung auf einer
Karte eine andere Bedeutung, hilft "abk": {"IPS": "In-Plane Switching"}; "" blendet sie dort aus.

Die ID von "**Simple Modern**" entspricht der bestehenden Sammlung. Jede Karte hat eine feste
GUID (aus "id"); ein erneuter Import aktualisiert sie, statt Duplikate anzulegen.
"""
import json
import re
import shutil
import sys
import tempfile
import zlib
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote

import genanki

from diagrams_v2 import render

VERSION = "1.3.0"

HERE = Path(__file__).parent
TEMPLATE = HERE / "template"
CARDS = HERE / "cards_v2"
OUTPUT = HERE.parent / "Import" / f"FIAE-AP1_anki-cards_v{VERSION}.apkg"
ENTRIES = HERE.parent.parent / "Abschlussprüfung Teil 1"
# Adresse des Repos, dorthin verlinkt "Heft" unten auf jeder Karte (bei einem Fork oder neuem Namen anpassen)
REPO = "https://github.com/mort709669/FIAE_IHK-Pruefungsthemen/blob/main/"

GLOSSAR = json.loads((HERE / "abkuerzungen.json").read_text(encoding="utf-8"))
ABK, OHNE_ABK = GLOSSAR["abkuerzungen"], set(GLOSSAR["ohne"])

FIELDS = {
    "basic": ["Question", "Note", "Front", "Definition", "Example", "Warning", "Back"],
    "cloze": ["Question", "Front", "Text", "Warning", "Back Extra"],
    "typecloze": ["Question", "Text", "Warning", "Back Extra"],
    "eingabe": ["Question", "Note", "Front", "Answer", "Example", "Warning", "Back"],
    "reverse": ["Term", "Meaning", "Note"],
}
# Felder für die Kopfzeile, füllt das Skript aus Deckname und "nr"
KOPF = ["Nr", "Thema", "Unterthema", "Relevanz"]
# Balken "✔ RICHTIG" oder "✘ FALSCH" am Anfang der Antwort
URTEIL = re.compile(r'<div class="(?:richtig|falsch)">[^<]*</div>')
# Feld, das erst nach dem Umdrehen erscheint (dort steht der Hefteintrag)
ANSWER_FIELD = {"basic": "Back", "eingabe": "Back", "cloze": "Back Extra", "typecloze": "Back Extra"}
TYPE_TAGS = {
    "basic": "Typ::Frage",
    "cloze": "Typ::Lücke",
    "typecloze": "Typ::Lücke-tippen",
    "eingabe": "Typ::Eingabe",
    "reverse": "Typ::Begriff",
}

MODEL_IDS = {
    "basic": 1793634979801,  # "**Simple Modern**" in der bestehenden Sammlung
    "cloze": 1796400000001,
    "typecloze": 1796400000002,
    "eingabe": 1796400000003,
    "reverse": 1796400000004,
}

HEADER = (TEMPLATE / "front.html").read_text(encoding="utf-8").split("{{#Question}}")[0]
QUESTION = '{{#Question}}\n<div class="question">{{Question}}</div>\n{{/Question}}\n'
NOTE = '{{#Note}}\n<div class="note">{{Note}}</div>\n{{/Note}}\n'
FRONT = '{{#Front}}\n<div class="front">{{Front}}</div>\n{{/Front}}\n'
WARNING = '{{#Warning}}\n<div class="warning">{{Warning}}</div>\n{{/Warning}}\n'
EXAMPLE = '{{#Example}}\n<div class="example">{{Example}}</div>\n{{/Example}}\n'
EXTRA = ('{{#Back Extra}}\n<hr id=answer>\n<h2>Zusatz</h2>\n'
         '<div class="answer">{{Back Extra}}</div>\n{{/Back Extra}}\n')
ANSWER_SEP = '\n<hr id=answer>\n<h2>Antwort</h2>\n'


# ---------------------------------------------------------------- Antwort gliedern
BLOCK = re.compile(r"(<(ul|ol|table|div)\b.*?</\2>|\[\[svg:[^\]]+\]\])", re.S)
# Begriff am Zeilenanfang: <b>Begriff:</b>, <b>Begriff</b> (Zusatz): / – / = / → oder Merkbuchstabe <b>A</b>ufgaben
BEGRIFF = re.compile(r"<b>(?=[^<]+:</b>|[^<]+</b>(?:\s*\([^()]*\))?\s*(?::|–|=|→)|[A-Z]</b>[a-zäöü])")
SIGNAL = {
    "gut": "Vorteil|Vorteile|Besser|Richtig|Lösung|Abhilfe|Vorbeugen",
    "schlecht": "Nachteil|Nachteile|Problem|Falsch|Risiko",
    "achtung": "Achtung|Wichtig|Falle|Ausnahme|Ausnahmen",
    "begriff": r"[A-ZÄÖÜ][\wäöüß/-]+(?: [\wäöüß-]+){0,2}",
}
# Zeilen mit diesen Wörtern werden zu einem eigenen Kasten
KASTEN = {
    "merken": "Merke|Merksatz|Merkhilfe|Merkwort|Eselsbrücke|Faustregel|Regel|Tipp|Formel",
    "achtung": "Achtung|Wichtig|Vorsicht|Hinweis|Falle|Ausnahme|Ausnahmen",
    "beispiel": "Beispiel|Beispiele",
}
SATZ = re.compile(r"(?<=[.!?“)]) (?=(?:Vorteil|Nachteil|Besser|Richtig|Lösung|Abhilfe|Problem|Achtung|Ausnahme|"
                  r"Folge|Grund|Probe|" + "|".join(KASTEN.values()) + r"): "
                  r"|<b>[^<]+(?::</b>|</b> (?:=|–) ))")
ZEICHEN = {"+": "plus", "−": "minus", "✔": "ja", "✘": "nein"}


def begriff(zeile: str, punkt: bool = False) -> str:
    """Hebt den Begriff oder das Signalwort am Zeilenanfang farbig hervor, in Stichpunkten jedes fette Wort."""
    for art in ("gut", "schlecht", "achtung"):
        if re.match(rf"<b>(?:{SIGNAL[art]}):</b>", zeile):
            return f'<b class="{art}">' + zeile[3:]
    if BEGRIFF.match(zeile) or punkt and zeile.startswith("<b>"):
        return '<b class="begriff">' + zeile[3:]
    for art, woerter in SIGNAL.items():
        m = re.match(rf"({woerter}):(?= |$)", zeile)
        if m:
            return f'<b class="{art}">{m[0]}</b>{zeile[m.end():]}'
    return zeile


def absatz(zeile: str) -> str:
    """Eine Textzeile der Antwort: Kasten bei "Merke: …", "<b>Achtung:</b> …", sonst ein Absatz."""
    for art, woerter in KASTEN.items():
        m = re.match(rf"(?:<b>)?((?:{woerter})(?:</b>)?(?: \([^()]*\))?):(?:</b>)? +(.+)", zeile)
        if m:
            titel = m[1].replace("</b>", "")
            text = re.sub(r"^(?:<b>)?[a-zäöü]", lambda a: a[0][:-1] + a[0][-1].upper(), m[2])
            return f'<div class="kasten {art}"><span class="titel">{titel}</span>{text}</div>'
    return f"<p>{begriff(zeile)}</p>"


def gliedern(value: str, absaetze: bool = True) -> str:
    """Macht aus Zeilen (getrennt durch <br>) Absätze, nummerierte Zeilen und Plus-Minus-Listen."""
    gruppen: list[tuple[str, list[str]]] = []

    def dazu(art: str, inhalt: str) -> None:
        if art != "block" and gruppen and gruppen[-1][0] == art:
            gruppen[-1][1].append(inhalt)
        else:
            gruppen.append((art, [inhalt]))

    pos = 0
    for m in [*BLOCK.finditer(value), None]:
        for zeile in value[pos:m.start() if m else len(value)].split("<br>"):
            zeile = zeile.strip()
            nummer = re.match(r"(\d+|[A-Z])\) ", zeile)
            if not zeile:
                continue
            if zeile[:2] in {z + " " for z in ZEICHEN}:
                dazu("liste", f'<li class="{ZEICHEN[zeile[0]]}">{begriff(zeile[2:])}</li>')
            elif nummer:
                rest = zeile[nummer.end():]
                rest = '<b class="begriff">' + rest[3:] if absaetze and rest.startswith("<b>") else rest
                dazu("nummern", f'<li><span class="n">{nummer[1]}</span><div>{rest}</div></li>')
            elif re.fullmatch(r"<code>.*</code>", zeile):
                dazu("code", zeile)
            elif absaetze:
                for teil in SATZ.split(zeile):
                    dazu("text", absatz(teil))
            else:
                dazu("zeilen", zeile)
        if m:
            block = re.sub(r"<li>(.*?)</li>", lambda li: f"<li>{begriff(li[1], True)}</li>", m[0], flags=re.S)
            block = block.replace("<th>+</th>", '<th class="plus">+</th>').replace("<th>−</th>", '<th class="minus">−</th>')
            dazu("block", block if absaetze else m[0])
            pos = m.end()
    huelle = {"liste": '<ul class="plusminus">{}</ul>', "nummern": '<ol class="nummern">{}</ol>',
              "code": '<div class="code">{}</div>', "zeilen": "<p>{}</p>"}
    return "".join(huelle.get(art, "{}").replace("{}", ("<br>" if art in ("code", "zeilen") else "").join(teile))
                   for art, teile in gruppen)


def sichtbar(value: str, code: bool = False) -> str:
    """Text, den man auf der Karte liest (auch aus Diagrammen), ohne HTML und meist ohne Code."""
    if not code:
        value = re.sub(r"<code>.*?</code>", " ", value)
    value = re.sub(r"</?(?:b|i|u)\b[^>]*>|&shy;", "", value)
    return unescape(re.sub(r"<[^>]+>", " ", value)).replace("\xa0", " ").replace("\xad", "")


def vergleich(text: str) -> str:
    return re.sub(r"[\s\-‑–,/]+", " ", text).lower()


def abkuerzungen(text: str, eigene: dict[str, str]) -> str:
    """Baut die Liste der Abkürzungen, die im Text vorkommen und dort nicht ausgeschrieben sind."""
    liste = {**ABK, **eigene}
    muster = "|".join(re.escape(k) for k in sorted(liste, key=len, reverse=True))
    gefunden = dict.fromkeys(m[1] for m in re.finditer(rf"(?<!\w)({muster})(?:s|es|en)?(?!\w)", text))
    klein = vergleich(text)
    offen = [k for k in gefunden if liste[k] and vergleich(re.sub(r" \(.*\)", "", liste[k])) not in klein]
    if not offen:
        return ""
    html = '<div class="abk">' + "".join(
        f"<div><b>{escape(k)}</b><span>{escape(liste[k])}</span></div>" for k in offen) + "</div>"
    titel = "1 Abkürzung" if len(offen) == 1 else f"{len(offen)} Abkürzungen"
    # "tappable": Antippen klappt auf und löst in Anki keine Geste aus
    return f'<details class="tappable"><summary class="tappable">{titel}</summary>{html}</details>'


def unbekannte_abkuerzungen(text: str, eigene: dict[str, str]) -> set[str]:
    woerter = re.findall(r"(?<!\w)[A-Za-zÄÖÜäöü0-9]*[A-ZÄÖÜ][a-z0-9]*[A-ZÄÖÜ][A-Za-z0-9]*", text)
    bekannt = {*ABK, *eigene, *OHNE_ABK}
    return {w for w in woerter if not re.match(r"\d", w) and not {w, re.sub(r"(?:es|en|s)$", "", w)} & bekannt}


def vorderseite(card: dict) -> str:
    """Feld "Front" mit Gliederung und dem zugeklappten Tipp."""
    front = gliedern(card.get("Front", ""), absaetze=False)
    if card.get("Tipp"):
        front += ('<details class="tipp tappable"><summary class="tappable">Tipp</summary>'
                  f'<div>{card["Tipp"]}</div></details>')
    return front


def antwort(card: dict, feld: str, titles: dict[str, tuple[str, str]]) -> str:
    """Antwort mit Gliederung, Abkürzungen, weiterführenden Links und Hefteintrag."""
    text, _, mehr = card.get(feld, "").partition("Mehr: ")
    text = "".join(f"[[svg:{n}!{f}]]" for n, f in re.findall(r"\[\[svg:([\w-]+)\?([^\]]+)\]\]", card.get("Front", ""))) + text
    eigene = card.get("abk", {})
    alles = " ".join(clean(v) for k, v in card.items() if k in [*FIELDS[card.get("type", "basic")], "Tipp"]) + " " + clean(text)
    unbekannt = unbekannte_abkuerzungen(sichtbar(alles), eigene)
    if unbekannt:
        raise ValueError(f"Abkürzung fehlt in abkuerzungen.json: {sorted(unbekannt)} ({card['id']})")
    return (gliedern(text) + abkuerzungen(sichtbar(alles), eigene)
            + fuss(card.get("tags", []), mehr, titles))


def kopf(deck: str, nr: int) -> list[str]:
    """Felder der Kopfzeile: "…::3 IT-Systeme::3.1 Netze ◆◆" -> 12, 3 IT-Systeme, 3.1 Netze, ◆◆"""
    thema, unterthema = deck.split("::")[-2:]
    name = unterthema.rstrip("◆ ")
    return [str(nr), thema, name, unterthema[len(name):].strip()]


def links(value: str) -> str:
    """Ersetzt [[wiki:Titel|Text]] und [[link:URL|Text]] durch anklickbare Links."""
    def wiki(m: re.Match) -> str:
        title, text = m[1], m[2] or m[1].split("#")[-1]
        url = "https://de.wikipedia.org/wiki/" + quote(title.replace(" ", "_"), safe="/#(),:_-")
        return f'<a href="{url}">{text}</a>'

    value = re.sub(r"\[\[wiki:([^\]|]+)(?:\|([^\]]+))?\]\]", wiki, value)
    return re.sub(r"\[\[link:(https://[^\]|]+)\|([^\]]+)\]\]",
                  lambda m: f'<a href="{escape(m[1])}">{m[2]}</a>', value)


HOCH = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ", "0123456789n")
# Formelzeichen, die in Formeln kursiv stehen. Wörter, Zahlen und Einheiten bleiben gerade
VARIABLE = re.compile(r"(?<![A-Za-zÄÖÜäöüß&])(?<!\d )(FAZ|FEZ|SAZ|SEZ|GP|FP|TCO|[DPUInmx])(?![A-Za-zÄÖÜäöüß])")
RECHENZEICHEN = "×/+−:·"


def formeln(value: str) -> str:
    """Ersetzt [[f:P = U × I]] durch eine gesetzte Formel (Schrift in style.css, .formel).

    Geschützte Leerzeichen sorgen dafür, dass nur vor "=" umgebrochen wird, in langen Teilen auch vor Rechenzeichen.
    """
    def setzen(m: re.Match) -> str:
        t = re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ]+", lambda h: f"<sup>{h[0].translate(HOCH)}</sup>", m[1])
        t = re.sub(r"\^(?:\(([^()]*)\)|(\w+))", lambda h: f"<sup>{h[1] or h[2]}</sup>", t)
        t = re.sub(r"\b(FAZ|FEZ|SAZ|SEZ)\((\w+)\)", r"\1<sub>\2</sub>", t)
        t = VARIABLE.sub(r"<var>\1</var>", t)
        teile = []
        for teil in re.split(r" (?=(?:=|≈|≤|&lt;|&gt;) )", t):
            if len(re.sub(r"<[^>]+>", "", teil)) <= 22:
                teil = teil.replace(" ", "&nbsp;")
            else:
                teil = re.sub(rf"(?<=[=≈{RECHENZEICHEN}]) ", "&nbsp;", teil)
                teil = re.sub(rf"(?<=\d) (?=[^\s=≈{RECHENZEICHEN}])", "&nbsp;", teil)
            teile.append(teil)
        return f'<span class="formel">{" ".join(teile)}</span>'

    return re.sub(r"\[\[f:(.*?)\]\]", setzen, value)


def entry_titles() -> dict[str, tuple[str, str]]:
    """Titel und GitHub-Link der Hefteinträge: "1.1.1" -> ("Merkmale eines Projekts", "https://…")."""
    titles = {}
    for path in ENTRIES.rglob("*.md"):
        m = re.match(r"(\d(?:\.\d+)+) (.+)", path.stem)
        if m:
            titles[m[1]] = m[2], REPO + quote(path.relative_to(ENTRIES.parent.parent).as_posix())
    return titles


def fuss(tags: list[str], mehr: str, titles: dict[str, tuple[str, str]]) -> str:
    """Fuß der Antwort: weiterführende Links und Hefteinträge, abgesetzt vom Inhalt."""
    numbers = [t.split("::")[1] for t in tags if t.startswith("Quelle::")]
    missing = [n for n in numbers if n not in titles]
    if missing or not numbers:
        raise ValueError(f"Hefteintrag fehlt oder unbekannt: {missing or tags}")
    heft = "<br>".join(f'<a href="{titles[n][1]}">{n} {escape(titles[n][0])}</a>' for n in numbers)
    return ('<div class="fuss">' + (f'<b>Mehr</b><div class="mehr">{mehr}</div><hr>' if mehr else "")
            + f"<b>Heft</b><div>{heft}</div></div>")


def clean(value: str) -> str:
    value = links(render(formeln(value)))
    if "[[" in value:
        raise ValueError(f"Unbekannter Platzhalter: {value[value.index('[['):][:60]!r}")
    if "\t" in value:
        raise ValueError(f"Tabulator im Feldinhalt: {value[:40]!r}")
    return value.replace("\r", "").replace("\n", " ")


def model(kind: str, name: str, templates: list[dict], css: str, **kwargs) -> genanki.Model:
    return genanki.Model(
        MODEL_IDS[kind], name, fields=[{"name": f} for f in FIELDS[kind] + KOPF],
        templates=templates, css=css, **kwargs)


def build_models() -> dict[str, genanki.Model]:
    css = (TEMPLATE / "style.css").read_text(encoding="utf-8")
    if "%%VERSION%%" not in css:
        raise ValueError("Platzhalter %%VERSION%% fehlt in style.css")
    css = css.replace("%%VERSION%%", VERSION)  # Version in der Kopfzeile jeder Karte
    lueckentext = '<div class="lueckentext">{{cloze:Text}}</div>\n'
    return {
        "basic": model("basic", "**Simple Modern**", [{
            "name": "Karte\u00a01",
            "qfmt": (TEMPLATE / "front.html").read_text(encoding="utf-8"),
            "afmt": (TEMPLATE / "back.html").read_text(encoding="utf-8"),
        }], css),
        # Rückseite rendert {{cloze:Text}} neu; {{FrontSide}} würde die Lücke weiter zeigen
        "cloze": model("cloze", "**Simple Modern** (Gap)", [{
            "name": "Lücke",
            "qfmt": HEADER + QUESTION + FRONT + lueckentext,
            "afmt": HEADER + QUESTION + FRONT + lueckentext + WARNING + EXTRA,
        }], css, model_type=genanki.Model.CLOZE),
        "typecloze": model("typecloze", "**Simple Modern** (Gap Typing)", [{
            "name": "Lücke tippen",
            "qfmt": HEADER + QUESTION + lueckentext + '{{type:cloze:Text}}\n',
            "afmt": HEADER + QUESTION + lueckentext + '{{type:cloze:Text}}\n' + WARNING + EXTRA,
        }], css, model_type=genanki.Model.CLOZE),
        "eingabe": model("eingabe", "**Simple Modern** (Input)", [{
            "name": "Eingabe",
            "qfmt": HEADER + QUESTION + NOTE + FRONT + '{{type:Answer}}\n',
            "afmt": (HEADER + QUESTION + NOTE + FRONT + ANSWER_SEP + '{{type:Answer}}\n'
                     + EXAMPLE + WARNING + '<div class="answer">{{Back}}</div>\n'),
        }], css),
        "reverse": model("reverse", "**Simple Modern** (Reverse)", [
            {
                "name": "Begriff → Bedeutung",
                "qfmt": HEADER + '<div class="question">{{Term}}</div>\n' + NOTE,
                "afmt": (HEADER + '<div class="question">{{Term}}</div>\n' + NOTE + ANSWER_SEP
                         + '<div class="answer">{{Meaning}}</div>\n'),
            },
            {
                "name": "Bedeutung → Begriff",
                "qfmt": HEADER + '<div class="question">{{Meaning}}</div>\n' + NOTE,
                "afmt": (HEADER + '<div class="question">{{Meaning}}</div>\n' + NOTE + ANSWER_SEP
                         + '<div class="answer">{{Term}}</div>\n'),
            },
        ], css),
    }


def load_decks(paths: list[Path]) -> list[dict]:
    """Liest die angegebenen JSON-Dateien und prüft id-Eindeutigkeit und Pflichtfelder."""
    decks, seen, nummern = [], set(), {}
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        for card in data["cards"]:
            cid, kind = card["id"], card.get("type", "basic")
            if cid in seen:
                raise ValueError(f"Doppelte id: {cid}")
            seen.add(cid)
            if kind not in FIELDS:
                raise ValueError(f"Unbekannter Typ {kind!r}: {cid}")
            nr = card.get("nr")
            if not isinstance(nr, int) or nr in nummern:
                raise ValueError(f"nr fehlt oder doppelt ({nr}, {nummern.get(nr)}): {cid}")
            nummern[nr] = cid
            unknown = set(card) - set(FIELDS[kind]) - {"id", "nr", "type", "tags", "abk"}
            if kind in ("basic", "eingabe"):
                unknown.discard("Tipp")
            if unknown:
                raise ValueError(f"Unbekannte Felder {sorted(unknown)}: {cid}")
            if kind in ("basic", "eingabe") and not any(card.get(f) for f in ("Question", "Note", "Front")):
                raise ValueError(f"Vorderseite leer: {cid}")
            if kind == "eingabe" and not card.get("Answer"):
                raise ValueError(f"Answer fehlt: {cid}")
            if kind in ("cloze", "typecloze") and "{{c1::" not in card.get("Text", ""):
                raise ValueError(f"Lückentext ohne c1-Lücke: {cid}")
            if kind == "reverse" and not (card.get("Term") and card.get("Meaning")):
                raise ValueError(f"Term oder Meaning fehlt: {cid}")
        decks.append(data)
    return decks


def to_modern_format(src: Path, dst: Path) -> bool:
    """Importiert das genanki-Paket in eine leere Sammlung und exportiert es mit Anki neu.

    Aktuelle Anki-Versionen erwarten das moderne Paketformat (collection.anki21b);
    das genanki-Format löst dort teils nur ein graues Importfenster aus.
    Benötigt "pip install anki". Ohne die Bibliothek wird das genanki-Paket kopiert.
    """
    try:
        from anki.collection import (Collection, ExportAnkiPackageOptions,
                                     ImportAnkiPackageOptions, ImportAnkiPackageRequest)
    except ImportError:
        shutil.copyfile(src, dst)
        return False
    with tempfile.TemporaryDirectory() as tmp:
        col = Collection(str(Path(tmp) / "build.anki2"))
        try:
            col.import_anki_package(ImportAnkiPackageRequest(
                package_path=str(src), options=ImportAnkiPackageOptions()))
            dst.unlink(missing_ok=True)
            col.export_anki_package(
                out_path=str(dst),
                options=ExportAnkiPackageOptions(
                    with_scheduling=False, with_deck_configs=False, with_media=True, legacy=False),
                limit=None,
            )
        finally:
            col.close()
    return True


def main() -> int:
    try:
        data_files = load_decks(sorted(CARDS.glob("*.json")))
        titles = entry_titles()
        models = build_models()
        decks: dict[str, genanki.Deck] = {}
        counts: dict[str, int] = {}
        for data in data_files:
            name = data["deck"]
            # Stabile ID aus dem Decknamen, damit ein Neuimport dasselbe Deck trifft
            deck_id = zlib.crc32(name.encode("utf-8")) + 2_000_000_000
            deck = decks.setdefault(name, genanki.Deck(deck_id, name))
            for card in data["cards"]:
                kind = card.get("type", "basic")
                tags = data.get("tags", []) + card.get("tags", []) + [TYPE_TAGS[kind]]
                tags = [t.replace(" ", "_") for t in tags]
                card = {**card}
                if kind in ANSWER_FIELD:
                    card[ANSWER_FIELD[kind]] = antwort(card, ANSWER_FIELD[kind], titles)
                if kind == "basic" and (urteil := URTEIL.match(card["Back"])):
                    # Richtig/Falsch steht als eigener Balken über dem Antwortblock
                    card["Definition"] = urteil[0] + card.get("Definition", "")
                    card["Back"] = card["Back"][urteil.end():]
                if "Front" in FIELDS[kind]:
                    card["Front"] = vorderseite(card)
                fields = [clean(card.get(f, "")) for f in FIELDS[kind]] + kopf(name, card["nr"])
                deck.add_note(genanki.Note(
                    model=models[kind], fields=fields, tags=tags, guid=genanki.guid_for(card["id"])
                ))
                counts[kind] = counts.get(kind, 0) + 1
    except ValueError as err:
        print(err, file=sys.stderr)
        return 1
    OUTPUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "genanki.apkg"
        genanki.Package(list(decks.values())).write_to_file(str(raw))
        modern = to_modern_format(raw, OUTPUT)
    for alt in OUTPUT.parent.glob("*AP1_anki-cards_v*.apkg"):
        if alt != OUTPUT:
            alt.unlink()
            print(f"Vorige Version gelöscht: {alt.name}")
    fmt = "modernes Format (von Anki exportiert)" if modern else "altes Format (nur genanki)"
    print(f"{sum(counts.values())} Notizen {counts} -> {OUTPUT.name}, {fmt}")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check"]:
        # Nur Prüfen (keine .apkg schreiben): python build_apkg.py --check cards_v2/datei.json ...
        try:
            data = load_decks([Path(p) for p in sys.argv[2:]])
            titles = entry_titles()
            for d in data:
                for c in d["cards"]:
                    clean(" ".join(str(v) for v in c.values() if isinstance(v, str)))
                    if c.get("type", "basic") in ANSWER_FIELD:
                        antwort(c, ANSWER_FIELD[c.get("type", "basic")], titles)
        except (ValueError, KeyError, json.JSONDecodeError) as err:
            print("FEHLER:", err)
            sys.exit(1)
        print("OK:", sum(len(d["cards"]) for d in data), "Karten")
        sys.exit(0)
    if sys.argv[1:]:
        sys.exit(f"Unbekanntes Argument {sys.argv[1]!r}, möglich: --check <datei.json> ...")
    sys.exit(main())
