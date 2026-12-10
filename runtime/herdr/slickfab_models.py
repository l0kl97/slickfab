"""Modelltabelle: welches Modell eine Rolle bekommt, nach Größe und Bahn.

Die einzige Stelle für die Modellwahl. slickfab-run und der Dispatcher (slickfab_dispatch.py,
slickfab-dispatch) lesen das Modell nur hier; das Feld `model` in agents/<rolle>.md bestimmt es
nicht mehr. Herkunft: Spec „Fast Lane und Versionspflege“, Abschnitt „Drei Bahnen“.

  Bahn         Umsetzer               Reviewer
  lane:fast    sonnet                 opus; sonnet mit Schalter review_model_fast
  lane:mech    haiku                  sonnet          (nur mit Schalter lane_mech, sonst ohne Bahn)
  ohne Bahn    S sonnet, M/L opus     opus
  Planer, Challenger, Verifier, Debugger, Retro: immer opus.

Umsetzer ohne Größe: FALLBACK_MODEL (opus), die sichere Richtung, auch mit Bahn. Nur Python-Standardbibliothek (3.9).
"""

SIZES = ("S", "M", "L")
LANES = ("fast", "mech")
LANE_PREFIX = "lane:"
FALLBACK_MODEL = "opus"
# Schalter, beide aus bis zur Freigabe: review_model_fast nach dem Pilot der Fast Lane,
# lane_mech für Stufe 2 (Doku, Umbenennung, Format).
SWITCHES = {"review_model_fast": False, "lane_mech": False}
ALWAYS_OPUS = ("planner", "challenger", "verifier", "debugger", "retro")
IMPLEMENTER_BY_SIZE = {"S": "sonnet", "M": "opus", "L": "opus"}
IMPLEMENTER_BY_LANE = {"fast": "sonnet", "mech": "haiku"}
REVIEWER = "opus"
REVIEWER_FAST_SWITCHED = "sonnet"
REVIEWER_MECH = "sonnet"
# Grenzen einer Bahn am echten PR (Spec: höchstens 3 Dateien und rund 150 Zeilen, Größe S bei fast).
# Gemessen von slickfab-lane; sensible Pfade stehen in slickfab_dispatch.SENSITIVE_PATHS.
LANE_MAX_FILES = 3
LANE_MAX_LINES = 150   # Zugänge + Abgänge
LANE_SIZE = {"fast": "S"}


def _switches(switches):
    sw = dict(SWITCHES)
    for key, value in (switches or {}).items():
        if key not in SWITCHES:
            raise ValueError("unbekannter Schalter %r (bekannt: %s)" % (key, ", ".join(sorted(SWITCHES))))
        if not isinstance(value, bool):
            raise ValueError("Schalter %s ist nicht true/false: %r" % (key, value))
        sw[key] = value
    return sw


def model_for(role, size=None, lane=None, switches=None):
    """Modell für Rolle, Größe (S/M/L/None) und Bahn (fast/mech/None). Wirft ValueError mit Grund."""
    sw = _switches(switches)
    if size is not None and size not in SIZES:
        raise ValueError("ungültige Größe %r (erlaubt: %s)" % (size, ", ".join(SIZES)))
    if lane is not None and lane not in LANES:
        raise ValueError("ungültige Bahn %r (erlaubt: %s)" % (lane, ", ".join(LANES)))
    if lane == "mech" and not sw["lane_mech"]:
        lane = None   # Stufe 2 noch nicht frei: wie ohne Bahn
    if role in ALWAYS_OPUS:
        return "opus"
    if role == "implementer":
        if size is None:
            return FALLBACK_MODEL   # ohne Größe immer Opus, auch mit Bahn (Entscheidung am Ticket)
        if lane:
            return IMPLEMENTER_BY_LANE[lane]
        return IMPLEMENTER_BY_SIZE.get(size, FALLBACK_MODEL)
    if role == "reviewer":
        if lane == "fast":
            return REVIEWER_FAST_SWITCHED if sw["review_model_fast"] else REVIEWER
        if lane == "mech":
            return REVIEWER_MECH
        return REVIEWER
    raise ValueError("Rolle %r steht nicht in der Modelltabelle" % (role,))


def in_table(role):
    """True, wenn die Tabelle die Rolle kennt; eigene Rollen (slickfab-run --agents) stehen nicht drin."""
    return role in ALWAYS_OPUS or role in ("implementer", "reviewer")


def lane_label(lane):
    return LANE_PREFIX + lane


def lane_of(labels, switches=None):
    """Bahn aus den Ticket-Labels: fast, mech (nur mit Schalter lane_mech) oder None.
    Unbekannte lane:-Labels zählen nicht; zwei Bahn-Labels sind ein Widerspruch (ValueError)."""
    found = sorted(l for l in labels if l in [lane_label(x) for x in LANES])
    if len(found) > 1:
        raise ValueError("mehrere Bahn-Labels: " + ", ".join(found))
    if not found:
        return None
    lane = found[0][len(LANE_PREFIX):]
    if lane == "mech" and not _switches(switches)["lane_mech"]:
        return None
    return lane
