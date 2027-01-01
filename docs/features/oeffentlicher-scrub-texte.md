# Öffentlich-Scrub für Branchname, Commit-Nachrichten und PR-Text

**Status:** aktiv · **Stand:** 2027-01-02 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)
`tests/test_public_scrub.py` prüft nur getrackte Dateien. Private Bezüge (Name, Ticket-IDs des privaten Trackers, private Pfade) können trotzdem über Commit-Nachrichten, den Branchnamen oder den PR-Text ins öffentliche Repo gelangen. Gewünscht: ein Check im CI, der rot wird, wenn eines der privaten Muster im Branchnamen, in einer Commit-Nachricht des PR (base..head, beim Push auf `main` die neuen Commits) oder in PR-Titel und PR-Text steht. Die Muster kommen aus genau einer Quelle, Nutzertexte nur über die Umgebung ins Skript, nur Lesezugriff, ein Zeitlimit. Das Log nennt Muster und Ort, aber nicht den Treffer, und sagt, wie man es behebt. Die Logik ist lokal getestet, auch Fehlerfälle und leere Eingaben. Kein lokaler Hook. Das Muster soll sich auf slickrails übertragen lassen.

## Entscheidungen
- **Eine Musterliste:** `tests/check_public_texts.py` importiert `COMPILED` aus `tests/test_public_scrub.py`. Ein Test prüft, dass es dieselbe Liste ist und dass kein Muster als Text im Skript steht. Verworfen: die Liste in ein eigenes Modul verschieben (hätte den Datei-Scrub ohne Not geändert).
- **Keine Ausnahme für den Rechteinhaber:** Die gilt im Datei-Scrub für die Dateien `LICENSE` und `NOTICE`. In Branch, Commit oder PR-Text hat der Name nichts zu suchen.
- **Eingaben nur über env:** Der Workflow setzt `SCRUB_BRANCH`, `SCRUB_TITLE`, `SCRUB_BODY`, `SCRUB_BASE` und `SCRUB_HEAD` als Umgebung; die `run`-Zeile enthält kein `${{ }}`. So kann ein PR-Titel keinen Shell-Code einschleusen.
- **Nur volle Prüfsummen als Bereich:** `SCRUB_BASE` und `SCRUB_HEAD` müssen volle SHA-1- oder SHA-256-Prüfsummen vorhandener Commits sein. Namen, Bereiche oder Optionen (`--all`, `HEAD`, `a..b`) sind ein ungültiger Bereich. Damit wird kein Wert aus dem Ereignis zur git-Option.
- **Ungültiger Bereich ist rot (Exit 2):** fehlender Beginn oder fehlendes Ende, unbekannter Commit, kein Git-Repo, git antwortet nicht in 60 Sekunden. Treffer in den Texten werden trotzdem gemeldet. Verworfen: wie der Secret-Scan auf die ganze Historie ausweichen; die ältere Historie enthält noch private Stände, der Check wäre dauerhaft rot.
- **Beginn `000…0`** (erster Push eines Branches) prüft nur den neuen Kopf-Commit.
- **Leer ist sauber:** Leerer Branchname (Push-Ereignis), leerer PR-Titel oder -Text und ein leerer Bereich (base = head) ergeben keinen Treffer.
- **Log ohne Treffer:** `::error::privater Bezug (Muster „…“) in <Ort>, Zeile <n>`, Ort ist `Branchname`, `PR-Titel`, `PR-Text` oder `Commit <sha>`. Dazu der Ausweg: Commit-Nachricht umschreiben, PR-Titel oder -Text ändern, Branch neutral neu pushen.
- **Auslöser:** `pull_request` mit `opened`, `edited`, `synchronize`, `reopened` (ein geänderter PR-Text prüft neu) und Push auf `main`. Kein `pull_request_target`, `permissions: contents: read`, `persist-credentials: false`, `timeout-minutes: 5`.
- **Kein lokaler Hook:** `.githooks` bleibt unverändert.

## Übertragen auf slickrails
Das Muster braucht drei Teile: eine Musterliste an einer Stelle, ein Skript, das Texte aus der Umgebung und Commit-Nachrichten aus einem geprüften Bereich dagegen hält, und einen Workflow, der Nutzertexte nur über `env` übergibt. In slickrails würde die Liste neben dem dortigen Datei-Scrub liegen; Skript und Workflow lassen sich bis auf den Importpfad übernehmen. In slickrails ist dafür nichts geändert.

## Wo es lebt
- `tests/check_public_texts.py`: Prüflogik und Einstieg für den Workflow (`python3 -I tests/check_public_texts.py`).
- `.github/workflows/public-scrub.yml`: der CI-Check „Public scrub“.
- `tests/test_public_texts.py`: Treffer in Branch, Commit und PR-Text, sauberer Text, leere Eingaben, ungültige Bereiche, Log ohne Treffer, eine Musterliste, Workflow als Text.
- `tests/test_public_scrub.py`: die Musterliste (unverändert).

## So testet man es
1. `python3 -m unittest tests.test_public_texts`: alle Fälle lokal.
2. Von Hand wie im CI: `SCRUB_BASE=$(git rev-parse main) SCRUB_HEAD=$(git rev-parse HEAD) SCRUB_BRANCH=$(git branch --show-current) python3 -I tests/check_public_texts.py` → Exit 0 und „sauber“.
3. Gegenprobe: `SCRUB_TITLE="<privater Name>"` davor setzen → Exit 1, das Log nennt „PR-Titel, Zeile 1“ und das Muster, nicht den Namen.
4. Im Pull Request läuft der Check `Public scrub`.

## Grenzen & offene Punkte
- Der Check kennt nur die Muster der Liste in `tests/test_public_scrub.py`.
- Ist ein Commit schon auf `main`, macht der rote Check ihn nicht ungeschehen; der Check auf dem PR ist die eigentliche Sperre. Dafür muss er im Branch-Schutz als Pflicht-Check stehen (Repo-Einstellung des Maintainers).
- Kommentare im PR und Review-Texte prüft er nicht.

## Historie
- 2027-01-02: angelegt
