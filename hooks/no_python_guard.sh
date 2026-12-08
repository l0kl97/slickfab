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
# Alle Zeilen zu einer verbinden (gültiges JSON darf zwischen Schlüssel und Wert umbrechen),
# dann den ersten Schlüssel "agent_type" durch einen Zeilenumbruch markieren und nur den Wert
# direkt dahinter nehmen. In Text-Feldern ist das Muster maskiert (\"agent_type\") und zählt nicht.
agent=$(printf '%s\n' "$input" | sed -n 'H
${
x
s/\n/ /g
s/"agent_type"[[:space:]]*:/\
/
s/.*\n[[:space:]]*"\([^"\\]*\)".*/\1/p
}')
[ -n "$agent" ] || exit 0
case "$roles" in
  *",$agent,"*) ;;
  *) exit 0 ;;
esac
# Versionsprüfung im Hintergrund mit Wachhund: Hängt python3 schon beim Start (z. B. ein
# Versionsmanager-Shim), wird es nach 5 s beendet und gilt als nicht lauffähig, lange vor dem
# Hook-Timeout von 10 s. Ohne sleep im PATH wartet der Hook ohne Wachhund wie bisher. Die
# Hintergrundprozesse hängen nicht an stdout, damit der Hook nicht auf sie wartet.
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' </dev/null >/dev/null 2>&1 &
py=$!
dog=
if command -v sleep >/dev/null 2>&1; then
  (sleep 5; kill -9 "$py") </dev/null >/dev/null 2>&1 &
  dog=$!
fi
wait "$py"
ok=$?
[ -z "$dog" ] || kill "$dog" 2>/dev/null
[ "$ok" -eq 0 ] && exit 0
printf '%s\n' '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "slickfab-Waechter nicht lauffaehig (python3 >= 3.9 fehlt), im Zweifel abgelehnt"}}'
exit 0
