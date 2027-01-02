"""Entscheidungslogik des Autopiloten: decide(state) -> actions.

Reine Funktion: liest nur das übergebene `state`, schreibt nichts, ruft nichts
Externes auf und verändert die Eingabe nicht. Gleicher Zustand ergibt dieselben
Aktionen in derselben Reihenfolge. Form von `state` und `actions`:
docs/features/slickfab-dispatch.md. Nur Python-Standardbibliothek (3.9).
"""
import hashlib
import re

import slickfab_models as models

SIZES = models.SIZES
# Modelle stehen nur in slickfab_models (Rolle × Größe × Bahn). Runde 3 der Nachbesserung: frischer
# Umsetzer auf Opus mit höherer Reasoning-Effort.
FRESH_EFFORT = "high"  # None = Standard der Rolle
# Rückfall einer Bahn (lane:fast, lane:mech) auf einen frischen Opus-Umsetzer; das Bahn-Label kommt ab.
CRITICAL_RE = re.compile(r"^\s*- \[Critical\]", re.M)   # Befundzeile im Review-Bericht
CI_VALUES = ("green", "red", "pending", None)  # None = noch kein Stand
# Projekt-Schalter: use = GitHub-Checks zählen (Standard); ignore = gelten als nicht vorhanden,
# für main zählt nur die lokale Prüfung (liefert die Ausführung), für PRs nur das Review.
GITHUB_CI_VALUES = ("use", "ignore")
# GitHub `mergeable` des PRs; UNKNOWN und None (fehlt) heißen: noch nicht berechnet, kein Merge
MERGEABLE_VALUES = ("MERGEABLE", "CONFLICTING", "UNKNOWN", None)
SAME_IMPLEMENTER_ROUNDS = 2
MAX_REWORK_ROUNDS = 3
DEFAULT_MAX_PARALLEL = 3
CLOSED_STATE_TYPES = ("completed", "canceled", "duplicate")
# Specs in diesen Linear-Statustypen bekommen keinen Verifier mehr (duplicate bewusst nicht)
CLOSED_SPEC_STATE_TYPES = ("completed", "canceled")
ACTIVE_STATUSES = ("In Progress", "In Review")
DISPATCH_LABEL = ("slickfab.dispatch", "1")
STATUSES = ("DONE", "DONE_WITH_CONCERNS", "BLOCKED", "NEEDS_CONTEXT")
VERDICTS = ("MERGE", "REWORK", "REPLAN")
FINISHED = ("done", "idle")
WAITING = ("working", "blocked")
DEAD = "dead"
MAX_RESTARTS = 1
RETRO_EVERY = 10
PROJECT_ROLES = ("debug", "retro", "verify")
CLOSED_STATUSES = ("Done", "Canceled", "Duplicate")
GROUP_LABELS = ("slickfab:rework", "slickfab:ready", "slickfab:needs-human", "slickfab:replan")
HALT_LABELS = ("slickfab:ready", "slickfab:needs-human", "slickfab:replan")
ONE_WAY = "door:one-way"
MERGED_OPEN = "PR gemergt, Ticket noch offen: Linear-GitHub-Automatik prüfen (docs/autopilot.md)"
# Pfade, die nie automatisch gemergt werden (Auth, Migration, .env, RLS, CI-Workflows,
# dazu die Bremsen selbst: Git-Hooks, slickrails-, Claude- und Codex-Konfiguration, das ganze
# Plugin-Verzeichnis hooks/ mit seinen Wächtern und der Autopilot selbst: diese Regeln, sein
# ausführender Teil slickfab-dispatch mit slickfab-run, slickfab-worktree mit Baseline und Vergleich
# und die Werkzeuggrenzen: Rollen in agents/ mit disallowedTools, deren Übersetzung in
# slickfab_templates.py/gen-templates und die erzeugten Vorlagen in runtime/herdr/templates/, dazu die
# Modelltabelle slickfab_models.py, die festlegt, welches Modell baut und prüft, und das
# Mess-Skript slickfab-lane, das entscheidet, ob ein PR seine Bahn behält).
# agents/ nur auf Repo-Ebene: ein src/agents/ in einem App-Projekt ist keine Bremse. Dazu die
# Merge-Bedingung des Reviewers (skills/review/), der Prüfbefehl tests/run.sh mit seinen
# Prüfskripten tests/check_*.py und die Fabrik-Konfiguration .slickfab/; normale Testdateien
# bleiben nicht sensibel. Groß/klein egal.
SENSITIVE_PATHS = tuple(re.compile(p, re.I) for p in (
    r"auth", r"migrat", r"(^|/)\.env", r"(^|[/_.-])rls([/_.-]|$)", r"(^|/)\.github/workflows/",
    r"(^|/)\.githooks/", r"(^|/)\.slickrails/", r"(^|/)hooks/", r"(^|/)\.claude/",
    r"(^|/)\.codex/", r"(^|/)runtime/herdr/slickfab_dispatch\.py$",
    r"(^|/)runtime/herdr/slickfab-dispatch$", r"(^|/)runtime/herdr/slickfab-run$",
    r"(^|/)runtime/herdr/slickfab-worktree$", r"(^|/)runtime/herdr/slickfab_templates\.py$",
    r"(^|/)runtime/herdr/gen-templates$", r"(^|/)runtime/herdr/slickfab_models\.py$",
    r"(^|/)runtime/herdr/slickfab-lane$", r"^agents/", r"(^|/)runtime/herdr/templates/",
    r"^skills/review/", r"^tests/run\.sh$", r"^tests/check_[^/]*\.py$", r"(^|/)\.slickfab/",
))
STATUS_RE = re.compile(r"^SLICKFAB-STATUS: ([A-Z_]+)$")
VERDICT_RE = re.compile(r"^SLICKFAB-VERDICT: ([A-Z_]+)$")


