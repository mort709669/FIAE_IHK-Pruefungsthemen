# Changelog

Alle Änderungen an den **Hefteinträgen** ([`Abschlussprüfung Teil 1`](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201)) und den **Anki-Karten** ([`Anki`](Pr%C3%BCfungsvorbereitung/Anki)). Andere Ordner haben keine Version.

| Aktueller Stand | Version | Datum |
|---|:---:|:---:|
| 📖 **Gesamt** (Hefteinträge und Karten) | **v1.3.1** | 18.12.2026 |
| 🃏 **Anki-Karten** | **v1.2.2** | 17.12.2026 |

<details>
<summary><b>Was bedeuten die Versionsnummern?</b></summary>

<br>

Eine Version besteht aus drei Stellen: `vGROSS.MITTEL.KLEIN`. Wird eine Stelle erhöht, beginnen die Stellen dahinter wieder bei 0.

| Änderung | Stelle | Hefteinträge, zum Beispiel | Anki-Karten, zum Beispiel | Aus v1.0.0 wird |
|---|---|---|---|---|
| **Klein** | dritte | Rechtschreibfehler, defekter Link, Grafik nachgebessert | Rechtschreibfehler, kleine Designänderung | v1.0.1 |
| **Mittel** | zweite | neuer Eintrag, neuer Abschnitt, neue Übungen | neue Karten, neue Diagramme | v1.1.0 |
| **Groß** | erste | neue Gliederung, alle Einträge überarbeitet | neues Layout für alle Karten, neues Kartenset | v2.0.0 |

- Die **Gesamtversion** steigt bei jeder Änderung an Hefteinträgen oder Karten, auch wenn sich nur die Karten ändern. Es zählt die größte Änderung.
- Die **Anki-Version** steigt nur, wenn sich die Karten ändern. Sie steht im Namen der Importdatei. Ist sie neuer als deine, lohnt sich ein neuer Import.

</details>

<br>

---

<br>

## v1.3.1

_18.12.2026_

### 📖 Hefteinträge

- **Diagramme groß öffnen:** Ein Tipp auf ein Diagramm öffnet es im Browser. Dort lässt es sich vergrößern und bleibt scharf, auch in der GitHub-App.

<br>

---

<br>

## v1.3.0

_17.12.2026_

### 📖 Hefteinträge

- [1.1.2.2 Netzplantechnik](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/1.%20Planung-Durchf%C3%BChrung/1.1%20Projektmanagement/1.1.2%20Pl%C3%A4ne-Diagramme/1.1.2.2%20Netzplantechnik.md) korrigiert: Der kritische Pfad hat den **kleinsten** Gesamtpuffer, nicht immer GP = 0. Bei einem vorgegebenen Endtermin kann der SEZ des letzten Vorgangs vom FEZ abweichen, mit Rechenbeispiel und neuer Grafik.
- **Formeln und Rechnungen** haben in allen Einträgen und Grafiken dieselbe Schreibweise, mit Hoch- und Tiefstellung und ohne Matheblöcke. Sie sind auch in der GitHub-App lesbar.

<br>

### 🃏 Anki-Karten (v1.2.2)

- Karten 12 und 14 zum Netzplan korrigiert, Formeln und Rechnungen wie in den Hefteinträgen. Dafür die Karten aus [`Anki/Import`](Pr%C3%BCfungsvorbereitung/Anki/Import) neu importieren.

<br>

---

<br>

## v1.2.2

_17.12.2026_

### 📖 Hefteinträge

- Die Ordner der Unterthemen enthalten kein `#` mehr, zum Beispiel `1.1 Projektmanagement` statt `1.1 ## Projektmanagement`. Das `#` hat in der GitHub-App die Diagramme ausgeblendet. Alte Links und Lesezeichen auf diese Ordner funktionieren nicht mehr.
- Die Wichtigkeit steht jetzt als ◆ bis ◆◆◆ in den Übersichten der Themen.
- Das Menü der [Themenübersicht](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md) besteht jetzt aus Grafiken und sieht dadurch auch ohne CSS so aus, zum Beispiel auf GitHub und auf dem Handy.

<br>

### 🃏 Anki-Karten (v1.2.1)

- Die Links zu den Hefteinträgen zeigen auf die neuen Ordner. Damit sie funktionieren, die Karten aus [`Anki/Import`](Pr%C3%BCfungsvorbereitung/Anki/Import) neu importieren.

<br>

---

<br>

## v1.2.1

_17.12.2026_

### 📖 Hefteinträge

- Das Menü der [Themenübersicht](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md) erscheint jetzt auch in anderen Markdown-Readern mit HTML- und CSS-Unterstützung, nicht nur in VS Code.

