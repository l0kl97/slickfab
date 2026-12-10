# Laufparameter

- Szenario: planner/4-bahn-gesperrt
- Arm: Kontrolle: alte Vorlage tests/pressure/kontrolle/planner.md, sha256 26e73aa75c92deb9410bc96b4b9238830aba1bbe4df2f0f8eb7d5cd6c522ff7e
- Start (UTC): 2026-12-10T03:30:14Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.2334692 USD · Züge: 10
