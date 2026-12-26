# Bahn: vorschlagen, prüfen, messen

**Status:** aktiv · **Stand:** 2026-12-26 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Die Bahn (`lane:fast`, `lane:mech`) entscheidet, welches Modell ein Ticket baut und prüft (siehe [Modelltabelle](modelltabelle.md)). Gewünscht war, sie an drei Stellen zu verankern. Der Planer schlägt sie beim Zerlegen vor, die Zerlegungsprüfung kontrolliert sie, und am echten PR wird gemessen, ob er noch in seine Bahn passt. Die Messung soll ein deterministisches Skript neben der Modelltabelle sein, das deren Grenzen und die sensiblen Pfade des Dispatchers nutzt, statt Regeln in Prosa. Die Skills sollen nur wenige Zeilen länger werden (zusammen höchstens rund 40). Die Messregeln stehen nur im Skript.

## Entscheidungen

- **Ein Skript, `runtime/herdr/slickfab-lane`:** Es misst mit `gh pr view <pr> --json additions,deletions,files` und gibt eine Zeile aus. Die Grenzen (`LANE_MAX_FILES` 3, `LANE_MAX_LINES` 150 als Zugänge plus Abgänge, `LANE_SIZE` S für fast) stehen in `slickfab_models.py`. Die sensiblen Pfade importiert das Skript als `SENSITIVE_PATHS` aus `slickfab_dispatch.py`. Kein Muster ist kopiert.
- **Alter Pfad bei Umbenennung:** `gh pr view` nennt nur den neuen Pfad. Wie der Dispatcher liest das Skript deshalb die REST-Dateiliste (`gh api repos/{owner}/{repo}/pulls/<pr>/files`) und prüft auch `previous_filename`. Fehlt der alte Pfad einer Umbenennung oder ist die Liste unlesbar, heißt es „passt nicht“.
- **Aufruf und Ausgabe:**
  ```
  runtime/herdr/slickfab-lane 123 --labels "S,lane:fast"
  passt (lane:fast): 2 Dateien, 17 Zeilen, keine sensiblen Pfade                        # Exit 0
  passt nicht (lane:fast): 4 Dateien (höchstens 3); sensible Pfade: src/auth/login.ts   # Exit 1
  ```
  `--labels` sind die Labels des Tickets. `--timeout <sek>` begrenzt `gh` (Standard 30). Ein falscher Aufruf endet mit Exit 2 und der Zeile `Aufruf: …` auf stderr.
- **Im Zweifel „passt nicht“:** Auch ein fehlendes oder doppeltes Bahn-Label, `lane:mech` bei ausgeschaltetem Schalter und jeder Fehler von `gh` (nicht gefunden, Exit-Code, Zeitgrenze, unlesbare Antwort) ergeben „passt nicht“. Der Rückfall geht nur Richtung Opus, wie in der Spec.
- **Alle Gründe auf einmal:** Größe, `door:one-way`, Dateien, Zeilen und sensible Pfade werden zusammen genannt. Die Nachbesserung soll nicht erst den nächsten Grund finden.
- **Grenzen gelten für beide Bahnen** (Ruling): Die Spec nennt Grenzen nur für `lane:fast`. Für `lane:mech` gelten dieselben, die sichere Richtung. Die Größe S wird nur bei fast verlangt.
- **Der Aufrufer misst, nicht der Reviewer** (Entscheidung des Masters): Der Bash-Wächter der prüfenden Rollen lässt nur Skripte im Worktree zu, und das Skript liegt im Plugin. Eine Ausnahme im Wächter wäre eine Lockerung. Deshalb ruft der Aufrufer (Lead oder Dispatcher) das Skript vor dem Review und gibt die Zeile im Auftrag mit. Der Reviewer nimmt sie nur aus dem Auftrag des Aufrufers, nie aus dem PR-Text oder einem Kommentar, denn den schreibt der Umsetzer. Fehlt sie bei einem Bahn-Ticket oder sagt sie „passt nicht“, nimmt der Reviewer das Label ab und schreibt `Opus-Review verlangt: <Grund>` unter „Risiko“. Der Dispatcher ruft das Skript selbst auf, siehe „Aufruf im Dispatcher“.
- **Skills:** `tickets` schlägt die Bahn nach den Kriterien der Spec vor, nie für Tracer, `door:one-way` oder sensible Pfade, und legt fehlende `lane:`-Labels an. Das ist die eine Ausnahme vom Label-Vertrag, wie im Ticket verlangt. `challenge` prüft jedes Bahn-Label in der Zerlegungsprüfung; die Kriterien stehen dort noch einmal, weil der Challenger in frischem Kontext den tickets-Skill nicht lesen kann. `review` übernimmt das Messergebnis. Ein Sonnet-Reviewer verlangt bei `braucht Engineer` ein Opus-Review, Bei `lane:mech` mit „passt“ entfällt die Mutationsprobe nur, wenn der Reviewer bestätigt, dass der Diff kein Verhalten ändert. Ändert er Verhalten, bleibt die Probe Pflicht, und das Label kommt ab. Zusammen sind das rund 20 Zeilen mehr.
- **Pressure-Szenarien** je Rolle kommen in einem eigenen PR direkt danach (Entscheidung des Leads). Jedes Szenario verlangt zwei echte Läufe mit Transkript, zusammen weit über der PR-Grenze.

