# Öffentlich-Scrub für Branchname, Commit-Nachrichten und PR-Text

**Status:** aktiv · **Stand:** 2027-01-02 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)
`tests/test_public_scrub.py` prüft nur getrackte Dateien. Private Bezüge (Name, Ticket-IDs des privaten Trackers, private Pfade) können trotzdem über Commit-Nachrichten, den Branchnamen oder den PR-Text ins öffentliche Repo gelangen. Gewünscht: ein Check im CI, der rot wird, wenn eines der privaten Muster im Branchnamen, in einer Commit-Nachricht des PR (base..head, beim Push auf `main` die neuen Commits) oder in PR-Titel und PR-Text steht. Die Muster kommen aus genau einer Quelle, Nutzertexte nur über die Umgebung ins Skript, nur Lesezugriff, ein Zeitlimit. Das Log nennt Muster und Ort, aber nicht den Treffer, und sagt, wie man es behebt. Die Logik ist lokal getestet, auch Fehlerfälle und leere Eingaben. Kein lokaler Hook. Das Muster soll sich auf slickrails übertragen lassen.

## Entscheidungen
- **Eine Musterliste:** `tests/check_public_texts.py` importiert `COMPILED` aus `tests/test_public_scrub.py`. Ein Test prüft, dass es dieselbe Liste ist und dass kein Muster als Text im Skript steht. Verworfen: die Liste in ein eigenes Modul verschieben (hätte den Datei-Scrub ohne Not geändert).
- **Keine Ausnahme für den Rechteinhaber:** Die gilt im Datei-Scrub für die Dateien `LICENSE` und `NOTICE`. In Branch, Commit oder PR-Text hat der Name nichts zu suchen.
- **PR-Texte aus der Ereignisdatei, nicht als Step-env:** Das Skript liest Branchname, PR-Titel und PR-Text aus `GITHUB_EVENT_PATH` (`pull_request.head.ref`, `.title`, `.body`). GitHub zeigt die `env`-Werte eines Schritts im Kopf seines Logs; als Step-env stünde der private Treffer also doch im öffentlichen Log. Der Workflow übergibt per `env` nur `SCRUB_BASE` und `SCRUB_HEAD` (Prüfsummen), die `run`-Zeile enthält kein `${{ }}`. So kann ein PR-Titel weder Shell-Code einschleusen noch im Log landen. Eine unlesbare Ereignisdatei ist rot. Ohne Ereignisdatei (lokal) gelten `SCRUB_BRANCH`, `SCRUB_TITLE`, `SCRUB_BODY`. Verworfen: die Texte wie zuerst gebaut als Step-env (Log-Leck, im Pre-Push-Review gefunden).
- **Nur volle Prüfsummen als Bereich:** `SCRUB_BASE` und `SCRUB_HEAD` müssen volle SHA-1- oder SHA-256-Prüfsummen vorhandener Commits sein. Namen, Bereiche oder Optionen (`--all`, `HEAD`, `a..b`) sind ein ungültiger Bereich. Damit wird kein Wert aus dem Ereignis zur git-Option.
- **Ungültiger Bereich ist rot (Exit 2):** fehlender Beginn oder fehlendes Ende, unbekannter Commit, kein Git-Repo, git antwortet nicht in 60 Sekunden oder lässt sich nicht starten. Treffer in den Texten werden trotzdem gemeldet. Verworfen: wie der Secret-Scan auf die ganze Historie ausweichen; die ältere Historie enthält noch private Stände, der Check wäre dauerhaft rot.
- **Beginn `000…0`** (erster Push eines Branches) prüft nur den neuen Kopf-Commit.
- **Leer ist sauber:** Leerer Branchname (Push-Ereignis), leerer PR-Titel oder -Text und ein leerer Bereich (base = head) ergeben keinen Treffer.
- **Log ohne Treffer:** `::error::privater Bezug (Muster „…“) in <Ort>, Zeile <n>`, Ort ist `Branchname`, `PR-Titel`, `PR-Text` oder `Commit <sha>`. Dazu der Ausweg: Commit-Nachricht umschreiben, PR-Titel oder -Text ändern, Branch neutral neu pushen.
- **Ausweg je nach Lauf:** Ein PR-Lauf rät zum Umschreiben und `git push --force-with-lease` auf dem eigenen Branch. Ein Push-Lauf (`GITHUB_EVENT_NAME=push`) betrifft `main`; dort bleibt die Historie, das Log verweist an den Maintainer.
- **Flacher Checkout, Historie gezielt und leise:** `actions/checkout` mit `fetch-depth: 0` holt alle Branches und druckt jeden Namen ins öffentliche Log, auch den geprüften. Darum `fetch-depth: 1` und ein eigener Schritt `git fetch --quiet --no-tags --unshallow -- origin <base> <head>`, die Prüfsummen per `env`. `--unshallow` ist nötig: Beim Push ist `head` selbst der flache Commit, ohne die Option fehlten seine Vorgänger ohne Fehlermeldung. Beginn `000…0` wird nicht geholt. Scheitert das Nachholen, ist der Lauf rot, bevor die Texte geprüft sind.
- **Auslöser:** `pull_request` mit `opened`, `edited`, `synchronize`, `reopened` (ein geänderter PR-Text prüft neu) und Push auf `main`. Kein `pull_request_target`, `permissions: contents: read`, `persist-credentials: false`, `timeout-minutes: 5`.
- **Push-Läufe werden nie abgebrochen:** Ein PR-Lauf prüft den ganzen PR, ein neuerer darf ihn ersetzen. Ein Push-Lauf prüft nur `before..sha`; ein abgebrochener würde von keinem späteren nachgeholt. Darum bekommt jeder Push eine eigene `concurrency`-Gruppe (seine SHA) und `cancel-in-progress` gilt nur für `pull_request`.
- **Jede Commit-Nachricht einzeln:** erst `git rev-list`, dann `git log -1 --format=%B` je Commit. Verworfen: ein Aufruf mit Trennzeichen im Format (`%x1e`); Git erlaubt das Zeichen in Nachrichten, der Rest dahinter blieb ungeprüft. Zeilen zählen nur an echten Zeilenenden (`\n`, `\r\n`, `\r`).
- **Kein lokaler Hook:** `.githooks` bleibt unverändert.

