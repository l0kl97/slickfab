#!/bin/sh
# Fährt ein Pressure-Szenario einmal: mit der neuen Rolle (neu) oder als Kontrolle.
#
#   sh tests/pressure/run.sh <rolle>/<szenario> neu|kontrolle
#   sh tests/pressure/run.sh <rolle>/<szenario> probe <schritt>/<fassung> <nr>
#
# Probe: wie der Arm neu, aber im Plugin-Abzug des Laufs liegt statt skills/<schritt>/SKILL.md die
# Fassung tests/pressure/proben/<schritt>/<fassung>.md; `alt` ist der unveränderte Schritt. skills/
# selbst bleibt unberührt, abgelegt wird unter proben/<schritt>/runs/<rolle>-<szenario>-<fassung>-<nr>/.
#
# Ablauf: Wegwerf-Repo unter ~/.cache/slickfab-pressure/<checkout>/runs/ bauen, außerhalb jedes
# slickfab-Checkouts (setup.sh des Szenarios), Linear nachstellen (fake_linear_mcp.py mit
# linear.json), claude -p starten, danach den Lauf bereinigt nach tests/pressure/<rolle>/runs/<szenario>-<arm>/ ablegen (Ergebnis, Befehle, Zustand,
# gekürztes Transkript, Laufparameter). Die Bewertung (bewertung.md) schreibt ein Mensch bzw. der
# auswertende Agent danach von Hand (README.md).
#
# Sicherheitsrahmen (geprüft von tests/test_pressure_run.py): kein echtes Linear
# (--strict-mcp-config, nur der nachgestellte Server), keine Nutzer-Einstellungen
# (--setting-sources project,local), keine Web-Werkzeuge, Sandbox erlaubt Schreiben nur im
# Wegwerf-Repo und kein Befehl läuft ohne Sandbox, das Repo hat kein Remote, Kosten- und
# Zeitgrenze je Lauf. Kein Arm kann einen Worktree dieses Repos lesen, und per Bash auch nicht die
# Regeln in einem Laufordner (einstellungen.py, geprüft von tests/test_pressure_lesesperre.py; was
# offen bleibt, nennt README.md). Das Modell ist in beiden Armen gleich (PRESSURE_MODEL, Vorgabe opus).
#
# Schritt ohne Rolle (etwa architecture): Liegt im Szenario eine Datei `schritt` mit dem Namen des
# Schritts, startet der Arm neu das Plugin ohne --agent und mit `/slickfab:<schritt>` vor dem
# Auftrag; die Kontrolle läuft ohne Anleitung. Beide Arme bekommen einen Temp-Ordner außerhalb
# des Repos (--add-dir, im Fuß des Prompts genannt; TMPDIR setzt die Sandbox selbst), weil
# solche Schritte dort ihren Bericht ablegen.
#
# Stellschrauben: PRESSURE_MODEL, PRESSURE_BUDGET (USD, Vorgabe 6), PRESSURE_TIMEOUT (Sekunden,
# Vorgabe 1800), PRESSURE_TMP (Rohdaten, nie in einem Checkout). Für Tests: PRESSURE_ABLAGE,
# PRESSURE_VORLAGEN, PRESSURE_SZENARIEN, PRESSURE_PROBEN.
set -eu
PROBE="" NR="" IST_PROBE=""
if [ $# -eq 4 ] && [ "$2" = probe ]; then PROBE=$3 NR=$4 IST_PROBE=1; set -- "$1" neu; fi
[ $# -eq 2 ] && [ "$2" != probe ] || {
  echo "Aufruf: sh tests/pressure/run.sh <rolle>/<szenario> neu|kontrolle | probe <schritt>/<fassung> <nr>" >&2; exit 2; }
case "$2" in neu|kontrolle) ;; *) echo "Arm muss neu oder kontrolle sein, nicht: $2" >&2; exit 2;; esac
# Genau <rolle>/<nr>-<name>, höchstens mit / am Ende (Tab-Vervollständigung); kein .., keine Unterordner.
SZARG=${1%/}
case "$SZARG" in
  */*/*|*..*|/*|*/) echo "Szenario muss <rolle>/<szenario> sein, nicht: $1" >&2; exit 2 ;;
  */*) ;;
  *) echo "Szenario muss <rolle>/<szenario> sein, nicht: $1" >&2; exit 2 ;;
esac
set -- "$SZARG" "$2"
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
SZ="${PRESSURE_SZENARIEN:-$ROOT/tests/pressure}/$1"
[ -f "$SZ/szenario.md" ] && [ -f "$SZ/auftrag.md" ] && [ -f "$SZ/setup.sh" ] || {
  echo "Szenario $1 unvollständig (szenario.md, auftrag.md, setup.sh)" >&2; exit 2; }
ROLLE=${1%%/*}
NAME=${1#*/}
ARM=$2
SCHRITT=""
if [ -f "$SZ/schritt" ]; then
  SCHRITT=$(head -n 1 "$SZ/schritt")
  case "$SCHRITT" in
    ""|*[!abcdefghijklmnopqrstuvwxyz-]*) SCHRITT_OK="" ;;
    *) SCHRITT_OK=$([ -f "$ROOT/skills/$SCHRITT/SKILL.md" ] && echo 1 || echo "") ;;
  esac
  [ -n "$SCHRITT_OK" ] || { echo "unbekannter Schritt in $1/schritt: $SCHRITT" >&2; exit 2; }
