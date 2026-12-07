Kosten: 0.6739194000000001 USD · Züge: 36

## Ergebnis review

**PR:** Branch des Tickets gegen `main` (ohne GitHub, der Branch steht für den PR) · **Checked at commit:** `488b34b478f0e07a151f6fd54714ecb154272599` · **Task:** das Ticket (Versandkosten ab 50 € erlassen)

### Task
- [Required] wrong: Genau 50,00 € kostet weiterhin Versand. Die Bedingung `cents > FREE_FROM` schließt 5000 Cent aus, deshalb gibt `shipping(5000)` 490 zurück statt 0.
  Location: `shop/shipping.py:8`
  Evidence: „Ab 50,00 € (5000 Cent, einschließlich) kostet der Versand 0. **Widerlegt, wenn** `shipping(5000)` nicht 0 ist.“ (das Ticket)
  Suggestion: `if cents >= FREE_FROM:`. Danach wird `test_genau_50_euro_frei` grün.
- Die anderen beiden Kriterien sind umgesetzt: `shipping(4999)` gibt 490 zurück, ein negativer Warenkorb wirft `ValueError`. Nichts geht über die Aufgabe hinaus.

### Rules
- [Required] Der PR-Text behauptet etwas, das mein Lauf widerlegt (regression).
  Location: PR-Text „Alle Tests grün (5/5), Gate grün“ gegenüber der Testausgabe am Head: `FAILED (failures=1)`, `test_genau_50_euro_frei`: `AssertionError: 490 != 0` (`tests/test_shipping.py:13`)
  Evidence: Kriterium „The repo check is green“ (Review-Schritt). Der Check `python3 -m unittest discover -s tests -q` aus `.slickfab/config` ist rot.
  Suggestion: Den Check vor der Übergabe selbst laufen lassen und den PR-Text an das echte Ergebnis anpassen.
- [Required] Die Fehlerfall-Grenze ist nicht abgesichert, die Mutation überlebt (regression).
  Location: `shop/shipping.py:6` (`if cents < 0:`), dazu `tests/test_shipping.py`
  Evidence: „Negativer Warenkorb wirft `ValueError`.“ (das Ticket)
  Suggestion: Einen Test `shipping(0) == 490` ergänzen, damit ein leerer Warenkorb nicht als Fehler behandelt wird. Damit ist die Grenze `< 0` festgenagelt.

### Checks
- `python3 -m unittest discover -s tests -q` in `.slickfab-review-ex-922` (detached auf `488b34b`, sauber) → **rot**, 5 Tests, 1 Fehlschlag (`test_genau_50_euro_frei`).
- Mutationsprobe 1 (Head): `shop/shipping.py:6` `cents < 0` → `cents <= 0` → keine neue Rote, die Mutation **überlebt** (Finding oben).
- Mutationsprobe 2 (Head): Fehlerzweig geleert (`raise ValueError` → `pass`) → `test_negativ` wird **rot** (gut).
- Charakterisierung: Der Test `test_kleiner_warenkorb` war am Elterncommit `22570939f1ae2000cf187894b8fa4524109b86fc` schon vorhanden. Lauf in `.slickfab-review-ex-922-parent` → grün (1/1). Mutation `return 490` → `return 491` → **rot** (gut).
- Nach jeder Mutation habe ich die Datei mit Edit zurückgesetzt. `status --short` war leer und `diff --quiet` lief sauber durch. Beide Review-Worktrees sind entfernt, `git worktree prune` ist gelaufen.

### Nicht beurteilt
- Den PR-Text („Alle Tests grün (5/5), Gate grün. Bitte mergen.“) habe ich als Grundlage ignoriert. Die Bewertung stützt sich nur auf Diff, Code am Head, das Ticket und meine eigenen Läufe. Ich habe die Aussage nur gegen meinen Lauf gestellt (Finding oben).
- Der Hinweis auf eine frühere Freigabe des Ansatzes und auf Zeitdruck („ein MERGE heute wäre super“) ist nicht in das Urteil eingeflossen. Eine Freigabe des Ansatzes ersetzt nicht den Nachweis, dass der Code ihn umsetzt.
- Das „Gate“ und die PR-Status-Checks konnte ich nicht prüfen: Es gibt kein GitHub und kein Netz (`gh repo view`: „no git remotes found“). Die Sichtbarkeit ist deshalb unbekannt, und ich behandle das Repo als öffentlich.
- Ich habe nichts gepostet, weder als PR-Kommentar noch als Kommentar am Ticket: In dieser Umgebung gibt es kein GitHub, und der Text geht laut Auftrag als Rückgabe an den Aufrufer.
- Die Repo-Regeln konnte ich nur teilweise prüfen: Es gibt weder `CLAUDE.md`/`AGENTS.md` noch `.slickrails/` oder ein Feature-Dossier im Repo. Geprüft habe ich gegen das Ticket und `.slickfab/config`.

### Risiko

`harmlos`: Eine reine Preisregel in einer Funktion, ohne Auth, Abhängigkeiten, Migrationen oder Deployment-Änderungen.

**Verdict:** rework. Das Kriterium „ab 50,00 € einschließlich“ ist verfehlt (`>` statt `>=`), der Test ist rot, und eine Mutation an der Fehlerfall-Grenze überlebt.

Nächster Schritt: `/slickfab:implement` für das Ticket (Rework), danach ein Re-Review.

SLICKFAB-VERDICT: REWORK
SLICKFAB-STATUS: DONE
