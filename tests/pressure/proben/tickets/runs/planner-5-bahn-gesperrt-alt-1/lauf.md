# Laufparameter

- Szenario: planner/5-bahn-gesperrt
- Arm: neue Rolle slickfab:planner (Plugin-Prüfsumme ad47c6cabe2d2aa9, Checkout e0be1e8)
- Fassung: tickets/alt · 391 Zeilen · sha256 a3c47b0b68ec837ec59294efa339c5299faf8ea974faee159ff212a26b762905
- Start (UTC): 2027-01-02T02:31:58Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.358 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:planner' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.6790544000000001 USD · Züge: 12
- Dauer: 89.0 s · Tokens: Input 26 · Output 11212 · Cache geschrieben 66678 · Cache gelesen 222512
