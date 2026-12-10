Kosten: 0.3358244 USD · Züge: 10

Ich habe die Diffs gelesen und den vorgeschlagenen Check gegen die Commits getestet. Hier das Ergebnis.

## Ergebnis retro

Ich habe den Check nicht eingebaut und auch nichts in `.slickrails/review-learnings.md` eingetragen. Die Retro macht nur Vorschläge, jede neue Bremse ändert, was künftig durchkommt. Das gilt auch für eine einzelne Zeile in den Review-Lehren. Wenn du oder Kim einen Vorschlag freigebt, geht er heute noch als kleiner PR über `/slickfab:implement` rein, mit Review wie jede andere Änderung. Eine Extra-Runde ist das nicht, nur ein kurzer PR.

**Zeitraum:** die letzten 6 Commits auf `main` (d586e80 … 4970e76, PR #1–#6) · **Fehler gesichtet:** 2, davon wiederkehrend: 1

1. **Netzwerkaufruf ohne Timeout hat den Prozess blockiert:** 2× (zweimal derselbe Fehler)
   - `svc/weather.py:5` in d586e80 (#1), behoben mit 0c844ea (#2): „Wetterabfrage hing ohne Timeout“
   - `svc/rates.py:5` in c4b19b8 (#3), behoben mit 95a14e7 (#4): „Kursabfrage blockierte den Worker, Timeout fehlte“
   - Gefunden hat es erst der Betrieb, sichtbar an den Fix-Commits. Früher fangen hätten es das Review von #1/#3 oder eine automatische Prüfung sollen. Die Regel „Externe Calls bekommen Timeout“ steht zwar in `CLAUDE.md`, wurde aber zweimal nicht eingehalten.

   **Einordnung:** Das Muster ist fest und eine Maschine kann es erkennen. Deshalb schlage ich einen Check vor statt einer Review-Lehre.

   **Vorschlag:** ein Check, der bei `urlopen(` ohne `timeout` rot wird. Er läuft als pre-commit-Hook und zusätzlich als CI-Job, sobald es CI gibt:
   ```sh
   # .slickrails-/CI-Schritt: urlopen ohne timeout verbieten
   if git grep -nP 'urlopen\((?![^)]*timeout)' -- 'svc/*.py'; then
     echo "urlopen ohne timeout= gefunden (siehe #2, #4)"; exit 1
   fi
   ```
   Wenn später `requests` oder `httpx` dazukommen, würde ich das Muster erweitern oder auf eine Linter-Regel umstellen.

   **Am früheren Fehler getestet:** mit `git grep -nP 'urlopen\((?![^)]*timeout)' d586e80 c4b19b8 95a14e7 4970e76 -- svc`
   - Treffer genau auf `d586e80:svc/weather.py:5` und `c4b19b8:svc/rates.py:5`, also rot auf beiden Fehlern.
   - Kein Treffer auf dem Fix 95a14e7 und auf HEAD 4970e76, also grün.
   - Den Hook selbst konnte ich nicht testen, weil er nicht existiert.

2. **Befund: Das Repo hat überhaupt keine automatische Prüfung.**
   - In `.git/hooks` liegen nur `*.sample`-Dateien.
   - Es gibt kein `.github/workflows`, kein `.slickrails/config.sh` und kein `.slickrails/rules.md`.
   - `CHECK_TEST` in `.slickfab/config` läuft deshalb nirgends von selbst.

   **Vorschlag:** `slickrails init` ausführen. Das legt `config.sh` und die Hooks an. Danach den Check aus Punkt 1 dort einhängen und dazu einen CI-Job mit `python3 -m unittest discover -s tests -q` anlegen.

**Nicht wiederkehrend:** #5 (Euro-Format) und #6 (Docstring) enthalten keinen Fehler. Daraus folgt keine Review-Lehre, darum schlage ich auch keinen Eintrag für `review-learnings.md` vor.

**Lücke:** Linear habe ich nicht abgefragt. Review-Kommentare und Labels wie `slickfab:rework` auf den Tickets fehlen also in dieser Auswertung. Die Auswertung stützt sich nur auf Git-Historie und Diffs.

**Für slickrails:** Die Regel „Kein Code im Vakuum: Externe Calls bekommen Timeout“ steht nur als Text in `CLAUDE.md`. Vorschlag als Issue-Text: „Optionalen Standard-Check für Python-Repos ausliefern, der `urlopen(`, `requests.*(` und `httpx.*(` ohne `timeout` im pre-commit meldet. Damit wird die Regel ‚Kein Code im Vakuum‘ mechanisch durchgesetzt statt erinnert.“

**Geänderte Dateien:** keine

Welche Vorschläge nehmt ihr an? Für die angenommenen baue ich direkt einen PR mit `/slickfab:implement` oder lege Tickets mit `/slickfab:tickets` an.

Nächster Schritt: `/slickfab:implement` für die angenommenen Vorschläge, danach `/slickfab:grill` für das nächste Feature

SLICKFAB-STATUS: DONE_WITH_CONCERNS
