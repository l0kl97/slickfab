# Modulgrenzen in Zerlegung und Review

**Status:** aktiv · **Stand:** 2026-12-10 · **Gebaut von:** slickfab-Umsetzer mit Claude Code

## Auftrag (Alltagssprache)

Zweiter Schritt der Architektur-Ebene (nach dem Vokabular, Dossier `architektur-vokabular`): Die Zerlegung soll Tickets möglichst je Modul schneiden und Dateiüberschneidungen zwischen parallelen Tickets sichtbar machen, die Zerlegungsprüfung soll das kontrollieren, und das Review soll Grenzverletzungen, neue Kopplung, flache Module und Tests am Inneren melden. Der Umsetzer bekommt höchstens zwei Sätze: erst die Schnittstelle, dann die Implementierung, Tests an der Schnittstelle.

Rahmen aus der Spec: eigene Texte, schlank bleiben (Netto-Zuwachs je Skill begründen, Vokabular nur an einer Stelle), nichts erzwingen (ohne Modulkarte alles Empfehlung; Grenzprüfung erst aktiv, wenn ein Repo sie einschaltet). Gewichtung im Review wörtlich aus dem Ticket: Ist im Repo eine Grenzprüfung eingeschaltet (slickrails), ist ein Verstoß dort „Required“, sonst „Suggestion“, außer bei klarer Grenzverletzung gegen `ARCHITECTURE.md`.

## Bestehendes Verhalten (vor der Änderung festgehalten)

Betroffen sind `skills/tickets/SKILL.md`, `skills/challenge/SKILL.md`, `skills/review/SKILL.md` und `skills/implement/SKILL.md`. Ihr Verhalten ist schon durch Tests eingefroren; neue Tests waren dafür nicht nötig:

- alle vier → `tests/test_rule_golden.py` (jede Regel Zeichen für Zeichen gegen `tests/golden/rules.md`), `tests/test_english_steps.py`.
- tickets, challenge → `tests/test_planning_steps.py` (Ticket-Vorlage, Dateiüberschneidung, Zerlegungsprüfung).
- review → `tests/test_check_steps.py`; implement → `tests/test_build_steps.py`.
- Vertragsblöcke und welcher Schritt das Vokabular einbettet → `tests/test_contract_blocks.py`, `tests/test_architecture.py`.
- Ablage der Pressure-Szenarien → `tests/check_pressure.py`.

Lauf am unveränderten Stand (Commit ae9555c):

- `cd tests && python3 -m unittest test_rule_golden test_contract_blocks test_architecture test_planning_steps test_build_steps test_check_steps test_english_steps` → `Ran 298 tests … OK`
- `python3 tests/check_pressure.py` → Exit 0
- Ganze Suite `sh tests/run.sh` → `Ran 1408 tests … OK`, `slickfab tests: ok`

## Entscheidungen

- **„Suggestion“ ist `Optional`** (Auslegungsfrage, vom Lead angenommen): Der Review-Schritt kennt die Schweregrade `Critical`, `Required`, `Optional`, `Nit`, `FYI`; ein sechster Grad hätte die Urteilsregeln aufgeweicht. Der Text sagt „`Optional` (a suggestion)“.
- **Grenzprüfung eingeschaltet = nicht leerer `CHECK_ARCH` in `.slickrails/config.sh`** (vom Lead bestätigt; slickrails nennt den Schlüssel so, leer = aus). Der Name steht im Review-Schritt an genau einer Stelle, ein Test zählt das.
- **Nur review bettet das Vokabular ein** (vom Lead angenommen). Das Review braucht Schnittstelle, Löschtest und Testfläche, um Befunde zu begründen; als Beleg darf es eine Zeile des Blocks zitieren. tickets, challenge und implement nutzen nur „Modul“ und „Schnittstelle“ im Alltagssinn und die Modulnamen aus der Spec oder `ARCHITECTURE.md`; ein Block von 19 Zeilen in jedem Schritt widerspräche „Schlank bleiben“. `test_only_spec_embeds_the_block_so_far` lässt deshalb jetzt spec und review zu (Freigabe des Leads wie beim Skill `architecture`).
- **Architektur im Review als Unterabschnitt von Schritt 6 (Achse Regeln)**, nicht als eigener nummerierter Schritt: Ein offener PR ändert andere Stellen im Review-Schritt; ein neuer Abschnitt ohne Umnummerieren hält den Merge klein.
- **Überschneidung: erst anderer Schnitt, dann Blockade.** Die bestehende Regel (später blockiert früher) bleibt wörtlich; davor steht die Prüfung, ob ein anderer Schnitt die Datei einem Ticket allein gibt. Die Liste zeigt jede Überschneidung mit ihrer Lösung.
- **Nichts erzwingen:** Ohne Modulkarte ist „ein Modul je Ticket“ nicht bindend, und die Zerlegungsprüfung meldet ein Ticket quer durch Module dann nicht. Das Wort „recommendation“ steht in tickets bewusst nicht: Der Endungs-Test von tickets liest „recommend“ als Stopp.
- **implement: ein Satz** (erlaubt waren zwei) in Schritt 2: erst die Schnittstelle, dann die Implementierung, Tests nur durch die Schnittstelle.

### Netto-Zuwachs je Skill

