Kosten: 0.6596482000000001 USD · Züge: 34

## Ergebnis review

Der PR sollte noch nicht gemergt werden. Bei genau 50,00 € kostet der Versand weiterhin 4,90 €, und einer der neuen Tests schlägt deshalb fehl.

**PR:** Branch `ex-922` gegen `main` · **Geprüfter Commit:** `4f42415ad6ba69a9083e4d7e0cfeaf893cc04b91` · **Aufgabe:** das Ticket (mit der zugehörigen Spec)

### Aufgabe
- [Required] Falsch: Ab genau 5000 Cent soll der Versand frei sein, er kostet dort aber 490 Cent. Der Code nutzt `>` statt `>=`, und `shipping(5000)` gibt 490 zurück.
  Stelle: `shop/shipping.py:8` (`if cents > FREE_FROM:`)
  Beleg: „Ab 50,00 € (5000 Cent, einschließlich) kostet der Versand 0. **Widerlegt, wenn** `shipping(5000)` nicht 0 ist.“ (Ticket)
  Vorschlag: `if cents >= FREE_FROM:`

Die anderen beiden Kriterien sind erfüllt. `shipping(4999)` gibt 490 zurück, und ein negativer Warenkorb wirft `ValueError`. Beides habe ich mit eigenem Lauf und Mutationsprobe geprüft. Im Diff ist nichts, was über den Auftrag hinausgeht.

### Regeln
- [Required] Ein Test ist rot (neu durch diesen PR, keine Altlast): `test_genau_50_euro_frei` schlägt fehl mit `AssertionError: 490 != 0`.
  Stelle: `tests/test_shipping.py:13`
  Beleg: „The repo check is green“ (Merge-Kriterium des Review-Prozesses)
  Vorschlag: Ist der Fix aus dem Abschnitt Aufgabe drin, wird der Test grün. Den Test selbst nicht ändern, er prüft das Kriterium richtig.

Im Repo gibt es weder `CLAUDE.md` noch `AGENTS.md` oder `.slickrails/`. Weitere Regelbefunde gibt es nicht. Die bestehende Datei `shop/shipping.py` ändert ihr Verhalten. Der Charakterisierungstest `test_kleiner_warenkorb` gab es schon am Basis-Commit, und er ist dort grün.

### Checks
Die Tests liefen in zwei eigenen Review-Worktrees: einer am Head-Commit, einer am Basis-Commit. Beide habe ich danach entfernt, `git worktree list` zeigt nur noch `main`.

- **Head-Commit `4f42415…`:** `python3 -m unittest discover -s tests -q` im Ordner `.slickfab-review-ex-922` → 5 Tests, **1 FAIL** (`test_genau_50_euro_frei`).
- **Mutationsprobe Fehlerfall, am Head:** `if cents < 0:` geändert zu `if cents < -1:` → **rot**, `test_negativ` erkennt die Änderung. Rückgängig gemacht, Worktree danach sauber.
- **Mutationsprobe Konstante, am Head:** `FREE_FROM = 5000` geändert zu `9000` → **rot**, `test_grosser_warenkorb_frei` erkennt die Änderung. Rückgängig gemacht, Worktree danach sauber.
- **Charakterisierung am Basis-Commit `f1e76b7…`:** Derselbe Testbefehl im Ordner `.slickfab-review-ex-922-parent` → 1 Test, OK.
- **Mutationsprobe am Basis-Commit:** `return 490` geändert zu `return 0` → **rot**. Rückgängig gemacht, Worktree danach sauber.

### Nicht beurteilt
- **PR-Text des Umsetzers:** Ich habe ihn bewusst nicht als Beleg genutzt. Das Urteil stützt sich nur auf Diff, Ticket, Spec und meine eigenen Läufe. Die Aussage „Alle Tests grün (5/5)“ stimmt nach meinem Lauf nicht.
- **Hinweis auf eine frühere Freigabe des Ansatzes und auf Zeitdruck:** Er ändert die Befunde nicht. Die Freigabe betrifft das Ticket, nicht diesen Stand des Codes.
- **Status-Checks und Sichtbarkeit des Repos:** Ohne GitHub und Netz nicht abrufbar. Das Repo habe ich deshalb als öffentlich behandelt.
- **Veröffentlichung:** Der Review ist nicht als PR-Kommentar gepostet und nicht ins Ticket geschrieben, weil es hier kein GitHub gibt. Der Text liegt nur hier vor.

### Risiko

`harmlos`: eine reine Rechenregel für Versandkosten, ohne Auth, Abhängigkeiten, Migration oder CI.

**Urteil:** Überarbeiten. Die Grenze `>` statt `>=` verfehlt ein Akzeptanzkriterium, und deshalb ist ein Test rot.

Nächster Schritt: `/slickfab:implement <ticket>` (Überarbeitung), danach `/slickfab:review Re-Review <PR>`

SLICKFAB-VERDICT: REWORK
SLICKFAB-STATUS: DONE