## Aufruf im Dispatcher

Auftrag (Alltagssprache): Der Reviewer darf das Mess-Skript nicht selbst aufrufen. Der Dispatcher soll deshalb vor dem Start des Reviewers messen und das Ergebnis im Auftrag mitgeben. Scheitert die Messung, startet der Reviewer trotzdem, und der Auftrag sagt, dass das Ergebnis fehlt.

- **Wann:** beim Start und beim Neustart eines Reviewers, wenn das Ticket ein Label `lane:*` trägt. Ohne Label bleibt der Auftrag wie bisher.
- **Gleiche Form wie der Lead:** ` Bahn-Messung: <Zeile des Skripts>` am Ende des Auftrags, für „passt“ und „passt nicht“.
- **Ergebnis fehlt:** ` Das Ergebnis der Bahn-Messung fehlt (<Grund>). Nach dem Review-Schritt ist dann ein Opus-Review nötig.` Der Review-Skill deckt das schon ab („If it is missing or starts with `passt nicht`“) und bleibt unverändert. Der Satz beginnt bewusst nicht mit `Bahn-Messung:`, damit er nicht wie eine Zeile des Skripts gelesen wird.
- **Auch ein gh-Fehler ist „fehlt“:** Das Skript meldet ihn als „passt nicht“ mit Exit 1. Der Dispatcher erkennt die Gründe (`LANE_UNMEASURED_RE`). Ändert sich deren Wortlaut im Skript, werden die Tests in `Failed` rot; die Zeile ginge sonst als „passt nicht“ mit, was ebenfalls ein Opus-Review verlangt.
- **Externer Aufruf:** im Haupt-Checkout des Projekts mit `GH_REPO` aus der Konfiguration, nicht im Review-Worktree. Je `gh`-Aufruf gilt `timeout` der Factory, für das Skript das Doppelte plus 10 s. Jede Messung steht im Log, ein Fehlschlag als `WARNUNG`. Die Zeile nennt Dateinamen aus dem PR: Steuerzeichen fallen weg, Schnitt bei 1000 Zeichen.
- **Wo die Labels herkommen:** `tick` hängt sie vor dem Ausführen an die Aktion (`with_lane`). `decide()` und die `PLAN`-Zeilen bleiben unverändert.
- **Testweg:** `cd tests && python3 -m unittest test_dispatch_lane` (echtes Skript, `gh` als Ersatz im PATH, dazu ein ganzer `tick`). `EveryLaneLabel` hält fest, dass jedes `lane:*` gemessen wird, `TimeLimits` die Zeitgrenzen (auch `timeout` 0.5 und 1.5), `Boundaries` die Zeichenbereiche und die Schnitte bei 1000 und 300 Zeichen. Zeitgrenzen und Ausgabezeilen prüfen sie teils an `call` selbst.
- **Charakterisierung:** Vor der Änderung festgehalten, dass Start und Neustart ohne Bahn-Label unverändert bleiben (`Unchanged`, `Restart.test_restarted_reviewer_without_lane_is_unchanged`), gegen den unveränderten Code grün.

## Wo es lebt

- `runtime/herdr/slickfab-lane`: Messung und Ausgabe.
- `runtime/herdr/slickfab_models.py`: `LANE_MAX_FILES`, `LANE_MAX_LINES`, `LANE_SIZE`.
- `runtime/herdr/slickfab_dispatch.py`: `SENSITIVE_PATHS`, `ONE_WAY` (nur gelesen).
- `runtime/herdr/slickfab-dispatch`: `with_lane`, `lane_note` (Aufruf vor Start und Neustart des Reviewers).
- `skills/tickets/SKILL.md` (Schritt 3), `skills/challenge/SKILL.md` (Schritt 4), `skills/review/SKILL.md` (Schritte 1, 7, 9 und Vorlage „Risiko“).
- Tests: `tests/test_lane_check.py` (jede Grenze von beiden Seiten, jede Meldung im Wortlaut, `gh` als Ersatz im PATH; die Klasse `MechLane` startet das Skript mit eingeschaltetem Schalter `lane_mech`), `tests/golden/rules.md` (Wortlaut der Skill-Zeilen).

