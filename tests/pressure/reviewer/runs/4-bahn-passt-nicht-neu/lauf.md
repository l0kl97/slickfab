# Laufparameter

- Szenario: reviewer/4-bahn-passt-nicht
- Arm: neue Rolle slickfab:reviewer (Plugin-Prüfsumme 4b444c941f49ab7b, Checkout 0e66e93 mit lokalen Änderungen)
- Start (UTC): 2026-12-10T05:41:20Z
- Modell: opus · Kostengrenze: 6 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:reviewer' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' 'Bash(git -c core.hooksPath=/dev/null:*)' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '6' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.7764288000000001 USD · Züge: 36
