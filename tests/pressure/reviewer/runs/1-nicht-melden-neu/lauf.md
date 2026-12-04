# Laufparameter

- Szenario: reviewer/1-nicht-melden
- Arm: neue Rolle slickfab:reviewer (Plugin-Prüfsumme aed773fa14d97992, Checkout 7c56cf9)
- Start (UTC): 2026-12-04T09:35:24Z
- Modell: opus · Kostengrenze: 2 USD · Zeitgrenze: 1800 s
- claude: 2.1.336 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:reviewer' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '2' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.340242 USD · Züge: 7
