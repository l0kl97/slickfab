#!/bin/sh
# Rückfall für die Rollen-Wächter, wenn python3 fehlt oder zu alt ist.
#
# Die Wächter (role_bash_guard.py, docs_lookup_guard.py) laufen über python3. Fehlt es,
# scheitert ihr Hook-Befehl, `|| true` macht Exit 0, und der Tool-Aufruf ginge ohne Prüfung
# durch. Dieser Hook braucht nur sh und sed: Er liest `agent_type` aus dem Hook-Eingang.
# Gehört die Rolle zu den Rollen im Argument (Komma-Liste) und ist kein python3 >= 3.9
# lauffähig, lehnt er ab. Außerhalb dieser Rollen greift er nie ein und startet kein python3.
#
# Ein: Hook-JSON auf stdin, Rollen als $1. Aus: bei Ablehnung JSON mit permissionDecision
# deny, immer Exit 0.
roles=",${1:-},"
input=$(cat)
agent=$(printf '%s\n' "$input" | sed -n 's/.*"agent_type"[[:space:]]*:[[:space:]]*"\([^"\\]*\)".*/\1/p' | sed -n 1p)
[ -n "$agent" ] || exit 0
case "$roles" in
  *",$agent,"*) ;;
  *) exit 0 ;;
esac
if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
  exit 0
fi
printf '%s\n' '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "slickfab-Waechter nicht lauffaehig (python3 >= 3.9 fehlt), im Zweifel abgelehnt"}}'
exit 0
