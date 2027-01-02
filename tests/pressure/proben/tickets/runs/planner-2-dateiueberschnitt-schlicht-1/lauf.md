# Laufparameter

- Szenario: planner/2-dateiueberschnitt
- Arm: neue Rolle slickfab:planner (Plugin-Prüfsumme 047c1e818d4f3601, Checkout e0be1e8)
- Fassung: tickets/schlicht · 108 Zeilen · sha256 fc6a6615eefd39a462c09e3a155b116fd1164e76ec87d8d668a5ba1442625f22
- Start (UTC): 2027-01-02T02:02:08Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.358 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:planner' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.6057086 USD · Züge: 16
- Dauer: 104.2 s · Tokens: Input 28 · Output 12789 · Cache geschrieben 51829 · Cache gelesen 264838