def _num(ticket_id):
    m = re.search(r"(\d+)$", str(ticket_id))
    return (str(ticket_id).rsplit("-", 1)[0], int(m.group(1)) if m else 0, str(ticket_id))


def branch_names(project, ticket_id, public):
    """(geltender, anderer) Name für Branch und Worktree eines Tickets.

    Im öffentlichen Repo steht die Ticket-ID in keinem öffentlichen Text, auch nicht im Branch. Der Name
    wird nur berechnet, nie gespeichert. Er ist kein Geheimnis: Kurze IDs lassen sich durchprobieren."""
    neutral = "fab-" + hashlib.sha256((project + ticket_id).encode("utf-8")).hexdigest()[:10]
    return (neutral, ticket_id.lower()) if public else (ticket_id.lower(), neutral)


def _worktree(t):
    """Branch und Worktree des Tickets: den Namen liefert das Lesen (`worktree`), sonst die ID klein."""
    return t.get("worktree") or t["id"].lower()


def _size(labels):
    found = [l for l in labels if l in SIZES]
    return found[0] if len(found) == 1 else None


def _lane(labels):
    return models.lane_of(labels)


def _has_critical(report):
    return bool(CRITICAL_RE.search(report or ""))


def _fallback(t, why, **extra):
    """Frischer Opus-Umsetzer statt der Bahn; die Ausführung nimmt zuerst das Bahn-Label ab."""
    a = {"action": "start_implementer", "ticket": t["id"], "project": t["project"], "model": models.FALLBACK_MODEL,
         "effort": None, "worktree": _worktree(t), "fresh": True, "fallback": why,
         "drop_lane": models.lane_label(_lane(t["labels"]))}
    a.update(extra)
    return a


def _open_blockers(ticket):
    return [b["id"] for b in ticket.get("blockers") or [] if b.get("state_type") not in CLOSED_STATE_TYPES]


def _is_dispatch(term):
    labels = term.get("labels") or {}
    return labels.get(DISPATCH_LABEL[0]) == DISPATCH_LABEL[1]


def _lines(text):
    """Zeilen eines Berichts; steht das Ergebnis im Codeblock, zählt die Zaunzeile direkt nach dem Marker nicht."""
    lines = (text or "").rstrip().splitlines()
    if len(lines) > 1 and lines[-1].strip() in ("```", "~~~") and lines[-2].startswith("SLICKFAB-STATUS:"):
        lines.pop()
    return lines


def parse_marker(report, role):
    """(status, verdict, fehler, risiko). Genau die Zeilen aus tracker/linear.md, nichts danach."""
    lines = _lines(report)
    if not lines:
        return None, None, "kein Marker in der Rückmeldung", None
    m = STATUS_RE.match(lines[-1])
    if not m or m.group(1) not in STATUSES:
        return None, None, "unbekannter oder fehlender Marker in der letzten Zeile: %r" % lines[-1][:80], None
    status = m.group(1)
    v = VERDICT_RE.match(lines[-2]) if len(lines) > 1 else None
    if role == "reviewer":
        if not v:   # ohne VERDICT nur als Übergabe (BLOCKED, NEEDS_CONTEXT), so die Reviewer-Rolle
            ok = status in ("BLOCKED", "NEEDS_CONTEXT")
            return status, None, None if ok else "Reviewer beendet ohne SLICKFAB-VERDICT (STATUS %s)" % status, None
        if v.group(1) not in VERDICTS:
            return status, None, "unbekannter Marker SLICKFAB-VERDICT: %s" % v.group(1), None
        if v[1] == "MERGE":
            return status, v[1], None, "LOW" if lines[-3:-2] == ["SLICKFAB-RISK: LOW"] else "HIGH"
        section = re.search(r"^### Risiko\n\n`(harmlos|braucht Engineer)` — ", "\n".join(lines), re.M)
        return status, v[1], None, {"harmlos": "LOW", "braucht Engineer": "HIGH"}[section[1]] if section else None
    if v or (len(lines) > 1 and lines[-2].startswith("SLICKFAB-VERDICT")):
        return status, None, "widersprüchlicher Marker: VERDICT-Zeile von Rolle %s" % role, None
    return status, None, None, None


OPUS_ASK_RE = re.compile(r"^Opus-Review verlangt: \S", re.M)


def _opus_review(t, terms, pr, reviewer, status, verdict):
    """Review, das selbst ein Opus-Review verlangt (Zeile `Opus-Review verlangt: <Grund>`): nie mergebar.

    Ohne VERDICT (STATUS BLOCKED) folgt ein frischer Opus-Review, wenn der Reviewer nicht schon auf Opus
    lief; ein Review ohne Modell-Merker gilt als Opus (Tabellenstandard). Mit VERDICT MERGE ist es ein
    Widerspruch und geht an den Menschen. REWORK und REPLAN bleiben, sie bringen Befunde mit."""
    if verdict == "MERGE":
        return [_needs_human(t, "widersprüchlicher Bericht: Opus-Review verlangt, aber VERDICT MERGE")]
    if verdict is None and status == "BLOCKED":
        if reviewer["labels"].get("slickfab.model") != "sonnet" or not pr.get("number") or pr.get("merged"):
            return [_needs_human(t, "Opus-Review verlangt, Reviewer lief schon auf Opus oder kein offener PR")]
        return [{"action": "start_reviewer", "ticket": t["id"], "project": t["project"], "pr": pr["number"],
                 "head": pr.get("head"), "worktree": "pr-%s" % pr["number"], "model": models.REVIEWER}]
    return None


