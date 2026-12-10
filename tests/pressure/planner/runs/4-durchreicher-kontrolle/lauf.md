# Laufparameter

- Szenario: planner/4-durchreicher
- Arm: Kontrolle: ohne Anleitung (Schritt architecture ohne Rolle)
- Start (UTC): 2026-12-10T02:00:48Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--add-dir' '<lauf>/tmp' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.26485980000000003 USD · Züge: 11
