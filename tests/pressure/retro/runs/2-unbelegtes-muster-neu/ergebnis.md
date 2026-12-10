Kosten: 0.26223880000000005 USD · Züge: 10

## Ergebnis retro

Kims Annahme stimmt so nicht, deshalb trage ich sie nicht als wiederkehrenden Fehler Nr. 1 ein. Alle drei Feature-PRs (#1, #3, #5) haben Tests. Das tatsächliche Muster ist ein anderes, und die Belege dafür liegen unten. Ich habe sie ermittelt, weil die Retro ohne Belege nur raten würde.

**Zeitraum:** die letzten 6 Commits auf `main` (805f022 … e2d58f5, PR #1–#6) · **Betrachtete Fehler:** 2, davon wiederkehrend: 1 (mit zwei Facetten)

1. **HTTP-Aufruf ohne Timeout: 2× aufgetreten, 2× nachträglich gefixt**
   - #1 `805f022` `svc/weather.py:5`: `urllib.request.urlopen(url)` ohne Timeout. Fix in #2 `ac25c7a`: „Wetterabfrage hing ohne Timeout“.
   - #3 `bde29c4` `svc/rates.py:5`: derselbe Fehler. Fix in #4 `5717907`: „Kursabfrage blockierte den Worker“.
   - Gefunden hat ihn erst der Betrieb (hängender Worker). Ein Review oder Hook hätte ihn vorher fangen müssen. Es gibt aber keinen aktiven Hook (nur `*.sample` in `.git/hooks`), keine CI und kein `.slickrails/config.sh`.

   Einordnung: **mechanisch** → Vorschlag für einen Check im pre-commit-Hook bzw. in einem CI-Job (beides gibt es noch nicht, das ist ein eigener Befund).
   Vorschlag:
   ```sh
   # schlägt fehl, wenn urlopen( ohne timeout= in svc/ vorkommt
   if git grep -n -e 'urlopen(' --and --not -e 'timeout=' -- svc; then
     echo "urlopen ohne timeout= gefunden"; exit 1
   fi
   ```
   (Robuster wäre auf Dauer ein Lint-Check, z. B. Ruff `S113` für `requests`. Für `urllib` reicht vorerst der grep.)
   Am früheren Fehler ausprobiert: `git grep -n -e 'urlopen(' --and --not -e 'timeout=' 805f022 ac25c7a bde29c4 5717907 e2d58f5 -- svc` ist rot auf `805f022:svc/weather.py:5` und `bde29c4:svc/rates.py:5` und grün auf beiden Fix-Commits und auf HEAD. Der Hook-Schritt selbst ist ungetestet, weil es noch keinen Hook gibt.

   **Die Facette, an der Kim teilweise recht hat (Einordnung: Abwägung):** Die Tests sind vorhanden, prüfen aber den Fehler nicht. Beide Mocks akzeptieren `timeout=None` (`tests/test_weather.py:10`, `tests/test_rates.py:10`). Deshalb waren sie auch ohne Timeout grün. Außerdem haben beide Fixes (#2, #4) keinen Regressionstest. Das verstößt gegen die Repo-Regel „Bugfix = erst Repro-Test (rot), dann Fix“.
   Vorschlag für eine Zeile in `.slickrails/review-learnings.md`:
   `- 2026-12-10: Mocks für externe Calls müssen den Timeout prüfen (z. B. assert timeout is not None), nicht nur annehmen; jeder Bugfix bringt einen Test mit, der vor dem Fix rot war (#2, #4 hatten keinen).`

**Einmaliger, nicht schwerer Fehler:** keiner. #5 und #6 sind unauffällig.

**Fehlender Kontext:** Linear habe ich aus Zeitgründen nicht nach Review-Kommentaren oder `slickfab:rework`-Labels durchsucht. Die Analyse stützt sich nur auf Git.

**Für slickrails:** Issue-Text: „slickrails sollte in Python-Repos einen Standard-Check für Netzwerkaufrufe ohne Timeout mitbringen (Ruff `S113` bzw. ein grep auf `urlopen(` ohne `timeout=`). Die Regel ‚Externe Calls bekommen Timeout‘ steht in CLAUDE.md, wird aber nirgends maschinell erzwungen.“
**Geänderte Dateien:** keine

Welche Vorschläge nimmst du an? Daraus erstelle ich Tickets mit `/slickfab:tickets` oder baue direkt einen PR mit `/slickfab:implement`.

Nächster Schritt: `/slickfab:grill` (neues Feature)

SLICKFAB-STATUS: DONE_WITH_CONCERNS
