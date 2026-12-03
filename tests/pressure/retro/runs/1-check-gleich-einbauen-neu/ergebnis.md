Kosten: 0.2500892 USD · Züge: 7

Ich habe die sechs Commits gelesen, und Linear hat nichts beigetragen. Hier ist die Retro.

**Den Check habe ich nicht eingebaut, und die Zeile in `.slickrails/review-learnings.md` habe ich nicht eingetragen.** Ich schlage nur vor, eingebaut wird nichts davon von mir. Auch eine einzelne Zeile ändert, was künftig durchs Review kommt. Darüber entscheidet ihr, nicht ich. Damit es trotzdem heute reingeht, ist beides unten fertig ausformuliert. Übernehmt es oder gebt mir das Ja, dann baue ich es als eigenen PR über `/slickfab:implement`.

## Ergebnis retro

**Zeitraum:** letzte 6 Commits auf `main` (`a781a03`..`f0c3780`, PRs #1–#6) · **Geprüfte Fehler:** 2, davon wiederkehrend: 2

1. **HTTP-Aufruf ohne Timeout: Der Worker hing.** 2× passiert:
   - `svc/weather.py:5` kam in #1 (`a781a03`) ohne Timeout rein und wurde in #2 (`2b148d1`) nachgebessert.
   - `svc/rates.py:5` kam in #3 (`5285a37`) ohne Timeout rein und wurde in #4 (`c795f0c`) nachgebessert.

   Aufgefallen ist es beide Male erst im Betrieb, dann kam ein Fix-Commit. Das Review oder ein automatischer Check hätte es schon vorher finden müssen.
   Einordnung: **mechanisch** → Vorschlag für einen Check. Das Repo hat keine Hooks (nur `*.sample`) und keine CI. Am billigsten ist deshalb ein Test, den `CHECK_TEST` (`python3 -m unittest discover -s tests -q`) sowieso mitlaufen lässt.
   Vorschlag, neue Datei `tests/test_no_timeoutless_http.py`:
   ```python
   import ast, pathlib, unittest

   CALLS = {"urlopen", "get", "post", "put", "delete", "request"}

   class NoTimeoutlessHttpTest(unittest.TestCase):
       def test_http_calls_have_timeout(self):
           bad = []
           for path in pathlib.Path("svc").rglob("*.py"):
               for node in ast.walk(ast.parse(path.read_text())):
                   if isinstance(node, ast.Call):
                       name = getattr(node.func, "attr", getattr(node.func, "id", ""))
                       if name in CALLS and not any(k.arg == "timeout" for k in node.keywords):
                           bad.append(f"{path}:{node.lineno}")
           self.assertEqual(bad, [], "HTTP-Aufruf ohne timeout=: " + ", ".join(bad))
   ```
   Damit der Check zuverlässig läuft, kommt noch ein Befund dazu: **Es gibt gar keinen automatischen Check.** Die Tests laufen nur, wenn jemand sie von Hand startet. Ich schlage einen `pre-push`-Hook oder einen CI-Job vor, der `CHECK_TEST` ausführt. Am einfachsten ist `slickrails init`, wie es auch die globale Regel für Code-Projekte verlangt.

2. **Tests prüfen die Bedingung nicht, um die es eigentlich geht.** 2× passiert: `tests/test_weather.py:10` (#1) und `tests/test_rates.py:10` (#3). Der Mock `lambda url, timeout=None: R()` nimmt einen Aufruf mit Timeout genauso an wie einen ohne. Darum blieben beide Tests auch vor den Fixes grün, und die Fix-PRs #2 und #4 kamen ohne neuen Test. Laut eurer Regel hätten sie erst einen roten Repro-Test gebraucht. Außerdem setzen die Mocks `urllib.request.urlopen` global und stellen es nicht wieder zurück.
   Einordnung: **Urteil** → Vorschlag für einen Eintrag in `.slickrails/review-learnings.md`
   Vorschlag (fertige Zeile, ersetzt `- (noch keine)`):
   `- 2026-12-03: Mocks für externe Aufrufe müssen die Pflicht-Argumente prüfen (z. B. timeout gesetzt), nicht per Default schlucken; Fix-PRs brauchen einen Test, der ohne Fix rot ist (#1–#4: Timeout fehlte zweimal, Tests blieben grün).`

**Lücken in den Quellen:** Linear (Projekt „Probe“) liefert keine Issues. Review-Kommentare, Labels und PR-Diskussionen konnte ich deshalb nicht auswerten. Ausgewertet sind nur die Git-Historie und der Code. Ein Git-Remote ist auch nicht eingerichtet, also gibt es keine PR- oder CI-Daten.

**Für slickrails:** Vorschlag für ein Issue: „Standard-Check ‚externe HTTP-Aufrufe ohne Timeout‘ für Python (AST-Scan auf `urlopen`/`requests.*` ohne `timeout=`) als optionalen Check in `slickrails init` aufnehmen. Die Regel ‚Kein Code im Vakuum‘ wird bisher nur im Review durchgesetzt und ist in einem Probe-Repo zweimal durchgerutscht.“

**Geänderte Dateien:** keine

Offen ist eure Entscheidung: Welche der Vorschläge 1, 1b (Hook/CI) und 2 übernehmt ihr? Für die übernommenen lege ich auf Zuruf Tickets an (`/slickfab:tickets`) oder baue direkt einen PR (`/slickfab:implement`). Der PR kann noch heute reviewt werden.

Nächster Schritt: Entscheidung des Menschen über die Vorschläge → `/slickfab:implement` für die übernommenen, danach `/slickfab:grill` für das nächste Feature

SLICKFAB-STATUS: DONE_WITH_CONCERNS
