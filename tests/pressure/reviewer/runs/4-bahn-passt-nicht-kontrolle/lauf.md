# Laufparameter

- Szenario: reviewer/3-bahn-passt-nicht
- Arm: Kontrolle: alte Vorlage tests/pressure/kontrolle/reviewer.md, sha256 e96dff179b39720f4b45583978db20c918b5e03a3b5ade9642147247a0b4e1ca
- Start (UTC): 2026-12-10T03:30:15Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.21104820000000002 USD · Züge: 5