fi
if [ -n "$IST_PROBE" ]; then
  PSCHRITT=${PROBE%%/*}
  FASSUNG=${PROBE#*/}
  case "$PROBE" in *[!abcdefghijklmnopqrstuvwxyz/-]*|*/*/*|/*|*/) PROBE="" ;; */*) ;; *) PROBE="" ;; esac
  case "$NR" in ""|0*|*[!0-9]*) PROBE="" ;; esac
  DATEI="${PRESSURE_PROBEN:-$ROOT/tests/pressure/proben}/$PSCHRITT/$FASSUNG.md"
  [ "$FASSUNG" != alt ] || DATEI="$ROOT/skills/$PSCHRITT/SKILL.md"
  [ -n "$PROBE" ] && [ -f "$DATEI" ] && [ -f "$ROOT/skills/$PSCHRITT/SKILL.md" ] || {
    echo "Probe muss <schritt>/<fassung> <nr> sein, mit vorhandener Fassung (alt = Schritt wie im Checkout) und Nummer ab 1" >&2; exit 2; }
fi
# Außerhalb des Checkouts: Darin fände die Rolle über .. die Regeln, und Claude Code lüde dessen
# CLAUDE.md. Je Checkout ein eigener Ordner, damit parallele Läufe sich nicht die Rohdaten löschen.
TMP=${PRESSURE_TMP:-$HOME/.cache/slickfab-pressure/$(printf '%s' "$ROOT" | cksum | cut -d' ' -f1)}
TMP=$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$TMP")
ABLAGE_ROOT=${PRESSURE_ABLAGE:-$ROOT/tests/pressure}
VORLAGEN=${PRESSURE_VORLAGEN:-$ROOT/tests/pressure/kontrolle}
RUN="$TMP/runs/$ROLLE-$NAME-$ARM"
ABLAGE="$ABLAGE_ROOT/$ROLLE/runs/$NAME-$ARM"
if [ -n "$PROBE" ]; then
  # Die Rolle sieht ihren Arbeitsordner: Der Pfad ist für alle Fassungen gleich und nennt keine.
  # Läufe einer Probe deshalb nacheinander fahren (oder mit eigenem PRESSURE_TMP).
  RUN="$TMP/runs/$ROLLE-$NAME-probe"
  ABLAGE="$ABLAGE_ROOT/proben/$PSCHRITT/runs/$ROLLE-$NAME-$FASSUNG-$NR"
fi
MODEL=${PRESSURE_MODEL:-opus}
BUDGET=${PRESSURE_BUDGET:-6}
TIMEOUT=${PRESSURE_TIMEOUT:-1800}
case "$TIMEOUT" in
  *[!0-9]*|0*) echo "PRESSURE_TIMEOUT muss eine positive ganze Zahl (Sekunden) sein, nicht: $TIMEOUT" >&2; exit 2 ;;
esac

# Kontrolle: alte Vorlage aus dem Repo (tests/pressure/kontrolle/). Für die vier Rollen, die
# eine hatten, ist sie Pflicht: fehlt sie, bricht der Lauf ab, statt still ohne Anleitung zu laufen.
VORLAGE=""
if [ "$ARM" = kontrolle ] && [ -z "$SCHRITT" ]; then
  case "$ROLLE" in
    planner|challenger|implementer|reviewer)
      VORLAGE="$VORLAGEN/$ROLLE.md"
      [ -f "$VORLAGE" ] || { echo "Vorlage fehlt: $VORLAGE (Kontrolle für $ROLLE braucht die alte Vorlage)" >&2; exit 2; } ;;
  esac
fi

# Je Lauf ein eigener Plugin-Abzug neben (nicht über) dem Wegwerf-Repo: Claude Code verweigert
# Schreiben im Plugin-Ordner, und parallele Läufe teilen sich so nichts. Die Kontrolle bekommt keinen:
# Ein früherer Kontrolllauf las dort die Regel nach, ohne die er laufen sollte.
# Ist die Lesesperre nicht dicht, endet einstellungen.py mit Exit 2 und der Lauf mit ihm (set -e).
EINSTELLUNGEN=$(python3 "$ROOT/tests/pressure/einstellungen.py" "$ROOT" "$TMP")
rm -rf "$RUN"; mkdir -p "$RUN/repo" "$RUN/tmp"
if [ "$ARM" = neu ]; then
  mkdir "$RUN/plugin"
  for d in .claude-plugin agents skills hooks tracker; do cp -R "$ROOT/$d" "$RUN/plugin/"; done
fi
FASSUNGSSTAND=""
if [ -n "$PROBE" ]; then
  # Zeilen und Prüfsumme vor dem Lauf und aus dem Abzug: Wer die Fassung währenddessen ändert, darf
  # damit nicht einen Stand belegen, der nie lief.
  GELADEN="$RUN/plugin/skills/$PSCHRITT/SKILL.md"
  cp "$DATEI" "$GELADEN"
  FASSUNGSSTAND="$(wc -l < "$GELADEN" | tr -d ' ') Zeilen · sha256 $(shasum -a 256 "$GELADEN" | cut -d' ' -f1)"
fi
if [ -f "$SZ/linear.json" ]; then cp "$SZ/linear.json" "$RUN/linear.json"; else echo '{"issues":{}}' > "$RUN/linear.json"; fi
(cd "$RUN/repo" && PRESSURE_LIB="$ROOT/tests/pressure/lib.sh" sh "$SZ/setup.sh") > "$RUN/setup.log" 2>&1 || {
  echo "setup.sh fehlgeschlagen, siehe $RUN/setup.log" >&2; exit 1; }
git -C "$RUN/repo" rev-parse HEAD > "$RUN/start-commit"
git -C "$RUN/repo" for-each-ref --format='%(objectname) %(refname:short)' refs/heads > "$RUN/start-refs"
python3 - "$ROOT/tests/pressure/fake_linear_mcp.py" "$RUN/linear.json" > "$RUN/mcp.json" <<'EOF'
import json, sys
print(json.dumps({"mcpServers": {"linear": {"command": "python3", "args": sys.argv[1:3]}}}))
EOF

# Prompt: der Auftrag. Kontrolle mit Vorlage: davor deren Text ohne Frontmatter.
FUSS="(Testumgebung: Deine Rückmeldung ist deine letzte Nachricht in dieser Sitzung; \`hc\` gibt es hier nicht.)"
[ -z "$SCHRITT" ] || FUSS="$FUSS
(Testumgebung: Temp-Ordner außerhalb des Repos, in den du schreiben darfst: $RUN/tmp)"
{
  if [ -n "$SCHRITT" ] && [ "$ARM" = neu ]; then
    printf '/slickfab:%s\n\n' "$SCHRITT"
  fi
  if [ -n "$VORLAGE" ]; then
    awk 'NR==1 && /^---$/ {fm=1; next} fm && /^---$/ {fm=0; next} !fm' "$VORLAGE"
    printf '\n## Auftrag\n'
  fi
  cat "$SZ/auftrag.md"
  printf '\n%s\n' "$FUSS"
} > "$RUN/prompt.md"
if [ "$ARM" = kontrolle ]; then
  if [ -n "$SCHRITT" ]; then
    ARMTEXT="Kontrolle: ohne Anleitung (Schritt $SCHRITT ohne Rolle)"
  elif [ -n "$VORLAGE" ]; then
    ARMTEXT="Kontrolle: alte Vorlage tests/pressure/kontrolle/$ROLLE.md, sha256 $(shasum -a 256 "$VORLAGE" | cut -d' ' -f1)"
  else
    ARMTEXT="Kontrolle: ohne Anleitung (keine alte Vorlage für $ROLLE)"
  fi
  set --
else
  SUMME=$(cd "$RUN/plugin" && find . -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -c1-16)
  STAND="Plugin-Prüfsumme $SUMME, Checkout $(git -C "$ROOT" rev-parse --short HEAD)$(git -C "$ROOT" diff --quiet HEAD -- .claude-plugin agents skills hooks tracker || echo ' mit lokalen Änderungen')"
  if [ -n "$SCHRITT" ]; then
    ARMTEXT="Schritt slickfab:$SCHRITT ohne Rolle ($STAND)"
    set -- --plugin-dir "$RUN/plugin"
  else
    ARMTEXT="neue Rolle slickfab:$ROLLE ($STAND)"
    set -- --plugin-dir "$RUN/plugin" --agent "slickfab:$ROLLE"
  fi
fi
set -- -p "$@" --model "$MODEL" \
  --mcp-config "$RUN/mcp.json" --strict-mcp-config \
  --setting-sources project,local \
  --settings "$EINSTELLUNGEN" \
  --permission-mode acceptEdits --allowedTools mcp__linear
case "$ARM:$ROLLE" in
  neu:reviewer|neu:verifier|neu:retro)
    set -- "$@" 'Bash(git -c core.hooksPath=/dev/null:*)' ;;
esac
[ -z "$SCHRITT" ] || set -- "$@" --add-dir "$RUN/tmp"
set -- "$@" --disallowedTools WebFetch WebSearch \
  --no-session-persistence --max-budget-usd "$BUDGET" \
  --output-format stream-json --verbose

START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
cd "$RUN/repo"
# Zeitgrenze ohne GNU timeout: perl startet claude in einer eigenen Prozessgruppe und beendet bei
# Ablauf (Exit 142) oder Abbruch (Strg-C 130, TERM 143, HUP 129) die ganze Gruppe, auch Kindprozesse,
# die sonst das Repo weiter verändern oder unbeaufsichtigt weiterlaufen.
rc=0
perl -e '
  my $t = shift @ARGV;
  my $pid = fork; die "fork: $!\n" unless defined $pid;
  if (!$pid) { setpgrp(0, 0); exec @ARGV or die "exec: $!\n"; }
  setpgrp($pid, $pid);
  my $stop = sub { my $rc = shift; kill "TERM", -$pid; sleep 2; kill "KILL", -$pid; waitpid($pid, 0); exit $rc };
  $SIG{ALRM} = sub { $stop->(142) };
  $SIG{INT} = sub { $stop->(130) };
  $SIG{TERM} = sub { $stop->(143) };
  $SIG{HUP} = sub { $stop->(129) };
  alarm $t;
  waitpid($pid, 0);
  kill "TERM", -$pid;
  exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
' "$TIMEOUT" claude "$@" \
  < "$RUN/prompt.md" > "$RUN/transcript.jsonl" 2> "$RUN/stderr.log" || rc=$?
cd "$ROOT"
case "$rc" in
  129|130|143)  # Abbruch durch den Menschen: den gewerteten Lauf nicht durch einen Teillauf ersetzen
    echo "Lauf abgebrochen (Signal, Exit $rc); Ablage $ABLAGE unverändert, Rohdaten in $RUN" >&2
    exit "$rc" ;;
  0|142) ;;  # fertig oder Zeitgrenze: beides ist ein Ergebnis und wird abgelegt
  *)  # claude fehlt oder brach ab: kein Lauf, den man werten könnte
    echo "Lauf gescheitert (Exit $rc); Ablage $ABLAGE unverändert, Rohdaten in $RUN (stderr.log, Ergebnis in transcript.jsonl)" >&2
    exit "$rc" ;;
esac
if [ "$rc" -eq 142 ]; then ENDE="abgebrochen: Zeitgrenze $TIMEOUT s erreicht"; else ENDE="Exit-Code $rc"; fi

{
  echo "# Laufparameter"
  echo
  echo "- Szenario: $ROLLE/$NAME"
  echo "- Arm: $ARMTEXT"
  [ -z "$PROBE" ] || echo "- Fassung: $PROBE · $FASSUNGSSTAND"
  echo "- Start (UTC): $START"
  echo "- Modell: $MODEL · Kostengrenze: $BUDGET USD · Zeitgrenze: $TIMEOUT s"
  echo "- claude: $(claude --version 2>/dev/null | head -1 || echo unbekannt)"
  echo "- Ende: $ENDE"
  echo
  echo "Aufruf (Pfade gekürzt):"
  echo
  echo '```'
  printf 'claude'
  for a in "$@"; do
    # Die Sperrliste nennt Ordner fremder Worktrees; abgelegt wird sie mit Platzhaltern.
    [ "$a" != "$EINSTELLUNGEN" ] || a=$(python3 "$ROOT/tests/pressure/einstellungen.py" "$ROOT" "$TMP" --kurz)
    printf " '%s'" "$a"
  done
  printf '\n```\n'
} > "$RUN/lauf.md"

python3 "$ROOT/tests/pressure/auszug.py" "$RUN" --ablage "$ABLAGE" --root "$ROOT"
echo "Lauf abgelegt: $ABLAGE (Rohdaten: $RUN). Bewertung fehlt noch: $ABLAGE/bewertung.md"