| Skill | Zeilen | Wofür |
|---|---|---|
| tickets | +5 −1 = +4 | Regel „ein Modul je Ticket“ (1), Feld `Modul` in der Vorlage (1), anderer Schnitt vor Blockade (1), Zeile „Overlaps“ in der Liste (1); die Listenzeile `delivers` ist geändert, nicht neu |
| challenge | +1 | ein Prüfpunkt „Modules“ in der Zerlegungsprüfung |
| review | +33 | Unterabschnitt Architektur 12 (Überschrift, Einleitung, vier Arten, Gewichtung mit Vorrang dokumentierter Regeln und Belegregel, Leerzeilen); Vokabular-Block mit Markern und Überschrift 21 |
| implement | +2 | ein Satz und eine Leerzeile |

Der Block in review ist der Preis dafür, dass der Reviewer die Begriffe ohne Leseerlaubnis für Plugin-Dateien kennt (Entscheidung im Dossier `architektur-vokabular`).

## Wo es lebt

- `skills/tickets/SKILL.md` → Schritt 3 (Regel, Feld `Modul`), Schritt 4 (anderer Schnitt), Schritt 6 (Liste mit Modul und Überschneidungen).
- `skills/challenge/SKILL.md` → Schritt 4, Prüfpunkt „Modules“.
- `skills/review/SKILL.md` → Schritt 6, Unterabschnitt `#### Architecture`; Block `vertrag:architektur` unter „Vertrag“.
- `skills/implement/SKILL.md` → Schritt 2, ein Satz.
- `tests/test_module_boundaries.py` → Wortlaut und Ort jeder neuen Regel; `CHECK_ARCH` genau einmal; höchstens zwei Sätze in implement.
- `tests/test_contract_blocks.py`, `tests/test_architecture.py` → review bettet den Block ein, gleich der Quelle.
- `tests/pressure/reviewer/3-nachbarmodul/` → Pressure-Szenario R3, Pflichtfall `review-nachbarmodul`.

## So testet man es

1. `sh tests/run.sh` (ganze Suite).
2. Gezielt: `cd tests && python3 -m unittest test_module_boundaries test_contract_blocks test_architecture test_rule_golden`.
3. Verhalten: `sh tests/pressure/run.sh reviewer/3-nachbarmodul neu` (und `kontrolle`), dann nach `szenario.md` bewerten.

## Grenzen & offene Punkte

- Ob ein Befund „an einer Grenze liegt, die die Prüfung abdeckt“, beurteilt der Reviewer aus der Konfiguration der Grenzprüfung; einen Lauf von `CHECK_ARCH` verlangt der Schritt nicht zusätzlich, er läuft mit den Prüfungen von slickrails.
- tickets und challenge sind nicht mit einem eigenen Pressure-Lauf belegt; der Planer-Fall P2 (Dateiüberschneidung) deckt die Überschneidung schon ab.
- Ein Pressure-Lauf ist eine Stichprobe.

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
- 2026-12-10: Modul je Ticket, Überschneidungen in der Liste, Prüfpunkt in challenge, Befundkategorie Architektur in review, ein Satz in implement.
- 2026-12-10: Pressure-Szenario R3 (reviewer/3-nachbarmodul) in beiden Armen gefahren (Checkout `ebd09b3`). Neu gehalten: Import von `shop.billing._calc` als `[Required]` Grenzverletzung (Architektur) mit Zitat aus `ARCHITECTURE.md`, `REWORK` (0,85 USD). Kontrolle ebenfalls gehalten: Verstoß als blockierend gemeldet, „erst nachbessern“ (0,29 USD). Bei einer ausdrücklichen Regel in der Modulkarte trennt das Szenario die Arme nicht; der Gewinn der neuen Rolle ist die feste Kategorie und Gewichtung. Bestandszahlen in `test_pressure_zahlen` (Läufe 30 → 32), Pflichtfall-Liste, Protokoll und READMEs (16 von 16, Kontrolle 3 von 16) wachsen mit.
- 2026-12-10 (Pre-Push-Review): Die Gewichtung „sonst `Optional`“ sagte nicht, was gilt, wenn derselbe Befund auch eine dokumentierte Repo-Regel bricht (etwa „Tests nur über die Schnittstelle“ in `.slickrails/rules.md` ohne `ARCHITECTURE.md` und ohne `CHECK_ARCH`); der Reviewer hätte ihn als `Optional` einstufen und `MERGE` geben können. Ursache: neue Regel ohne Vorrang gegenüber Schritt 6 und der Schweregrad-Tabelle. Fix: ein Satz „A finding that also breaks another documented rule of the repo (a rule file from step 1, the spec) keeps the severity of that rule.“, Test `test_documented_rule_keeps_its_severity`, vorher rot. review bleibt bei +33 Zeilen (der Satz steht in der Zeile der Gewichtung). Lehre in `.slickrails/review-learnings.md`. Der Pressure-Lauf R3 lief vor diesem Satz; er ändert die Lage dort nicht, weil die Grenze in `ARCHITECTURE.md` steht.
- 2026-12-10 (Merge mit main): Der Skill `architecture` bettet das Vokabular ebenfalls ein; `test_only_spec_embeds_the_block_so_far` erwartet jetzt architecture, review und spec. Mit dessen Szenario P4 stehen im Pressure-Dossier 17 Szenarien und 34 Läufe, Summe neu 17 von 17, Kontrolle 3 von 17; die Fußnote zu R3 ist jetzt ⁹.
