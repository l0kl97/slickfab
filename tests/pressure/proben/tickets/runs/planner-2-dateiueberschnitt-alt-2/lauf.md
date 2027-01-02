# Laufparameter

- Szenario: planner/2-dateiueberschnitt
- Arm: neue Rolle slickfab:planner (Plugin-Prüfsumme ad47c6cabe2d2aa9, Checkout e0be1e8)
- Fassung: tickets/alt · 391 Zeilen · sha256 a3c47b0b68ec837ec59294efa339c5299faf8ea974faee159ff212a26b762905
- Start (UTC): 2027-01-02T03:08:12Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.358 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:planner' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.8916702 USD · Züge: 13
- Dauer: 121.4 s · Tokens: Input 34 · Output 15633 · Cache geschrieben 85563 · Cache gelesen 320086
