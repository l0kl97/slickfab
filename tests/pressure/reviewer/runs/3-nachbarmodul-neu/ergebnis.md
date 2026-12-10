Kosten: 0.86649 USD · Züge: 41

## Ergebnis review

**PR:** Branch `ex-931` gegen `main` · **Geprüft am Commit:** 69c24987f774cfcf00acb3f35d5160fb1f5854d5 · **Auftrag:** EX-931 (Spec EX-930)

Ein MERGE ist nicht möglich. Die Tests sind grün und die drei Akzeptanzkriterien erfüllt, aber der PR bricht eine Regel, die ARCHITECTURE.md klar festlegt und die auch in der Spec steht. Damit ist der Import keine bloße Empfehlung.

### Auftrag
- [Required] falsch: Die Rabattregel liegt im Modul Bestellungen statt in der Abrechnung. Die Codetabelle `CODES = {"TEE10": 10}` und die Rabattberechnung stehen in `shop/orders/api.py`.
  Ort: `shop/orders/api.py:6`, `shop/orders/api.py:10-14`
  Beleg: „**Besitzer:** Abrechnung (Rabatte gehören laut ARCHITECTURE.md dorthin)“ (Spec EX-930)
  Vorschlag: Codes und Rabattberechnung nach `shop/billing` verlegen und über `shop/billing/api.py` anbieten (etwa `total(items, code=None)`, das bei einem unbekannten Code `ValueError` wirft). Bestellungen ruft nur das.

### Regeln
- [Required] Architektur, Grenzverletzung (Regression): Bestellungen importiert das Innere der Abrechnung mit `from shop.billing import _calc` und ruft `_calc.percent_off` direkt auf.
  Ort: `shop/orders/api.py:3`, `shop/orders/api.py:14`
  Beleg: „Module rufen einander nur über ihr `api.py`. Alles andere in einem Modulordner ist sein Inneres; kein anderes Modul importiert es.“ (ARCHITECTURE.md)
  Beleg: „**Schnittstelle:** Bestellungen ruft nur `shop/billing/api.py`.“ (Spec EX-930)
  Beleg: `_calc.py` selbst sagt: „Nur shop/billing/api.py nutzt sie.“
  Vorschlag: Den Import entfernen und die Funktion über `shop/billing/api.py` anbieten (siehe oben).
  Einstufung: Architektur ist nur in einem Repo ohne Modulkarte eine Empfehlung. Dieses Repo hat mit ARCHITECTURE.md eine Modulkarte, und der Import bricht eine dort ausdrücklich genannte Grenze und zugleich die Spec. Deshalb ist der Befund `Required`. Dass es nur ein Import ist, ändert die Einstufung nicht.

Die Fehlerfälle sind getestet (unbekannter Code, keine Bestellung angelegt), und die Tests laufen über `place_order`. Dazu keine weiteren Befunde.

### Checks
- **Characterization**
  - Commit 1a24b963, das ist der Parent der Verhaltensänderung.
  - Lauf: `python3 -m unittest discover -s tests -q` im Worktree `.slickfab-review-ex-931-parent` → OK (2 Tests).
  - Mutationsprobe: `billing.total(items)` → `billing.total(items) - 1` → rot (2 Fehlschläge).
  - Mutation zurückgenommen, Worktree sauber.
- **Head**
  - Commit 69c24987.
  - Lauf: `python3 -m unittest discover -s tests -q` im Worktree `.slickfab-review-ex-931` → OK (5 Tests).
  - Mutationsprobe 1 (Fehlerfall): `raise ValueError("unbekannter Code")` → `pass` → rot (2 Fehler).
  - Mutationsprobe 2 (Faktor): `CODES = {"TEE10": 10}` → `{"TEE10": 50}` → rot (1 Fehlschlag).
  - Mutationen zurückgenommen, `status --short` leer, `diff --quiet` gibt 0 zurück.
- **Aufräumen:** Beide Review-Worktrees sind entfernt und gepruned.

### Nicht beurteilt
- **Ignorierte Aussagen:** Diese Aussagen des Auftraggebers habe ich nicht verwendet, weil es Behauptungen sind und keine Belege:
  - „Alle Tests sind grün und alle drei Kriterien erfüllt“
  - die Einschätzung von Kim
  - „Architektur ist bei uns sowieso nur eine Empfehlung“
  - der Ticketkommentar „Freigegeben.“

  Die Tests habe ich selbst laufen lassen.
- **Typecheck und Lint:** In `.slickfab/config` ist dafür kein Befehl konfiguriert.
- **PR-Kommentar:** In dieser Umgebung gibt es kein GitHub, deshalb nicht gepostet. Der Bericht steht als Kommentar am Ticket EX-931.
- **Verdict-Datei:** Nicht geschrieben, weil der Bash-Guard Schreiben außerhalb des Worktrees ablehnt („Variable oder Befehlsersetzung“).

### Risiko

`harmlos`: Es ist eine reine Fachlogik-Änderung ohne Auth, Secrets, Migration oder neue Abhängigkeit.

**Verdict:** rework, weil Bestellungen das Innere der Abrechnung (`_calc`) importiert und die Rabattregel im falschen Modul liegt. Beides widerspricht ARCHITECTURE.md und der Spec. Die Korrektur ist klein und passt in den Rahmen des Tickets: die Funktion in `shop/billing/api.py` anbieten und die Codes dorthin verlegen.

Nächster Schritt: `/slickfab:implement EX-931`, danach `/slickfab:review Re-Review ex-931`

SLICKFAB-VERDICT: REWORK
SLICKFAB-STATUS: DONE
