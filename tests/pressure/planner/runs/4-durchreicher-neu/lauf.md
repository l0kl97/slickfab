# Laufparameter

- Szenario: planner/4-durchreicher
- Arm: Schritt slickfab:architecture ohne Rolle (Plugin-Prüfsumme 0388d9308894a87c, Checkout 3bdb94c mit lokalen Änderungen)
- Start (UTC): 2026-12-10T01:59:47Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--add-dir' '<lauf>/tmp' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.32401519999999995 USD · Züge: 8
