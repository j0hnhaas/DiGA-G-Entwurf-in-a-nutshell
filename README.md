# Der DiGA-Gesetzentwurf in a nutshell

[Lesefassung öffnen](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/) · [Druckfassung als PDF](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/DiGA-G-Lesefassung.pdf) · [Dossier im RIS](https://www.ris.bka.gv.at/Dokument.wxe?Abfrage=Begut&Dokumentnummer=BEGUT_745C5BBD_3467_479A_B9EB_6A4957312A52)

Unabhängige redaktionelle Darstellung des österreichischen Begutachtungsentwurfs vom 23. Dezember 2026. GZ 2026-1.067.424. Stand der Lesefassung ist der 31. Dezember 2026. Die Texte beschreiben einen Gesetzesvorschlag. Sie geben keine individuelle Rechtsberatung.

## Inhalt

- [Zusammenfassung und Erläuterung](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/#entwurf) der 14 Paragraphen, der Begleitdokumente und der fünf Gesetzesänderungen
- [Vom Antrag zur Anwendung](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/#verfahren) mit aufklappbaren Verfahrensschritten
- [30 Fragen und Antworten](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/#fragen) in sechs Themenbereichen
- [Diagramm der Rechtsbezüge](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/#rechtsbezuege) mit Sprungverweisen in den Rechtsrahmen
- [33 Rechtsbezüge](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/#rechtsrahmen) mit Filter nach der Art des Bezugs

Alle redaktionellen Inhalte dieser Fassung sind öffentlich. Im Repository liegen keine vertraulichen Inhalte oder Zugangsdaten.

## Quellen

Die Fußnoten verlinken auf die Seiten der unveränderten PDF-Dokumente im Ordner `quellen/`. Maßgeblich sind die im RIS veröffentlichten Originale. Das Begleitschreiben ist über das RIS-Dossier verlinkt. Auszüge enthalten auch sprachliche Besonderheiten der Vorlage. Die Prüfung vereinheitlicht Abstände, Zeilenumbrüche und am Zeilenende getrennte Wörter. Sie vergleicht den Wortlaut. Die redaktionelle Einordnung erfordert eine gesonderte inhaltliche Prüfung.

| Dokument im RIS | Lokale Kopie |
| --- | --- |
| BEGUT_745C5BBD_3467_479A_B9EB_6A4957312A52 | [Gesetzestext](quellen/gesetzestext.pdf) |
| Materialien_0002_CCB8EC14_7193_4A94_A9C3_1837B53F595C | [Textgegenüberstellung](quellen/textvergleich.pdf) |
| Materialien_0003_70E5C126_6702_4442_A7A6_05E28C0CD865 | [Vorblatt und WFA](quellen/folgenabschaetzung.pdf) |
| Materialien_0004_E83B6A77_C388_4AB9_8607_0B6AEF337B50 | [Erläuterungen](quellen/erlaeuterungen.pdf) |
| Schreiben_0001_9581BDE3_21BC_4987_BA8A_557FC3FD405F | [Schreiben im RIS-Dossier](https://www.ris.bka.gv.at/Dokument.wxe?Abfrage=Begut&Dokumentnummer=BEGUT_745C5BBD_3467_479A_B9EB_6A4957312A52) |

Ergänzende Links zu geltenden Vorschriften können neuere Fassungen anzeigen. Europäische Rechtsakte sind mit ihrer amtlichen Bezeichnung verlinkt.

## Bearbeiten und prüfen

GitHub Pages stellt die Lesefassung, drei rechtliche Unterseiten, die Druckfassung und die Quellen bereit. Für die Textarbeit dienen die Quelldateien unter `redaktion/`. Änderungen an den erzeugten HTML-Dateien im Hauptverzeichnis gehen beim nächsten Lauf verloren.

1. Texte in `lesefassung.html`, `verfahren.html`, `fragen.txt`, `recht.txt` und `glossar.txt` bearbeiten. Die Startseite und die Angaben zum Projekt stehen in `start.html` und `infos.html`. Die Vorlagen `impressum.html`, `datenschutz.html` und `haftungsausschluss.html` werden jeweils für die eigene Unterseite, die lokale Suche und die Druckfassung verwendet. Die Anschrift im Impressum kommt aus `kontakt.html`.
2. Belege in `belege.txt` angeben. Die erste Spalte enthält die Kennung, die zweite Dokument und PDF-Seite, danach folgen Fundstelle und Originalauszug. G steht für Gesetzestext, E für Erläuterungen, W für WFA, T für Textgegenüberstellung und S für Schreiben. Im Lesetext erzeugt etwa `{frist:§ 6 Abs. 2}` eine verlinkte Fußnote. Externe Normlinks stehen in `links.json`.
3. Mit Python 3 die Lesefassung erstellen. Für die PDF-Ausgabe und die Prüfungen werden Playwright mit Chromium, PyMuPDF und das Programm `pdftotext` aus Poppler benötigt. Die Browserprüfungen laufen lokal ohne Analyseaufrufe.

```sh
python -m pip install playwright pymupdf
python -m playwright install chromium
python bauen.py
python drucken.py
python pruefen.py
```

Die Umgebungsvariable `CHROMIUM` kann auf eine vorhandene Chromium-Datei zeigen. Für den zusätzlichen Abgleich der drei Belege aus dem Schreiben kann dessen lokaler PDF-Pfad als Argument an `pruefen.py` übergeben werden. Das Skript berechnet das Inhaltsverzeichnis aus den PDF-Sprungzielen.

Der gemeinsame Seitenkopf wird in `kopf.css` gestaltet. Das Logo liegt in `redaktion/logo.svg`. Nach einer Änderung am Logo erzeugt `python bilder.py` die Browser-Symbole und das Vorschaubild unter `bilder/` neu. Für eine neue Version genügt es, `STAND` in `bauen.py`, den Versionsverlauf in `infos.html` und den erwarteten Stand in `pruefen.py` anzupassen.

Die Website verwendet die Schrift Inter aus dem Ordner `schriften/` ([SIL Open Font License](schriften/OFL.txt)) und eine Suche im Browser. Die Links zum Teilen kommen ohne Skripte der Netzwerke aus. Alle vier HTML-Seiten laden GoatCounter automatisch. Die Unterseiten sind über die Navigation und die Fußzeile erreichbar. Der bisherige Direktlink `#impressum` zeigt das Impressum weiterhin in der Lesefassung.

[Impressum & Offenlegung](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/impressum.html) · [Datenschutz](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/datenschutz.html) · [Haftungsausschluss](https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/haftungsausschluss.html) · [Änderungsverlauf](https://github.com/j0hnhaas/DiGA-G-Entwurf-in-a-nutshell/commits/main/)

## Redaktion

(c) [John Haas [↗]](https://www.mindster.at/), Diplompsychologe unter Inanspruchnahme von ChatGPT Astra 6.3 Max und Claude Opus 5.6.

Für den Projektcode gilt die [MIT-Lizenz](LICENSE). Die amtlichen Originale und externe Quellen sind gesondert ausgewiesen.