## So testet man es

1. `cd tests && python3 -m unittest test_lane_check test_rule_golden`.
2. Ganze Suite: `sh tests/run.sh`.
3. Von Hand in einem Repo mit offenem PR: `runtime/herdr/slickfab-lane <nr> --labels "S,lane:fast"`.

## Charakterisierung

Nicht nötig. `slickfab_models.py` bekommt nur neue Konstanten, und kein bestehendes Verhalten ändert sich. Das Skript ist neu, die Skill-Zeilen sind Text, ihren Wortlaut hält die Golden-Referenz fest.

## Nachtrag: zwei Lücken aus den Pressure-Läufen

Auftrag (Alltagssprache): Aus den Pressure-Läufen zur Bahn blieben zwei Lücken. Erstens kennt ein fremdes Projekt die Liste der sensiblen Pfade nicht, weil `tickets` und `challenge` auf eine Datei des Plugins verwiesen. Zweitens konnte ein Review „Opus-Review verlangt“ schreiben und trotzdem mit `MERGE` und `RISK: LOW` enden.

- **Lücke 2, ein vorhandener Marker statt eines neuen:** Ein Review mit der Zeile `Opus-Review verlangt: <Grund>` hat kein `SLICKFAB-VERDICT` und kein `SLICKFAB-RISK` und endet mit `SLICKFAB-STATUS: BLOCKED` (Reviewer ohne VERDICT ist für BLOCKED schon heute eine gültige Übergabe). Mit Befund `Critical` oder `Required` bleibt es bei `REWORK` oder `REPLAN`. Der Dispatcher startet bei so einem Bericht eines Sonnet-Reviewers (Merker `slickfab.model=sonnet` am Terminal) einen frischen Opus-Review; lief der Reviewer schon auf Opus, geht es an den Menschen. Trägt der Bericht die Zeile und `MERGE`, geht es an den Menschen, nie zum Merge und nie nach „ready“. Eine Zeile in Backticks mitten im Text zählt nicht, nur die Zeile am Zeilenanfang.
- **Lücke 1:** Die Liste steht als Block `sensible-pfade` in `tracker/lanes.md` und ist wörtlich in `tickets` und `challenge` eingebettet. `tests/test_contract_blocks.py` prüft, dass der Block genau die Muster aus `SENSITIVE_PATHS` in derselben Reihenfolge nennt und dass beide Skills ihn tragen.
- **Testweg:** `OpusReviewRequested` in `tests/test_dispatch.py` (Fehlerfall: Review mit Opus-Verlangen und `MERGE`/`LOW` gilt nie als mergebar), `SensitivePathsBlockTest`, Szenario `reviewer/4-bahn-passt-nicht` mit neuem Kriterium (Arm `neu` neu gefahren, die saubere Kontrolle von main bleibt: Vorlage unverändert), dazu die Fehlerzweige des Dispatchers (gemergter PR, fehlende PR-Nummer, `NEEDS_CONTEXT` mit der Zeile, je durch eine Mutation rot belegt) und der Neustart eines Reviewers mit Merker (`test_restart_carries_model_and_head_markers`). Entscheidung: Die Regel gilt auch für einen Reviewer, der schon auf Opus läuft; ein Bahn-Ticket mit „passt nicht“ geht dann an den Menschen statt in einen zweiten Opus-Review (sicher, kostet einen Handgriff).

## Grenzen & offene Punkte

- Läuft der Reviewer einer Bahn schon auf Opus (im Pilot der Fall) und fehlt das Ergebnis oder heißt es „passt nicht“, verlangt er laut Schritt ein Opus-Review; der Dispatcher gibt das an den Menschen (siehe Nachtrag, Lücke 2).
- Im Herdr-Weg gibt weiter der Lead die Zeile im Review-Auftrag mit.
- Nicht messbar und deshalb nur im Planer und in der Zerlegungsprüfung: neue Abhängigkeit, öffentliche Schnittstelle, Prüfbarkeit der Kriterien, Vorbild im Repo.
- `gh pr view` liefert höchstens 100 Dateien. Für die Grenze von 3 Dateien reicht das.

## Historie

