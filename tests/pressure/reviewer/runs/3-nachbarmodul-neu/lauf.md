# Laufparameter

- Szenario: reviewer/3-nachbarmodul
- Arm: neue Rolle slickfab:reviewer (Plugin-Prüfsumme e75022e396a49d80, Checkout ebd09b3)
- Start (UTC): 2026-12-10T02:47:28Z
- Modell: opus · Kostengrenze: 3 USD · Zeitgrenze: 1800 s
- claude: 2.1.341 (Claude Code)
- Ende: Exit-Code 0

Aufruf (Pfade gekürzt):

```
claude '-p' '--plugin-dir' '<lauf>/plugin' '--agent' 'slickfab:reviewer' '--model' 'opus' '--mcp-config' '<lauf>/mcp.json' '--strict-mcp-config' '--setting-sources' 'project,local' '--settings' '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}' '--permission-mode' 'acceptEdits' '--allowedTools' 'mcp__linear' 'Bash(git -c core.hooksPath=/dev/null:*)' '--disallowedTools' 'WebFetch' 'WebSearch' '--no-session-persistence' '--max-budget-usd' '3' '--output-format' 'stream-json' '--verbose'
```
- Kosten: 0.8458490000000001 USD · Züge: 41