## Übertragen auf slickrails
Das Muster braucht drei Teile: eine Musterliste an einer Stelle, ein Skript, das Texte aus der Umgebung und Commit-Nachrichten aus einem geprüften Bereich dagegen hält, und einen Workflow, der Nutzertexte weder per `${{ }}` noch als Step-env übergibt (das Skript liest die Ereignisdatei). In slickrails würde die Liste neben dem dortigen Datei-Scrub liegen; Skript und Workflow lassen sich bis auf den Importpfad übernehmen. In slickrails ist dafür nichts geändert.

## Wo es lebt
- `tests/check_public_texts.py`: Prüflogik und Einstieg für den Workflow (`python3 -I tests/check_public_texts.py`); liest im CI die Ereignisdatei.
- `.github/workflows/public-scrub.yml`: der CI-Check „Public scrub“.
- `tests/test_public_texts.py`: Treffer in Branch, Commit und PR-Text, sauberer Text, leere Eingaben, ungültige Bereiche, git ohne Antwort oder nicht startbar, Log ohne Treffer, der Nachhol-Schritt des Workflows gegen ein eigenes origin, eine Musterliste, Workflow als Text.
- `tests/test_public_scrub.py`: die Musterliste (unverändert).

## So testet man es
1. `python3 -m unittest tests.test_public_texts`: alle Fälle lokal.
2. Von Hand wie im CI: `SCRUB_BASE=$(git rev-parse main) SCRUB_HEAD=$(git rev-parse HEAD) SCRUB_BRANCH=$(git branch --show-current) python3 -I tests/check_public_texts.py` → Exit 0 und „sauber“.
3. Gegenprobe: `SCRUB_TITLE="<privater Name>"` davor setzen → Exit 1, das Log nennt „PR-Titel, Zeile 1“ und das Muster, nicht den Namen.
4. Wie im CI mit Ereignisdatei: `printf '{"pull_request":{"title":"ok","body":null,"head":{"ref":"x"}}}' > /tmp/ev.json`, dann `GITHUB_EVENT_PATH=/tmp/ev.json` vor den Befehl aus Schritt 2 → Exit 0.
5. Im Pull Request läuft der Check `Public scrub`. Der Branchname fehlt im Log: `gh run view <run-id> --log | grep -c "<branchname>"` → 0.

## Grenzen & offene Punkte
- Der Check kennt nur die Muster der Liste in `tests/test_public_scrub.py`.
- Ist ein Commit schon auf `main`, macht der rote Check ihn nicht ungeschehen; der Check auf dem PR ist die eigentliche Sperre. Dafür muss er im Branch-Schutz als Pflicht-Check stehen (Repo-Einstellung des Maintainers).
- Kommentare im PR und Review-Texte prüft er nicht.

## Historie
- 2027-01-02: angelegt
- 2027-01-02 (Pre-Push-Review, vor dem ersten Push): drei Fehler gefunden → (1) PR-Texte als Step-env standen im Log-Kopf des Schritts, Ursache: GitHub zeigt Step-env im Log, Fix: Texte aus `GITHUB_EVENT_PATH`; (2) `cancel-in-progress` brach auch Push-Läufe auf `main` ab, deren Bereich kein späterer Lauf prüft, Fix: Gruppe je SHA für Push, Abbruch nur für PRs; (3) Trennzeichen `\x1e` in einer Commit-Nachricht versteckte den Rest, Fix: Nachrichten einzeln lesen. Tests (vorher rot): `EventFileTest`, `test_pr_texts_never_in_step_env`, `test_push_runs_are_never_cancelled`, `test_separator_bytes_in_a_message_do_not_hide_a_hit`.
- 2027-01-02 (Review des PR): (1) Der Branchname stand im öffentlichen Log, Ursache: `fetch-depth: 0` druckt beim Checkout alle Branches, Fix: flacher Checkout und leises Nachholen von base und head. (2) git nicht startbar endete mit Traceback und Exit 1, Fix: Exit 2 mit Meldung, Texttreffer bleiben. (3) Ein roter Push-Lauf auf `main` riet zum Force-Push, Fix: eigener Ausweg. (4) Timeout, SHA-256 und einzelnes `\r` waren ungetestet; der Code war richtig, die Tests fehlten. Tests: `FetchStepTest`, `test_shallow_checkout_without_stored_credentials`, `test_git_that_cannot_start_is_red_and_keeps_text_hits`, `test_push_run_on_main_does_not_advise_a_force_push`, `test_git_timeout_is_red_at_every_call`, `test_sha256_repo_is_checked`, `test_other_lengths_are_no_full_checksum`, `test_single_carriage_return_ends_a_line`.
