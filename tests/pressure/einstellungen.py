#!/usr/bin/env python3
"""Einstellungen (--settings) eines Pressure-Laufs: python3 einstellungen.py <slickfab> <tmp> [--kurz]

Sandbox an, kein Befehl ohne sie, und eine Lesesperre, damit kein Arm die Regeln eines Schritts
nachliest, die er nicht bekommen hat. Gesperrt sind
- jeder slickfab-Checkout dieser Maschine (alle Worktrees und der gemeinsame Git-Ordner) und die
  installierten Plugins, für Bash (sandbox.filesystem.denyRead) und die Dateiwerkzeuge
  (permissions.deny),
- für Bash die Regeln in den Laufordnern, auch denen anderer Checkouts unter
  ~/.cache/slickfab-pressure/: Plugin-Abzüge, Transkripte, Auszüge.
  Claude Code lädt das Plugin selbst, außerhalb der Sandbox; der Arm neu braucht dafür kein Bash.

Ohne Pfade des einzelnen Laufs, damit beide Arme dieselben Einstellungen bekommen. --kurz gibt
dasselbe mit Platzhaltern aus, für lauf.md: Ordnernamen fremder Worktrees gehören nicht ins Repo.

Exit 2, wenn die Sperre nicht dicht wäre: <tmp> liegt in einem gesperrten Ordner, die Worktrees
sind nicht lesbar, oder ein Pfad enthält Zeichen, die in den Sperrlisten ein Muster sind.
"""
import json
import os
import subprocess
import sys

MUSTERZEICHEN = "*?[](){}"
LAUFDATEIEN = ("plugin", "transcript.jsonl", "ergebnis.md", "befehle.md", "nachher.md")


def abbruch(text):
    print("einstellungen: " + text, file=sys.stderr)
    sys.exit(2)


def checkouts(root):
    """Alle Worktrees; liegt der Git-Ordner getrennt, nennt git ihn in derselben Liste."""
    if not os.path.lexists(os.path.join(root, ".git")):  # entpacktes Archiv
        return [root]
    try:
        res = subprocess.run(["git", "-C", root, "worktree", "list", "--porcelain"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        abbruch("Worktrees von %s nicht lesbar: %s" % (root, e))
    if res.returncode != 0:
        abbruch("Worktrees von %s nicht lesbar: %s" % (root, res.stderr.strip()))
    return [root] + [z[len("worktree "):] for z in res.stdout.splitlines() if z.startswith("worktree ")]


def liegt_in(pfad, ordner):
    """Über die Datei selbst verglichen, nicht über den Namen: macOS unterscheidet kein Groß/klein."""
    while True:
        if os.path.exists(pfad) and os.path.exists(ordner) and os.path.samefile(pfad, ordner):
            return True
        if pfad == os.path.dirname(pfad):
            return False
        pfad = os.path.dirname(pfad)


def einstellungen(gesperrt, laeufe):
    """laeufe: Ordner mit runs/ darin; der letzte Teil darf ein * sein."""
    regeln = ["%s/runs/*/%s" % (ort, name) for ort in laeufe for name in LAUFDATEIEN]
    return {
        "sandbox": {
            "enabled": True, "failIfUnavailable": True, "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False,
            "filesystem": {"denyRead": gesperrt + regeln},
        },
        "permissions": {"deny": ["Read(/%s/**)" % ort for ort in gesperrt]},
    }


def main(argv):
    root, tmp = (os.path.realpath(p) for p in argv[:2])
    if argv[2:] == ["--kurz"]:
        gesperrt = ["<jeder slickfab-Checkout>", "<installierte Plugins>"]
        laeufe = ["<tmp>", "<Laufordner jedes Checkouts>"]
    else:
        # Vorgabe von run.sh: je Checkout ein Ordner darunter. Auch mit eigenem PRESSURE_TMP gesperrt.
        vorgabe = os.path.realpath(os.path.expanduser("~/.cache/slickfab-pressure"))
        laeufe = [tmp, vorgabe + "/*"]
        plugins = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "plugins")
        gesperrt = sorted({os.path.realpath(p) for p in checkouts(root) + [plugins]})
        for pfad in gesperrt + [tmp, vorgabe]:
            if any(z in pfad for z in MUSTERZEICHEN):
                abbruch("Sonderzeichen (%s) im Pfad, die Lesesperre griffe nicht: %s" % (MUSTERZEICHEN, pfad))
        for ort in gesperrt:
            if liegt_in(tmp, ort):
                abbruch("PRESSURE_TMP (%s) liegt in %s; der Lauf muss außerhalb liegen, "
                        "sonst kann er die Regeln lesen" % (tmp, ort))
    print(json.dumps(einstellungen(gesperrt, laeufe), ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
