"""Öffentlich-Scrub für die Texte rund um eine Änderung (CI: .github/workflows/public-scrub.yml).

`tests/test_public_scrub.py` prüft getrackte Dateien. Private Bezüge können aber auch
über den Branchnamen, Commit-Nachrichten oder Titel und Text eines Pull Requests ins
öffentliche Repo gelangen. Dieses Skript prüft genau diese Texte, mit derselben
Musterliste (importiert, nicht kopiert).

Eingaben nur über die Umgebung, damit der Workflow keinen Nutzertext in ein Skript
setzt:

  SCRUB_BRANCH  Branchname (head ref), leer = nicht geprüft
  SCRUB_TITLE   PR-Titel, leer = nicht geprüft
  SCRUB_BODY    PR-Text, leer = nicht geprüft
  SCRUB_BASE    Beginn des Commit-Bereichs (PR: base, Push: before)
  SCRUB_HEAD    Ende des Commit-Bereichs (PR: head, Push: sha)

Exit 0: sauber. Exit 1: Treffer. Exit 2: ungültiger oder unvollständiger Bereich.
Die Ausgabe nennt Muster und Ort, nie den Treffer selbst.
"""


import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_public_scrub import COMPILED  # eine Musterliste für Dateien und Texte

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT_TIMEOUT = 60

WAY_OUT = (
    "Ausweg: Commit-Nachricht umschreiben (git rebase -i, reword; dann git push --force-with-lease), "
    "PR-Titel oder PR-Text ändern, einen Branch mit privatem Namen unter neutralem Namen neu pushen. "
    "Die Muster stehen in tests/test_public_scrub.py."
)


class RangeError(Exception):
    """Der Commit-Bereich ist ungültig oder unvollständig."""


def scan_texts(texts):
    """Treffer in benannten Texten: [(ort, zeile, mustername)].

    Anders als der Datei-Scrub gibt es keine Ausnahme für den Rechteinhaber: die hängt an
    den Dateien LICENSE und NOTICE, nicht an einem Text.
    """
    hits = []
    for place, text in texts:
        for no, line in enumerate((text or "").splitlines(), 1):
            for name, rx in COMPILED:
                if rx.search(line):
                    hits.append((place, no, name))
    return hits


SHA = re.compile(r"^[0-9a-f]{40}([0-9a-f]{24})?$")  # SHA-1 oder SHA-256, nur als volle Prüfsumme


def _git(root, *args):
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RangeError("git %s: keine Antwort nach %d Sekunden" % (args[0], GIT_TIMEOUT))
    if r.returncode != 0:
        raise RangeError("git %s: %s" % (args[0], r.stderr.decode(errors="replace").strip()[:200]))
    return r.stdout.decode("utf-8", errors="replace")


def _commit(root, label, sha):
    """Prüft, dass sha eine volle Prüfsumme eines vorhandenen Commits ist."""
    if not sha:
        raise RangeError("%s fehlt" % label)
    if not SHA.match(sha):
        raise RangeError("%s ist keine volle Commit-Prüfsumme" % label)
    _git(root, "cat-file", "-e", sha + "^{commit}")


def commit_messages(root, base, head):
    """Commit-Nachrichten im Bereich base..head als [(sha, nachricht)].

    Nur volle Prüfsummen, keine Namen oder Optionen: so kann kein Wert aus dem Ereignis
    zu einer git-Option werden. Beginn 000…0 (erster Push eines Branches) prüft nur head.
    """
    _commit(root, "Ende (SCRUB_HEAD)", head)
    if base and set(base) == {"0"} and SHA.match(base):
        spec = [head, "-1"]
    else:
        _commit(root, "Beginn (SCRUB_BASE)", base)
        spec = ["%s..%s" % (base, head)]
    raw = _git(root, "log", "--format=%H%x00%B%x1e", *spec, "--")
    out = []
    for entry in raw.split("\x1e"):
        entry = entry.lstrip("\n")
        if entry:
            sha, _, message = entry.partition("\x00")
            out.append((sha, message))
    return out


def scan_commits(root, base, head):
    """Treffer in den Commit-Nachrichten: [(ort, zeile, mustername)]."""
    hits = []
    for sha, message in commit_messages(root, base, head):
        hits += scan_texts([("Commit %s" % sha[:12], message)])
    return hits


def report(hits):
    """Zeilen für das Log: Muster und Ort, nie der Treffer."""
    if not hits:
        return []
    lines = ["::error::privater Bezug (Muster „%s“) in %s, Zeile %d" % (name, place, no)
             for place, no, name in hits]
    lines.append("::error::%d Treffer. %s" % (len(hits), WAY_OUT))
    return lines


def main(env=None, root=None, out=None):
    env = os.environ if env is None else env
    root = root or ROOT
    out = out or sys.stdout
    hits = scan_texts([("Branchname", env.get("SCRUB_BRANCH", "")),
                       ("PR-Titel", env.get("SCRUB_TITLE", "")),
                       ("PR-Text", env.get("SCRUB_BODY", ""))])
    try:
        hits += scan_commits(root, env.get("SCRUB_BASE", ""), env.get("SCRUB_HEAD", ""))
    except RangeError as e:
        print("::error::Commit-Bereich ungültig: %s" % e, file=out)
        for line in report(hits):
            print(line, file=out)
        return 2
    for line in report(hits):
        print(line, file=out)
    if hits:
        return 1
    print("Öffentlich-Scrub: Branchname, Commit-Nachrichten und PR-Text sauber.", file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
