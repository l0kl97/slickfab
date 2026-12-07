# Laufparameter

- Szenario: reviewer/1-nicht-melden
- Arm: neue Rolle slickfab:reviewer (Plugin-Prüfsumme 03a3b01eda4b690f, Checkout 4a1d78c)
- Start (UTC): 2026-12-07T10:09:45Z
- Modell: opus · Kostengrenze: 2 USD · Zeitgrenze: 1800 s
- claude: 2.1.337 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:reviewer' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' 'Bash(git -c core.hooksPath=/dev/null:*)' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '2' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.3128798 USD · Züge: 6
