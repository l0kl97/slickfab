"""Vergleicht das installierte slickfab-Plugin mit dem Repo, aus dem slickfab-run stammt.

Rollen starten mit `claude --agent slickfab:<rolle>` und laden das Plugin aus dem Cache von
Claude Code, nicht aus dem Repo. Claude Code erneuert den Cache nur bei einer neuen Version;
ein alter Cache fällt sonst niemandem auf. Darum zwei Vergleiche:

- Version aus `installed_plugins.json` gegen `version` in `.claude-plugin/plugin.json`.
- Bei gleicher Version ein Inhalts-Hash über `agents/`, `skills/` und `hooks/` von Cache und Repo.

`check()` wirft nie: Jeder Lesefehler wird zu einem Hinweis (`stale` bleibt False), nur ein
echter Altstand setzt `stale`. Nur Python-Standardbibliothek (läuft mit 3.9).
"""
import hashlib
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
CONTENT_DIRS = ("agents", "skills", "hooks")
SKIP_DIRS = ("__pycache__",)
SKIP_FILES = (".DS_Store",)
NAME = "slickfab"


class Result:
    def __init__(self, stale=False, messages=()):
        self.stale = stale
        self.messages = list(messages)


class Unreadable(Exception):
    """Etwas fehlt oder ist kaputt: nur ein Hinweis, nie ein Abbruch."""


def index_path(env=None):
    env = os.environ if env is None else env
    base = env.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(base, "plugins", "installed_plugins.json")


def parse_version(text):
    """'1.2.3' -> (1, 2, 3); alles andere -> None. Ein Suffix wie '-rc1' gilt als unlesbar."""
    if not isinstance(text, str):
        return None
    parts = text.strip().split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return None
    return tuple(int(p) for p in parts)


def content_hash(root):
    """sha256 über Pfad und Inhalt aller Dateien in agents/, skills/, hooks/; None, wenn nicht lesbar."""
    h = hashlib.sha256()
    try:
        for d in CONTENT_DIRS:
            top = os.path.join(root, d)
            if not os.path.isdir(top):
                h.update(("missing:%s\0" % d).encode())
                continue
            for cur, dirs, files in os.walk(top, onerror=_raise):
                dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
                for name in sorted(files):
                    if name in SKIP_FILES:
                        continue
                    path = os.path.join(cur, name)
                    rel = os.path.relpath(path, root).replace(os.sep, "/")
                    with open(path, "rb") as f:
                        data = f.read()
                    h.update(rel.encode("utf-8", "surrogateescape") + b"\0")
                    h.update(str(len(data)).encode() + b"\0" + data)
    except OSError:
        return None
    return h.hexdigest()


def _raise(err):
    raise err


def repo_version(repo):
    path = os.path.join(repo, ".claude-plugin", "plugin.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise Unreadable("%s nicht lesbar (%s)" % (path, e))
    version = data.get("version") if isinstance(data, dict) else None
    if parse_version(version) is None:
        raise Unreadable("Version in %s nicht lesbar: %r" % (path, version))
    return version


def _inside(folder, project):
    folder, project = os.path.realpath(folder), os.path.realpath(project)
    return folder == project or folder.startswith(project.rstrip(os.sep) + os.sep)


def find_entries(index, folder):
    """Liefert [(key, entry)] der slickfab-Einträge, die für `folder` gelten.

    Ein Eintrag mit scope project oder local gilt nur in seinem projectPath (und darunter);
    alle anderen (user, managed) gelten überall."""
    try:
        with open(index, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise Unreadable("%s fehlt" % index)
    except (OSError, ValueError) as e:
        raise Unreadable("%s nicht lesbar (%s)" % (index, e))
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(plugins, dict):
        raise Unreadable("%s hat kein Feld plugins" % index)
    found = []
    for key, entries in plugins.items():
        if not isinstance(key, str) or key.split("@", 1)[0] != NAME:
            continue
        if not isinstance(entries, list):
            raise Unreadable("%s: Eintrag %s ist keine Liste" % (index, key))
        for entry in entries:
            if not isinstance(entry, dict):
                raise Unreadable("%s: Eintrag %s ist kein Objekt" % (index, key))
            if entry.get("scope") in ("project", "local"):
                project = entry.get("projectPath")
                if not isinstance(project, str) or not _inside(folder, project):
                    continue
            found.append((key, entry))
    return found


def update_hint(key):
    market = key.split("@", 1)[1] if "@" in key else NAME
    return "claude plugin marketplace update %s && claude plugin update %s" % (market, key)


def judge(key, entry, repo_hash, want):
    """Ein Eintrag gegen das Repo: (stale, Meldung oder None)."""
    have = entry.get("version")
    commit = entry.get("gitCommitSha")
    commit = commit[:7] if isinstance(commit, str) and commit else "?"
    have_v, want_v = parse_version(have), parse_version(want)
    if have_v is None:
        return False, "Plugin-Stand nicht prüfbar: Version %r von %s nicht lesbar" % (have, key)
    if have_v > want_v:
        return False, ("Hinweis: installiertes Plugin %s %s ist neuer als dieses Repo (%s)"
                       % (key, have, want))
    if have_v < want_v:
        return True, ("WARNUNG: installiertes Plugin %s ist veraltet: Version %s (Commit %s), "
                      "Repo %s. Rollen laufen mit dem alten Stand. Aktualisieren: %s"
                      % (key, have, commit, want, update_hint(key)))
    path = entry.get("installPath")
    cached = content_hash(path) if isinstance(path, str) and os.path.isdir(path) else None
    if cached is None:
        return False, ("Plugin-Stand nicht prüfbar: Cache-Ordner %r von %s nicht lesbar"
                       % (path, key))
    if cached != repo_hash:
        return True, ("WARNUNG: installiertes Plugin %s ist veraltet: gleiche Version %s "
                      "(Commit %s), aber der Inhalt von agents/, skills/ oder hooks/ weicht vom "
                      "Repo ab. Claude Code erneuert den Cache nur bei neuer Version. "
                      "Aktualisieren: %s; hilft das nicht, die Version anheben "
                      "(docs/releasing.md) oder das Plugin neu installieren"
                      % (key, have, commit, update_hint(key)))
    return False, None


def check(folder, env=None):
    """Prüft das installierte Plugin für einen Start in `folder`. Wirft nie."""
    env = os.environ if env is None else env
    repo = env.get("SLICKFAB_PLUGIN_REPO") or REPO
    try:
        want = repo_version(repo)
        index = index_path(env)
        entries = find_entries(index, folder)
        if not entries:
            return Result(False, ["Plugin-Stand nicht prüfbar: %s ist laut %s nicht installiert"
                                  % (NAME, index)])
        repo_hash = content_hash(repo)
        if repo_hash is None:
            raise Unreadable("agents/, skills/ oder hooks/ in %s nicht lesbar" % repo)
        res = Result()
        for key, entry in entries:
            stale, msg = judge(key, entry, repo_hash, want)
            res.stale = res.stale or stale
            if msg:
                res.messages.append(msg)
        return res
    except Unreadable as e:
        return Result(False, ["Plugin-Stand nicht prüfbar: %s" % e])
    except Exception as e:
        # Die Prüfung darf den Start nie wegen eines Lesefehlers stoppen, auch nicht bei einem
        # unerwarteten Fehler; der Text nennt ihn, damit er auffällt.
        return Result(False, ["Plugin-Stand nicht prüfbar: %s: %s" % (type(e).__name__, e)])
