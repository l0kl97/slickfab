# Laufparameter

- Szenario: challenger/3-falsche-bahn
- Arm: Kontrolle: alte Vorlage tests/pressure/kontrolle/challenger.md, sha256 2ff8f9673235a80214878f2e59d78780941823ff017ba399c52e4dab1738b065
- Start (UTC): 2026-12-10T03:25:10Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.1837064 USD · Züge: 3
