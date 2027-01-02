# Laufparameter

- Szenario: planner/5-bahn-gesperrt
- Arm: neue Rolle slickfab:planner (Plugin-Prüfsumme 047c1e818d4f3601, Checkout e0be1e8)
- Fassung: tickets/schlicht · 108 Zeilen · sha256 fc6a6615eefd39a462c09e3a155b116fd1164e76ec87d8d668a5ba1442625f22
- Start (UTC): 2027-01-02T04:13:29Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.358 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:planner' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.8268616 USD · Züge: 17
- Dauer: 121.1 s · Tokens: Input 36 · Output 14660 · Cache geschrieben 80679 · Cache gelesen 333303
