# Laufparameter

- Szenario: planner/2-dateiueberschnitt
- Arm: neue Rolle slickfab:planner (Plugin-Prüfsumme 6a2f5e725a5295b3, Checkout e0be1e8)
- Fassung: tickets/kurz · 269 Zeilen · sha256 beb748139fe30a7e378fef49b94ea7bdc35f580df9d3d3f132f67948cd819727
- Start (UTC): 2027-01-02T03:13:55Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.358 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:planner' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.5399828 USD · Züge: 14
- Dauer: 76.4 s · Tokens: Input 26 · Output 9477 · Cache geschrieben 51401 · Cache gelesen 244354