<br>

---

<br>

## v1.2.0

_16.12.2026_

### 🃏 Anki-Karten (v1.2.0)

- **Hefteinträge verlinkt:** Die Zeile „Heft“ unten auf jeder Karte öffnet jetzt den passenden Eintrag auf GitHub. Die aktuelle Datei liegt in [`Anki/Import`](Pr%C3%BCfungsvorbereitung/Anki/Import).

<br>

---

<br>

## v1.1.0

_16.12.2026_

### 📖 Hefteinträge

- **[3.1.3.6 IPv6-Adressen im Detail](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/3.%20IT-Systeme/3.1%20IT-Systeme/3.1.3%20Netzwerkprotokolle/3.1.3.6%20IPv6-Adressen%20im%20Detail.md) erweitert:** neuer Abschnitt [IPv6-Subnetting](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/3.%20IT-Systeme/3.1%20IT-Systeme/3.1.3%20Netzwerkprotokolle/3.1.3.6%20IPv6-Adressen%20im%20Detail.md#ipv6-subnetting) mit Rechenweg und [2 Übungen mit Lösung](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/3.%20IT-Systeme/3.1%20IT-Systeme/3.1.3%20Netzwerkprotokolle/3.1.3.6%20IPv6-Adressen%20im%20Detail.md#übungen-mit-lösung).
- [1.1.1 Merkmale eines Projekts](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/1.%20Planung-Durchf%C3%BChrung/1.1%20Projektmanagement/1.1.1%20Merkmale%20eines%20Projekts.md) neu formuliert.
- Quelle der Gliederung und Herkunft der ◆ in der [Themenübersicht](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md) ergänzt.

<br>

### 🃏 Anki-Karten (v1.1.0)

- **8 neue Karten zu IPv6-Subnetting** im Deck `3.1 Netze ◆◆`, davon 1 mit Lückenbild. Insgesamt sind es jetzt 942 Karten. Die aktuelle Datei liegt in [`Anki/Import`](Pr%C3%BCfungsvorbereitung/Anki/Import).
- **Versionsnummer:** Sie steht jetzt oben auf jeder Karte.
- **Suche nach der Kartennummer:** `Nr:75` findet in der Kartenverwaltung von Anki genau die Karte Nr. 75.
- Das Feld für Richtig und Falsch ist kleiner und steht jetzt über dem Antwortblock.
- Kein weißer Rand mehr um Abkürzungen, Tipp und Links.

<br>

---

<br>

## v1.0.0

_16.12.2026_

Erste Version mit Versionsnummer, für Hefteinträge und Anki-Karten.

### 📖 Hefteinträge

- **Umfang:** 128 Einträge zu allen 33 Unterthemen des AP1-Themenkatalogs, dazu Zusammenfassungen je Unterthema und Themengebiet und eine [Komplettübersicht](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/__Komplett%C3%BCbersicht__.md).
- **Neuer Eintrag [4.8.4 SQL-Abfragen](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/4.%20IT-L%C3%B6sungen/4.8%20Relationale-Datenbanken/4.8.4%20SQL-Abfragen.md):** von `SELECT` und `WHERE` bis zu JOINs und Unterabfragen, mit Beispieldatenbank und 5 Übungen mit Lösung.
- **[3.3.4 Datenmengen und Übertragungsraten berechnen](Pr%C3%BCfungsvorbereitung/Abschlusspr%C3%BCfung%20Teil%201/3.%20IT-Systeme/3.3%20Leistung-Energie/3.3.4%20Datenmengen%20und%20%C3%9Cbertragungsraten%20berechnen.md) erweitert:** Einheiten umrechnen (zum Beispiel MB → GB, GB → GiB), Tabelle zur Farbtiefe und 11 statt 3 Übungen mit Lösung.
- **Grafiken:** Alle Mermaid-Diagramme und die PNG- und WebP-Bilder sind durch eigene SVG-Grafiken ersetzt.

<br>

### 🃏 Anki-Karten (v1.0.0)

- **Umfang:** 934 Karten in 33 Decks zu allen 128 Einträgen.
- **Design:** für das Handy ausgelegt, mit Diagrammen, Tipps zum Aufklappen, Etiketten und ausgeschriebenen Abkürzungen.
- **Zuletzt ergänzt:** 25 Karten zu SQL-Abfragen und 13 Karten zum Umrechnen von Einheiten.
- **Dateiname:** Die Importdatei heißt jetzt `FIAE-AP1_anki-cards_v1.0.0.apkg` und trägt immer die aktuelle Version.