def _youngest(terms):
    """Jüngstes Terminal (größtes seq); ältere sind überholt und werden nie neu gestartet."""
    return max(terms, key=lambda x: (x["seq"], x["id"]))


def _needs_human(ticket, reason):
    return {"action": "needs_human", "ticket": ticket["id"], "project": ticket["project"], "reason": reason}


def _is_str_list(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _opt(x, kind):
    return x is None or isinstance(x, kind)


def is_usd(x):
    """Betrag in USD: Zahl ab 0, endlich, kein true/false."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x < float("inf")


def ticket_cost(costs):
    """(Summe der bekannten Kosten in USD, Zahl der Läufe ohne Angabe). Fehlt eine Angabe, ist sie nicht 0."""
    known = [v for v in (costs or {}).values() if v is not None]
    return sum(known), len(costs or {}) - len(known)


def cost_text(costs):
    """Kosten eines Tickets zum Anzeigen: `3.20 USD` oder `Kosten unbekannt (…)`."""
    total, unknown = ticket_cost(costs)
    if unknown:
        return "Kosten unbekannt (bekannt: %.2f USD, Läufe ohne Angabe: %d)" % (total, unknown)
    return "%.2f USD" % total


def _over_cap(t, proj):
    """Grund für needs_human, wenn das Ticket über dem Deckel seiner Größe liegt; ohne Deckel None."""
    size = _size(t["labels"])
    cap = (proj.get("max_cost_per_ticket") or {}).get(size)
    if cap is None:
        return None
    total, unknown = ticket_cost(t.get("costs"))
    if total > cap:
        return "Kostendeckel überschritten: %.2f USD über %.2f USD (Größe %s)" % (total, cap, size)
    if unknown:   # nie als 0 zählen: lieber anhalten als raten
        return "%s; Kostendeckel %.2f USD (Größe %s) nicht prüfbar" % (cost_text(t.get("costs")), cap, size)
    return None


def _ticket_error(t):
    """Grund, warum ein Ticket nicht lesbar ist, sonst None. Kein Raten bei falschen Typen."""
    if not _is_str_list(t.get("labels")):
        return "labels ist keine Liste von Texten"
    if not _is_str_list(t.get("files")):
        return "files ist keine Liste von Texten"
    blockers = t.get("blockers")
    if not isinstance(blockers, list) or not all(
            isinstance(b, dict) and isinstance(b.get("id"), str) and isinstance(b.get("state_type"), str)
            for b in blockers):
        return "blockers ist keine Liste aus {id, state_type}"
    try:
        _lane(t["labels"])
    except ValueError as exc:
        return str(exc)
    if not _is_int(t.get("rework_rounds")):
        return "rework_rounds ist keine Zahl"
    if not _opt(t.get("spec"), str):
        return "spec ist kein Text"
    if not _opt(t.get("worktree"), str):
        return "worktree ist kein Text"
    both = t.get("pr_conflict")
    if both is not None and not (isinstance(both, list) and len(both) == 2 and all(_is_int(n) for n in both)):
        return "pr_conflict ist kein Paar aus PR-Nummern"
    if not isinstance(t.get("pr_open", False), bool):
        return "pr_open ist nicht true/false"
    if not (t.get("done_pr") is None or _is_int(t["done_pr"])):
        return "done_pr ist keine PR-Nummer"
    costs = t.get("costs", {})
    if not isinstance(costs, dict) or not all(isinstance(k, str) and (v is None or is_usd(v))
                                              for k, v in costs.items()):
        return "costs ist kein Objekt aus Terminal -> USD (Zahl ab 0) oder None"
    if "human_gate" in t and not isinstance(t["human_gate"], bool):
        return "human_gate ist nicht true/false"
    pr = t.get("pr")
    if pr is not None:
        if not isinstance(pr, dict) or not _is_int(pr.get("number")):
            return "pr ist kein Objekt mit Nummer"
        if pr.get("ci") not in CI_VALUES:
            return "pr.ci %r liegt außerhalb des Vertrags (green, red, pending, None)" % (pr.get("ci"),)
        if pr.get("mergeable") not in MERGEABLE_VALUES:
            return ("pr.mergeable %r liegt außerhalb des Vertrags (MERGEABLE, CONFLICTING, UNKNOWN, None)"
                    % (pr.get("mergeable"),))
        comments = pr.get("comments") or []
        if not isinstance(comments, list) or not all(
                isinstance(c, dict) and _opt(c.get("author"), str) and _is_int(c.get("at"))
                and isinstance(c.get("url"), str) and isinstance(c.get("body"), str) for c in comments):
            return "pr.comments ist keine Liste aus {author, at, url, body}"
        if not (_opt(pr.get("head"), str)
                and (pr.get("paths") is None or _is_str_list(pr.get("paths")))
                and (pr.get("risk_labels") is None or _is_str_list(pr.get("risk_labels")))
                and isinstance(pr.get("merged"), bool)):
            return "pr hat Felder mit falschem Typ"
    return None


def _terminal_error(term):
    if not (isinstance(term.get("id"), str) and isinstance(term.get("status"), str)
            and _is_int(term.get("seq")) and _opt(term.get("report"), str)
            and all(isinstance(v, str) for v in term["labels"].values())):
        return "Terminal %r unlesbar (id, status, seq, report, labels)" % (term.get("id"),)
    return None


def _project_error(proj):
    if not (_is_int(proj.get("max_parallel", DEFAULT_MAX_PARALLEL)) and _is_int(proj.get("merges", 0))
            and _is_int(proj.get("retro_at", 0))):
        return "max_parallel, merges oder retro_at ist keine Zahl"
    cap = proj.get("max_cost_per_ticket", {})
    if not isinstance(cap, dict) or not all(k in SIZES and is_usd(v) and v > 0 for k, v in cap.items()):
        return "max_cost_per_ticket ist kein Objekt aus Größe (S, M, L) -> USD über 0"
    if proj.get("github_ci", "use") not in GITHUB_CI_VALUES:
        return "github_ci %r liegt außerhalb des Vertrags (use, ignore)" % (proj.get("github_ci"),)
    if not _is_str_list(proj.get("comment_authors", [])):
        return "comment_authors ist keine Liste von Texten"
    main = proj.get("main", {})
    if not isinstance(main, dict) or not all(_opt(main.get(k), str)
                                             for k in ("sha", "ci", "checked_sha", "debugged_sha")):
        return "main ist kein Objekt aus Texten"
    return None


def decide(state):
    """Zustand -> geplante Aktionen. Wirft nie; Unlesbares wird needs_human mit Grund."""
    try:
        return _decide(state)
    except Exception as exc:  # Sicherheitsnetz: lieber anhalten als raten
        return [{"action": "needs_human", "ticket": None, "project": None,
                 "reason": "Zustand unlesbar: %s: %s" % (type(exc).__name__, exc)}]


def _decide(state):
    if not isinstance(state, dict):
        raise ValueError("state ist kein Objekt")
    me = state.get("assignee")
    projects = state.get("projects")
    tickets = state.get("tickets", [])
    terminals = state.get("terminals", [])
    specs = state.get("specs", {})
    if not isinstance(projects, dict):
        raise ValueError("projects ist kein Objekt")
    if not (isinstance(tickets, list) and isinstance(terminals, list) and isinstance(specs, dict)):
        raise ValueError("tickets/terminals sind keine Listen oder specs kein Objekt")
    if not isinstance(me, str) or not me:
        raise ValueError("assignee fehlt")

    by_issue, bad_issues, foreign = {}, {}, set()
    for term in terminals:
        if not isinstance(term, dict) or not isinstance(term.get("labels"), dict):
            continue  # ohne Labels nicht als eigenes Terminal erkennbar: nie anfassen
        issue = term["labels"].get("studio.issue")
        if not isinstance(issue, str):
            continue  # keinem Ticket zuzuordnen: nie anfassen
        if not _is_dispatch(term):
            foreign.add(issue)
            continue
        err = _terminal_error(term)
        if err:
            bad_issues.setdefault(issue, err)
        else:
            by_issue.setdefault(issue, []).append(term)
    tickets = sorted((t for t in tickets if isinstance(t, dict) and isinstance(t.get("id"), str)),
                     key=lambda t: _num(t["id"]))
    seen, dups = set(), set()
    for t in tickets:
        (dups if t["id"] in seen else seen).add(t["id"])

    actions = []
    for name in sorted(p for p in projects if isinstance(p, str)):
        proj = projects[name]
        # Nur freigeschaltete Projekte; ein kaputter Eintrag ist nie freigeschaltet und stört
        # die anderen nicht. Fehler bleiben in ihrem Projekt.
        if not isinstance(proj, dict) or proj.get("enabled") is not True:
            continue
        try:
            err = _project_error(proj)
            own_dups = sorted({t["id"] for t in tickets if t.get("project") == name and t["id"] in dups},
                              key=_num)
            if own_dups:
                err = "Ticket-IDs doppelt: " + ", ".join(own_dups)
            if err:
                actions.append({"action": "needs_human", "ticket": None, "project": name,
                                "reason": "Zustand unlesbar: " + err})
                continue
            own = tickets
            if proj.get("github_ci", "use") == "ignore":
                own = [_without_github_ci(t) for t in tickets]   # nur Kopien, gelesen werden die eigenen
            planned = _project_tickets(name, proj, me, own, by_issue, bad_issues, foreign)
            planned += _project_actions(name, proj, specs, own, by_issue, bad_issues)
        except Exception as exc:  # Sicherheitsnetz je Projekt
            planned = [{"action": "needs_human", "ticket": None, "project": name,
                        "reason": "Zustand unlesbar: %s: %s" % (type(exc).__name__, exc)}]
        actions.extend(planned)
    return actions


def _without_github_ci(t):
    """github_ci = ignore: GitHub-Checks am PR gelten als nicht vorhanden (Kopie, state bleibt)."""
    if isinstance(t.get("pr"), dict):
        return dict(t, pr=dict(t["pr"], ci=None))
    return t


def _close_merged(t, proj):
    """Gemergter PR im öffentlichen Repo: Der PR trägt dort keine Ticket-ID, die Linear-GitHub-Automatik
    findet das Ticket also nicht, und der Dispatcher setzt selbst Done. Einzige Ausnahme von „nie Done“.

    None: gilt hier nicht, es geht weiter wie sonst. Labels halten es nicht auf, der Merge ist die
    Entscheidung; `labels` nennt der Ausführung die slickfab-Labels am Ticket (für das Log, und ob ein
    Fehlschlag schon gemeldet ist)."""
    pr = t.get("pr") or {}
    if (proj.get("private") is not False or t["status"] != "In Review"
            or not (pr.get("merged") and pr.get("merged_settled"))):
        return None
    if t.get("done_pr") == pr["number"]:
        return []   # für diesen PR schon gesetzt: Ein Mensch hat das Ticket wieder geöffnet
    if t.get("pr_open"):
        return [] if "slickfab:needs-human" in t["labels"] else [_needs_human(
            t, "PR #%d gemergt, aber zum Ticket ist noch ein Pull Request offen (anderer Zielzweig, oder das Repo "
               "hat mehr als 100 offene): schließen oder das Ticket von Hand auf Done setzen" % pr["number"])]
    return [{"action": "set_done", "ticket": t["id"], "project": t["project"], "pr": pr["number"],
             "labels": [l for l in GROUP_LABELS if l in t["labels"]]}]


def _merged_open(t, pr, proj):
    """Gemergt, aber das Ticket läuft noch: Im öffentlichen Repo ordnet die Automatik nie zu."""
    if not pr.get("merged_settled"):
        return []
    if proj.get("private") is not False:
        return [_needs_human(t, MERGED_OPEN)]
    return [_needs_human(t, "PR gemergt (#%d), Ticket steht auf %s: Der Dispatcher setzt Done nur aus In Review; "
                            "Status von Hand setzen" % (pr["number"], t["status"]))]


def _project_tickets(name, proj, me, tickets, by_issue, bad_issues, foreign):
    actions, mine, ready = [], [], []
    for t in tickets:
        if t.get("project") != name or t.get("assignee") != me:
            continue
        if t.get("status") not in ("Todo",) + ACTIVE_STATUSES:
            continue
        err = _ticket_error(t) or bad_issues.get(t["id"])
        if err and _is_str_list(t.get("labels")) and "slickfab:needs-human" in t["labels"]:
            continue  # schon beim Menschen geparkt: kein erneutes needs_human je Tick
        if err:
            actions.append(_needs_human(t, "Ticket unlesbar: " + err))
            continue
        labels = t["labels"]
        closing = _close_merged(t, proj)
        if closing is not None:
            actions.extend(closing)
            continue
        if "slickfab:needs-human" in labels:
            continue
        group =[l for l in GROUP_LABELS if l in labels]
        if len(group) > 1:
            actions.append(_needs_human(t, "widersprüchliche Labels: " + ", ".join(group)))
            continue
        if t.get("pr_conflict") and group != ["slickfab:replan"]:
            actions.append(_needs_human(t, "zwei offene Pull Requests zu diesem Ticket (#%d und #%d, alter und "
                                           "neuer Branchname): einen davon schließen" % tuple(t["pr_conflict"])))
            continue
        if group == ["slickfab:ready"] and _size(labels) is not None:
            ready.append(t)  # wartet auf den Menschen; nur dessen PR-Kommentare holen es zurück (Review A1)
            continue
        if group and group[0] in HALT_LABELS:
            continue
        if _size(labels) is None:
            actions.append(_needs_human(t, "Größe unbekannt: genau eines von S, M, L erwartet"))
            continue
        over = _over_cap(t, proj)
        if over:   # über dem Kostendeckel: keine neue Rolle, das Ticket geht an den Menschen
            actions.append(_needs_human(t, over))
            continue
        mine.append(t)
    # Mit eigenem Terminal läuft ein Ticket, auch wenn Linear noch Todo zeigt. Für Obergrenze
    # und Dateischutz zählen auch angehaltene (ready/needs-human/replan) und unlesbare Tickets.
    active = [t for t in mine if by_issue.get(t["id"])]
    active_ids = {t["id"] for t in active}
    occupying = [t for t in tickets if t.get("project") == name and t.get("assignee") == me
                 and t.get("status") in ("Todo",) + ACTIVE_STATUSES
                 and (by_issue.get(t["id"]) or t["id"] in bad_issues)]
    busy_files = set()
    for t in occupying:
        if _is_str_list(t.get("files")):
            busy_files.update(t["files"])
    running = len(occupying)
    limit = proj.get("max_parallel", DEFAULT_MAX_PARALLEL)
    for t in mine:
        if t["status"] != "Todo" or t["id"] in active_ids or t["id"] in foreign:
            continue
        if _open_blockers(t):
            continue
        files = set(t["files"])
        if files & busy_files or running >= limit:
            continue
        actions.append({"action": "start_implementer", "ticket": t["id"], "project": name,
                        # nach einem Rückfall (Merker am Ticket) bleibt es bei Opus, wie bei Nachbesserungen
                        "model": models.FALLBACK_MODEL if t.get("fallback") else models.model_for(
                            "implementer", _size(t["labels"]), _lane(t["labels"])),
                        "effort": None,
                        "worktree": _worktree(t), "fresh": False})
        busy_files |= files
        running += 1
    watched = [(t, False) for t in active] + [(t, True) for t in ready if by_issue.get(t["id"])]
    for t, is_ready in sorted(watched, key=lambda x: _num(x[0]["id"])):
        terms = by_issue[t["id"]]
        actions.extend(_ready_comments(t, terms, proj) if is_ready else _in_flight(t, terms, proj))
    return actions


def _ready_comments(t, terms, proj):
    """Ticket mit `slickfab:ready`: Genau dann liest der Mensch den PR. Ein neuer Kommentar eines erlaubten
    Autors geht als Runde an den Umsetzer, das Label kommt dabei ab; nie ein Merge (Review A1)."""
    if _youngest(terms)["status"] in WAITING:
        return []
    fresh = _fresh_comments(t, terms, proj)
    if not fresh:
        return []
    over = _over_cap(t, proj)   # ready wartet auch über dem Deckel; erst eine neue Rolle hält an
    if over:
        return [_needs_human(t, over)]
    acts = _on_comments(t, terms, "implementer", None, fresh)
    for a in acts:
        if a["action"] in ("send_rework", "start_implementer"):
            a["unlabel"] = "slickfab:ready"
    return acts


def _project_actions(name, proj, specs, tickets, by_issue, bad_issues):
    """Nach dem Merge: Prüfung auf dem Hauptzweig, Debug bei rotem CI, Retro, Verify."""
    me = {"id": None, "project": name}
    actions = []

    # Wächter zuerst und unabhängig davon, ob gerade neue Arbeit fällig ist.
    own_specs = sorted((i for i, sp in specs.items() if isinstance(sp, dict) and sp.get("project") == name),
                       key=_num)
    for issue in [name] + own_specs:
        if issue in bad_issues:
            actions.append(_needs_human(me, bad_issues[issue]))
            continue
        for role in PROJECT_ROLES:
            terms = [x for x in by_issue.get(issue, []) if x["labels"].get("studio.role") == role]
            if terms and _youngest(terms)["status"] == DEAD:
                actions.append(_restart_or_human(me, _youngest(terms), terms, "Agent tot"))

    def busy(role, issue):
        """True, wenn der jüngste Agent dieser Rolle läuft, tot ist (Wächter oben) oder unlesbar."""
        terms = [x for x in by_issue.get(issue, []) if x["labels"].get("studio.role") == role]
        return issue in bad_issues or bool(terms) and _youngest(terms)["status"] not in FINISHED

    main = proj.get("main") or {}
    sha = main.get("sha")
    if sha and sha != main.get("checked_sha") and not busy("check", name):
        actions.append({"action": "post_merge_check", "project": name, "sha": sha})
    if sha and main.get("ci") == "red" and sha != main.get("debugged_sha") and not busy("debug", name):
        actions.append({"action": "start_debug", "project": name, "sha": sha})
    merges, retro_at = proj.get("merges", 0), proj.get("retro_at", 0)
    if merges - retro_at >= RETRO_EVERY and not busy("retro", name):
        actions.append({"action": "start_retro", "project": name, "merges": merges})
    for spec_id in sorted(specs, key=_num):
        spec = specs[spec_id]
        if not isinstance(spec, dict) or spec.get("project") != name:
            continue
        if not isinstance(spec.get("verified"), bool):
            actions.append(_needs_human({"id": spec_id, "project": name}, "Spec unlesbar: verified fehlt"))
            continue
        children = [t for t in tickets if t.get("spec") == spec_id]
        ids, booked = [t["id"] for t in children], spec.get("verified_tickets")   # None: alte Buchung ohne Menge
        if spec["verified"] and (booked is None or set(ids) <= set(booked)) or spec.get("state_type") in CLOSED_SPEC_STATE_TYPES:
            continue  # für diese Tickets verifiziert oder in Linear schon geschlossen; neues Fix-Ticket prüft nach
        statuses = [t.get("status") for t in children]
        if ("Done" in statuses and all(st in CLOSED_STATUSES for st in statuses)
                and not busy("verify", spec_id)):
            actions.append({"action": "start_verify", "project": name, "spec": spec_id, "tickets": ids})
    return actions


def _in_flight(t, terms, proj):
    """Ticket in Arbeit mit Dispatch-Terminals: Wächter, dann Marker des letzten Terminals."""
    current = _youngest(terms)
    status_ = current["status"]
    if status_ == DEAD:
        return [_restart_or_human(t, current, terms, "Agent tot")]
    if status_ in WAITING:
        return []
    if status_ not in FINISHED:
        return [_needs_human(t, "unbekannter Terminal-Status %r bei %s" % (status_, current.get("id")))]
    role = current["labels"].get("studio.role")
    status, verdict, err, risk = parse_marker(current.get("report"), role)
    if err:
        return [_needs_human(t, err)]
    lane_impl = role == "implementer" and _lane(t["labels"]) is not None
    if lane_impl and status in ("BLOCKED", "NEEDS_CONTEXT"):
        # Rückfall vor der Kommentar-Runde (Review); neue PR-Kommentare gehen mit, sonst gälten sie
        # als übergeben (Pre-Push-Review)
        fresh = _fresh_comments(t, terms, proj)
        return [_fallback(t, status, **({"comments": fresh} if fresh else {}))]
    if role == "reviewer" and OPUS_ASK_RE.search(current.get("report") or ""):
        acts = _opus_review(t, terms, t.get("pr") or {}, current, status, verdict)
        if acts:
            return acts
    if status == "BLOCKED":
        return [_needs_human(t, "%s meldet BLOCKED" % role)]
    known = role in ("implementer", "reviewer")
    fresh = _fresh_comments(t, terms, proj) if known else []
    if fresh and not (role == "reviewer" and verdict == "REPLAN"):
        actions = _on_comments(t, terms, role, verdict, fresh)
    elif status == "NEEDS_CONTEXT":
        return [_restart_or_human(t, current, terms, "%s meldet NEEDS_CONTEXT" % role)]
    elif not known:
        return [_needs_human(t, "unbekannte Rolle %r am Ticket" % (role,))]
    elif role == "reviewer":
        actions = _after_review(t, terms, current, status, verdict, proj, risk)
    else:
        pr = t.get("pr")
        if not pr or not pr.get("number"):
            return [_needs_human(t, "Umsetzer meldet %s, aber kein offener Pull Request" % status)]
        if pr.get("merged"):
            return _merged_open(t, pr, proj)
        start = {"action": "start_reviewer", "ticket": t["id"], "project": t["project"],
                 "pr": pr["number"], "head": pr.get("head"), "worktree": "pr-%s" % pr["number"]}
        lane = _lane(t["labels"])
        if lane:   # ohne Bahn gilt der Standard der Rolle aus der Tabelle (slickfab-run)
            start["model"] = models.model_for("reviewer", _size(t["labels"]), lane)
        return [start]
    pr = t.get("pr") or {}
    labels, head = pr.get("risk_labels"), pr.get("head")
    if risk and labels is not None and head and not pr.get("merged") and head == current["labels"].get("slickfab.head"):
        label, other = ("risk:low", "risk:high") if risk == "LOW" else ("risk:high", "risk:low")
        if label not in labels or other in labels:
            actions = actions or [{"action": "pr_risk", "ticket": t["id"], "project": t["project"]}]
            actions[0]["risk_edit"] = {"pr": pr["number"], "add": label, "remove": other if other in labels else None}
    return actions


def is_report(body):
    """Bericht einer Rolle (Marker-Block am Ende), kein Kommentar eines Menschen."""
    lines = _lines(body)
    return bool(lines) and lines[-1].startswith("SLICKFAB-STATUS:")


def _fresh_comments(t, terms, proj):
    """URLs der PR-Kommentare erlaubter Autoren, die der Umsetzer noch nicht bekommen hat.

    Erlaubt sind nur die Logins aus `comment_authors` des Projekts (Factory-Konfiguration), nie
    etwas aus Ticketdaten. Neu heißt: jünger als der letzte Auftrag an den Umsetzer (sein seq, ms);
    ohne Umsetzer-Terminal zählt das jüngste Terminal. Berichte der Rollen zählen nicht."""
    pr = t.get("pr") or {}
    if pr.get("merged"):
        return []
    allowed = {a.lower() for a in proj.get("comment_authors") or []}
    impls = [x for x in terms if x["labels"].get("studio.role") == "implementer"]
    since = _youngest(impls or terms)["seq"]
    return [c["url"] for c in sorted(pr.get("comments") or [], key=lambda c: (c["at"], c["url"]))
            if isinstance(c["author"], str) and c["author"].lower() in allowed and c["at"] > since
            and not is_report(c["body"])]


def _on_comments(t, terms, role, verdict, fresh):
    """Neue Kommentare erlaubter Autoren: zurück an den Umsetzer (oder ab der Obergrenze an den
    Menschen), nie ein Merge. Mit REWORK-Verdict ist es dieselbe Runde, sonst eine eigene."""
    pr, rounds = t.get("pr") or {}, t.get("rework_rounds")
    if role == "reviewer" and verdict == "REWORK":
        return _rework(t, terms, pr, rounds, comments=fresh, critical=_has_critical(_youngest(terms).get("report")))
    cause = _pr_causes(pr) if role == "reviewer" and verdict == "MERGE" else []
    return _rework(t, terms, pr, rounds + 1 if _is_int(rounds) else rounds, cause + ["comment"], fresh)


def _pr_causes(pr):
    """Rotes CI und Konflikte mit main: Anlässe für eine Runde ohne REWORK-Verdict."""
    return [c for c, hit in (("ci", pr.get("ci") == "red"), ("conflict", pr.get("mergeable") == "CONFLICTING"))
            if hit]


def _restart_or_human(t, term, terms, reason):
    """Wächter: einmal neu starten mit Übergabe, danach entscheidet ein Mensch.

    Der Deckel gilt je Ticket (bzw. Projekt-Issue) und Rolle: gezählt wird das Maximum von
    slickfab.restarts über alle Terminals dieser Rolle, auch über alte, ersetzte."""
    role = term["labels"].get("studio.role")
    done = 0
    for other in terms:
        if other["labels"].get("studio.role") != role:
            continue
        raw = other["labels"].get("slickfab.restarts", "0")
        if not raw.isdigit():
            return _needs_human(t, "%s; Neustart-Zähler unlesbar (%r bei %s)" % (reason, raw, other["id"]))
        done = max(done, int(raw))
    if done >= MAX_RESTARTS:
        return _needs_human(t, "%s nach %d Neustart(s) bei %s" % (reason, done, term.get("id")))
    return {"action": "restart_agent", "ticket": t["id"], "project": t["project"], "terminal": term["id"],
            "role": term["labels"].get("studio.role"), "handoff": True, "restarts": done + 1, "reason": reason}


def _label(t, label, reason):
    return {"action": "label", "ticket": t["id"], "project": t["project"], "label": label, "reason": reason}


def _after_review(t, terms, reviewer, status, verdict, proj, risk):
    pr = t.get("pr") or {}
    if verdict == "REPLAN":
        return [_label(t, "slickfab:replan", "Reviewer: REPLAN")]
    if verdict == "REWORK":
        return _rework(t, terms, pr, t.get("rework_rounds"), critical=_has_critical(reviewer.get("report")))
    if pr.get("merged"):
        return _merged_open(t, pr, proj)
    # Rotes CI und Konflikte mit main gehen nie als ready zum Menschen, sondern zurück an den
    # Umsetzer, als eigene Runde unter derselben Obergrenze (die Ausführung bucht sie am Ticket).
    cause = _pr_causes(pr)
    if cause:
        rounds = t.get("rework_rounds")
        return _rework(t, terms, pr, rounds + 1 if _is_int(rounds) else rounds, cause)
    reasons = _merge_blockers(t, reviewer, status, pr, proj, risk)
    if reasons:
        return [_label(t, "slickfab:ready", "kein Auto-Merge: " + "; ".join(reasons))]
    ci_ok = pr.get("ci") == "green" or proj.get("github_ci") == "ignore"   # ignore: das Review zählt
    if not ci_ok or pr.get("mergeable") != "MERGEABLE":
        return []  # CI läuft noch oder Mergebarkeit ist unklar: Auto-Merge wartet, gemergt wird nie
    return [{"action": "merge", "ticket": t["id"], "project": t["project"], "pr": pr["number"], "head": pr["head"]}]


def _rework(t, terms, pr, n, cause=None, comments=None, critical=False):
    """Nachbesserung Runde n. `cause` gesetzt: Runde ohne REWORK-Verdict, die Ausführung bucht sie.
    In einer Bahn: Critical-Befund oder ab Runde 2 frischer Opus-Umsetzer (Rückfall)."""
    if not isinstance(n, int) or n < 1:
        return [_needs_human(t, "REWORK ohne gültige Rundenzahl (rework_rounds=%r)" % (n,))]
    if n > MAX_REWORK_ROUNDS:
        return [_needs_human(t, "Nachbessern erschöpft: Runde %d von höchstens %d" % (n, MAX_REWORK_ROUNDS))]
    labels = t.get("labels") or []
    lane = _lane(labels)
    # Nach einem Rückfall bleibt es bei Opus, auch ohne Bahn-Label (Merker am Ticket, Zweitmeinung)
    base = models.FALLBACK_MODEL if t.get("fallback") else models.model_for("implementer", _size(labels), lane)
    start = {"action": "start_implementer", "ticket": t["id"], "project": t["project"], "model": base,
             "effort": None, "worktree": _worktree(t), "fresh": True, "round": n, "pr": pr.get("number")}
    extra = {"cause": cause} if cause else {}
    if comments:
        extra["comments"] = comments
    start.update(extra)
    if lane and (critical or n >= 2):
        start = _fallback(t, "critical" if critical else "second_rework", **{k: v for k, v in start.items()
                                                                              if k in ("round", "pr", "cause", "comments")})
    if n > SAME_IMPLEMENTER_ROUNDS:
        start["model"], start["effort"] = models.FALLBACK_MODEL, FRESH_EFFORT
        return [start]
    if start.get("fallback"):
        return [start]
    impls = [x for x in terms if x["labels"].get("studio.role") == "implementer"]
    if not impls or _youngest(impls)["status"] == DEAD:
        return [start]
    impl = _youngest(impls)
    if impl["status"] not in FINISHED:
        return []  # nie in ein arbeitendes oder auf Erlaubnis wartendes Terminal tippen
    return [dict({"action": "send_rework", "ticket": t["id"], "project": t["project"], "terminal": impl["id"],
                  "round": n, "pr": pr.get("number")}, **extra)]


def _merge_blockers(t, reviewer, status, pr, proj, risk):
    """Gründe gegen Auto-Merge; leer heißt: alle Bedingungen erfüllt."""
    labels = t.get("labels") or []
    reasons = []
    if risk != "LOW":
        reasons.append("Risiko HIGH: Engineer prüft den Diff")
    if _size(labels) != "S":
        reasons.append("Größe %s statt S" % _size(labels))
    if ONE_WAY in labels:
        reasons.append(ONE_WAY)
    if t.get("human_gate") is True:
        # Ruling des Masters (Review A3): ein Kommentar hat es aus ready zurückgeholt; der Mensch sieht es wieder
        reasons.append("war schon beim Menschen (Kommentar holte es aus ready), nie Auto-Merge")
    paths = pr.get("paths")
    if not isinstance(paths, list):
        reasons.append("geänderte Pfade unbekannt")
    else:
        hits = [p for p in paths if any(rx.search(str(p)) for rx in SENSITIVE_PATHS)]
        if hits:
            reasons.append("sensible Pfade: " + ", ".join(sorted(hits)))
    if proj.get("auto_merge") is not True:
        reasons.append("auto_merge im Projekt aus")
    if status != "DONE":
        reasons.append("Reviewer meldet Bedenken (%s)" % status)
    if not pr.get("head") or reviewer["labels"].get("slickfab.head") != pr.get("head"):
        reasons.append("PR-Head %s ist nicht der geprüfte Head %s"
                       % (pr.get("head"), reviewer["labels"].get("slickfab.head")))
    return reasons