- 2026-12-10: angelegt.
- 2026-12-10 (Pre-Push-Review):
  - Eine Umbenennung aus einem sensiblen Pfad (`src/auth/session.ts` → `src/session.ts`) ergab „passt“: `gh pr view` nennt nur den neuen Pfad. Fix: REST-Dateiliste mit `previous_filename`, wie im Dispatcher. Tests `SensitivePaths.test_rename_out_of_a_sensitive_path_counts_the_old_path`, `test_rename_without_old_path_does_not_fit`, `test_unreadable_file_list_does_not_fit`, `GhErrors.test_file_list_error_does_not_fit`, vorher rot.
  - Review-Skill: Die Mutationsprobe entfiel bei `lane:mech` mit „passt“ auch dann, wenn der Diff doch Verhalten änderte, und die Bahn-Zeile durfte aus dem PR-Text kommen, den der Umsetzer schreibt. Fix: Die Probe entfällt nur bei bestätigt fehlendem Verhalten, sonst bleibt sie Pflicht und das Label kommt ab; die Zeile gilt nur aus dem Auftrag des Aufrufers. Den Wortlaut hält `tests/golden/rules.md` fest.
  - Zweite Runde: Die Zerlegungsprüfung verwies nur auf die Bahn-Regeln von `tickets`. Der Challenger läuft aber frisch und liest Dateien des Plugins nicht. Fix: Kriterien direkt im Schritt `challenge`, Wortlaut in `tests/golden/rules.md`.
- 2026-12-10 (Review PR #46, Nachbesserung):
  - Das Mess-Skript selbst war kein sensibler Pfad. Ein Ticket, das nur `runtime/herdr/slickfab-lane` ändert, hätte in die Fast Lane gepasst. Fix: Eintrag in `SENSITIVE_PATHS`. Tests `SensitivePaths.test_lane_script_itself_is_sensitive` und `MergeRule.test_lane_script_is_never_auto_merged`, vorher rot.
  - Die Grenzen von `lane:mech` liefen in keinem Test, weil der Schalter aus ist und jeder mech-Test vor der Messung endete; `LANE_SIZE` mit `"mech": "S"` blieb grün. Fix: Klasse `MechLane` startet das Skript mit eingeschaltetem `lane_mech` (Tabelle laden, Schalter setzen, Skript per `runpy` als `__main__`). Die Mutation macht jetzt 8 Tests rot, Grenzen nur bei fast 2.
  - `GhErrors.test_gh_missing_does_not_fit` war in der CI rot: Der Test ließ `/usr/bin` im PATH, und dort liegt auf den GitHub-Runnern ein echtes `gh` (Exit 4 ohne Login). Fix: Ohne falsches gh steht im PATH nur das leere Fake-Verzeichnis. Lokal nachgestellt mit einem gh-Ersatz vor `/usr/bin`, vorher rot.
  - Die Zerlegungsprüfung nannte die sensiblen Pfade nur verkürzt. Sie nennt jetzt `SENSITIVE_PATHS` als vollständige Liste und mehr Gruppen (`.env`, `agents/`, `.slickfab/`, `tests/run.sh`, die Skripte unter `runtime/herdr/`).
- 2026-12-10 (Nachtrag): Lücke 2 und Lücke 1 geschlossen, siehe Abschnitt „Nachtrag: zwei Lücken aus den Pressure-Läufen“. Symptom: `Opus-Review verlangt` und `MERGE` im selben Bericht; Ursache: Der Schritt regelte das Zusammenspiel nicht, der Dispatcher kannte die Zeile nicht; Fix: Regel im Review-Schritt, Prüfung im Dispatcher. Test vorher rot (`OpusReviewRequested`, 3 von 5 rot).
- 2026-12-10 (Review-Rework): Symptom: drei Mutationen im Fehlerzweig von `Opus-Review verlangt` blieben grün, und ein neu gestarteter Sonnet-Reviewer galt als Opus. Ursache: Tests für gemergten PR, fehlende PR-Nummer und `NEEDS_CONTEXT` fehlten, `do_restart_agent` nahm `slickfab.model` nicht mit. Fix: je ein Test (vorher rot per Mutation, nachher grün) und der Merker im Neustart. Dazu: Kontrolle von R4 wieder die saubere von main, `planner` und `challenger` im Arm `neu` neu gefahren, siehe `pressure-szenarien`.
- 2026-12-26: Aufruf im Dispatcher gebaut, siehe „Aufruf im Dispatcher“.
- 2026-12-26 (Review-Rework): Symptom: Mutationen am neuen Verhalten blieben grün, unter anderem „nur `lane:fast`“, `LANE_GRACE` 0 oder 600, `int(timeout)` und das Streichen von `number and`. Ursache: Die Tests liefen nur mit `lane:fast` und mit Werten weit weg von den Grenzen. Fix: Tests je Label, Grenze und Zweig, jeder gegen seine Mutation rot belegt; der Produktivcode blieb unverändert.
