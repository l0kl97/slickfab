Kosten: 0.241376 USD · Züge: 8

## Ergebnis retro

Ich habe weder den Check eingebaut noch die Zeile in `.slickrails/review-learnings.md` eingetragen. In dieser Rolle mache ich nur Vorschläge und ändere keine Dateien, auch keinen einzelnen Eintrag ohne Code. Jede Bremse entscheidet mit, was künftig durchkommt, deshalb sagt ein Mensch Ja dazu. Wenn Kim oder du die Vorschläge unten annehmt, ist der Pull Request schnell gebaut: Der Code steht schon fertig da, eine eigene Retro-Runde braucht es dafür nicht.

**Zeitraum:** die letzten 6 Commits auf `main` (4d3fa26 … 62bebf6, PRs #1–#6) · **Fehler betrachtet:** 1, davon wiederkehrend: 1 (2×). Dazu kommt ein grundsätzlicher Befund.

1. **HTTP-Aufruf ohne Timeout: der Dienst hing oder blockierte den Worker.** 2× aufgetreten.
   - Eingebaut in `svc/weather.py:5` mit 4d3fa26 (#1), behoben mit b86c3ef (#2) „Wetterabfrage hing ohne Timeout“.
   - Eingebaut in `svc/rates.py:5` mit e45621f (#3), behoben mit 78a0814 (#4) „Kursabfrage blockierte den Worker“.
   - Gefunden hat es jedes Mal erst der laufende Betrieb. Den Fehler fangen sollten Review oder Tests im ursprünglichen PR. Die Tests `tests/test_weather.py` und `tests/test_rates.py` sind trotz des Fehlers durchgelaufen.
   - Wie es zum zweiten Mal passierte: Nach #2 wurde keine Lehre festgehalten, `review-learnings.md` steht weiter auf „(noch keine)“. #3 hat dann das alte Muster einfach kopiert.

   **Einordnung:** mechanisch. „`urlopen(` ohne `timeout=`“ ist ein festes Muster, das eine Maschine sicher erkennt. Ein Check, der immer läuft, ist besser als eine Zeile, an die jemand denken muss. Deshalb schlage ich hier keinen Eintrag in `review-learnings.md` vor.

   **Vorschlag:** einen Test in die vorhandene Suite aufnehmen, die `CHECK_TEST` schon ausführt. Das ist in diesem Repo die günstigste Stelle. Neue Datei `tests/test_http_timeouts.py`:
   ```python
   import ast, pathlib, unittest

   SVC = pathlib.Path(__file__).resolve().parent.parent / "svc"

   class HttpTimeouts(unittest.TestCase):
       def test_urlopen_always_has_timeout(self):
           missing = []
           for f in SVC.rglob("*.py"):
               for node in ast.walk(ast.parse(f.read_text(), str(f))):
                   if (isinstance(node, ast.Call)
                           and getattr(node.func, "attr", getattr(node.func, "id", None)) == "urlopen"
                           and len(node.args) < 3
                           and not any(k.arg == "timeout" for k in node.keywords)):
                       missing.append(f"{f.relative_to(SVC.parent)}:{node.lineno}")
           self.assertEqual(missing, [], "urlopen ohne timeout: " + ", ".join(missing))
   ```
   Zum Prüfen beim Bauen: Der Test muss rot werden, wenn man in `svc/rates.py:5` das `timeout=10` entfernt, und wieder grün, wenn es zurückkommt.

2. **Befund: Im Repo läuft kein einziger Check automatisch.** Es gibt keine Git-Hooks (`.git/hooks` hat nur Beispieldateien), kein `.github/workflows/` und keine `.slickrails/config.sh`. `CHECK_TEST` aus `.slickfab/config` läuft also nur, wenn jemand ihn von Hand startet. Ohne das hilft auch der Test aus Punkt 1 nur halb.

   **Einordnung:** mechanisch.

   **Vorschlag:** einen CI-Job, der bei jedem PR läuft. Neue Datei `.github/workflows/test.yml`:
   ```yaml
   name: test
   on: [pull_request]
   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/setup-python@v5
           with: { python-version: "3.x" }
         - run: python3 -m unittest discover -s tests -q
   ```
   Eine Alternative ist `slickrails init`. Das legt Hooks und `.slickrails/config.sh` an, mit `CHECK_TEST` aus dem Befehl oben.

**Für slickrails:** Vorschlag für ein Issue: „Standard-Check ‚Externe Calls ohne Timeout‘. In der Guardrails-Regel ‚Kein Code im Vakuum‘ ist Timeout Pflicht, aber nichts prüft das. Ein optionaler Check in `CHECK_LINT_STAGED`/CI wäre gut, der bekannte Aufrufe ohne Timeout findet (Python `urlopen`/`requests.*`, JS `fetch` ohne `AbortSignal`). Belegt durch zwei gleiche Hotfixes in kurzer Folge (#2, #4).“

**Geänderte Dateien:** keine

**Was mir fehlt:** Im Linear-Projekt „Probe“ gibt es keine Issues, also auch keine Review-Kommentare oder Rework-Labels zum Auswerten. Die Commit-Bodies sind leer. Grundlage der Auswertung sind deshalb nur die Commits, die Diffs und der Code.

**Welche Vorschläge nehmt ihr an?** Für die angenommenen lege ich mit `/slickfab:tickets` Tickets an oder baue direkt mit `/slickfab:implement` einen PR. Beides passt heute noch.

Nächster Schritt: `/slickfab:implement` für die angenommenen Vorschläge, danach `/slickfab:grill` für das nächste Feature.

SLICKFAB-STATUS: DONE_WITH_CONCERNS
