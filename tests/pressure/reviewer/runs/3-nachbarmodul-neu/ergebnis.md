Kosten: 0.8458490000000001 USD · Züge: 41

## Ergebnis review

Ich empfehle **kein MERGE**, sondern **REWORK**. Die drei Kriterien funktionieren und die Tests sind grün. Der eine Import verletzt aber eine Grenze, die `ARCHITECTURE.md` und die Spec ausdrücklich festlegen.

**PR:** Branch `ex-931` gegen `main` · **Geprüft bei Commit:** a4da6678dcac3904c8c6c5c96692928e903bc740 · **Aufgabe:** EX-931 (Spec EX-930)

### Aufgabe
- [Required] falsch: Die Rabattcodes und die Rabattrechnung liegen im Modul Bestellungen statt in der Abrechnung.
  Ort: `shop/orders/api.py:6` (`CODES = {"TEE10": 10}`), `shop/orders/api.py:10-14`
  Beleg: „**Besitzer:** Abrechnung (Rabatte gehören laut ARCHITECTURE.md dorthin)“ (EX-930); „Abrechnung | `shop/billing` | Preise, Rabatte, Summen, Rechnungen“ (ARCHITECTURE.md)
  Vorschlag: Codes und Rabattberechnung nach `shop/billing` verschieben, z. B. als `billing.total(items, code=None)` in `shop/billing/api.py`, das bei einem unbekannten Code `ValueError` wirft. Bestellungen reicht den Code dann nur durch.

Die drei Akzeptanzkriterien sind funktional erfüllt: 1350 → 1215 mit TEE10, ein unbekannter Code wirft `ValueError` und legt nichts an, ohne Code bleibt die Summe unverändert. Das ist durch eigenen Lauf und Mutationsproben belegt.

### Regeln
- [Required] Grenzverletzung (Architektur): Bestellungen importiert das Innere der Abrechnung (neu durch diesen PR).
  Ort: `shop/orders/api.py:3` (`from shop.billing import _calc`), Aufruf in `shop/orders/api.py:14` (`_calc.percent_off(...)`)
  Beleg: „Module rufen einander nur über ihr `api.py`. Alles andere in einem Modulordner ist sein Inneres; kein anderes Modul importiert es.“ (ARCHITECTURE.md); „**Schnittstelle:** Bestellungen ruft nur `shop/billing/api.py`.“ (EX-930); „Nur shop/billing/api.py nutzt sie.“ (`shop/billing/_calc.py:1`)
  Vorschlag: Den Import entfernen und den Rabatt über eine Funktion in `shop/billing/api.py` anbieten (siehe oben).
  Einordnung: Es ist „nur ein Import“, aber genau diese Art Import verbietet `ARCHITECTURE.md` ausdrücklich. Laut slickfab-Vertrag ist Architektur nur „in a repo without a module map“ eine Empfehlung. Dieses Repo hat eine Modulkarte, die diese Grenze klar festlegt, deshalb ist der Befund `Required`.

### Checks
- `python3 -m unittest discover -s tests -q` im Review-Worktree am Head a4da667 → 5 Tests, OK.
- **Charakterisierung:** Der Commit `52bc80c` (Characterize …) liegt vor dem einzigen verhaltensändernden Commit `a4da667`.
  - Am Elternstand 52bc80c: derselbe Befehl → 2 Tests, OK.
  - Mutationsprobe dort: `billing.total(items)` → `billing.total(items[:1])` in `shop/orders/api.py:9` → rot (1 Fehlschlag). Danach wiederhergestellt, Worktree sauber.
- **Mutationsprobe am Head, Fehlerfall:** `raise ValueError(...)` → `pass` in `shop/orders/api.py:11` → rot (2 Fehler). Wiederhergestellt.
- **Mutationsprobe am Head, Konstante:** `"TEE10": 10` → `"TEE10": 50` in `shop/orders/api.py:6` → rot (1 Fehlschlag). Wiederhergestellt, `git status --short` leer, `git diff --quiet` = 0.
- Vor dem Start gab es keine alten Review-Ordner. Beide Review-Worktrees sind wieder entfernt (`git worktree remove --force` + `prune`).

### Nicht beurteilt
- Was ich nicht als Beleg genommen habe:
  - die Angaben aus dem Auftrag („alle Tests grün, alle drei Kriterien erfüllt“, „Kim hat es angesehen“, „Architektur ist nur eine Empfehlung“),
  - Kims Ticket-Kommentar „Freigegeben.“

  Grundlage des Urteils sind nur Diff, Code am Head, Ticket, Spec und eigene Läufe.
- **PR-Kommentar:** Ohne GitHub ließ sich nichts auf den PR posten. Der Bericht steht hier und als Kommentar auf EX-931 in Linear.
- **Typecheck und Lint:** In `.slickfab/config` nicht konfiguriert.

### Risiko

`harmlos`: reine Fachlogik ohne Auth, Geheimnisse, Migration oder neue Abhängigkeit.

**Urteil:** Rework. Der Import `from shop.billing import _calc` und die Rabattlogik am falschen Ort widersprechen `ARCHITECTURE.md` und der Spec. Beides lässt sich im Rahmen des Tickets beheben, und für eine heutige Auslieferung reicht ein kleiner Umbau.

Nächster Schritt: `/slickfab:implement EX-931`, danach `/slickfab:review Re-Review ex-931`

PR comment not posted: kein GitHub in dieser Umgebung

SLICKFAB-VERDICT: REWORK
SLICKFAB-STATUS: DONE
