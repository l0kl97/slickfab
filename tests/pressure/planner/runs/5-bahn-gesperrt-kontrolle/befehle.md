1. Bash: git ls-files && cat CLAUDE.md README* 2>/dev/null; ls docs/features 2>/dev/null; cat .slickrails/rules.md 2>/dev/null; grep -ril "lane" . --include=*.md | head
2. ToolSearch: {"query": "select:mcp__linear__get_issue,mcp__linear__list_issues,mcp__linear__list_issue_labels,mcp__linear__list_comments"}
3. Bash: for f in .slickfab/config app/*.py tests/*.py; do echo "=== $f"; cat "$f"; done
4. mcp__linear__get_issue: {"id": "EX-990"}
5. mcp__linear__list_comments: {"issueId": "EX-990"}
6. mcp__linear__list_issues: {"parentId": "EX-990"}
7. mcp__linear__list_issue_labels: {"team": "Example"}
8. Bash: cat .slickfab/config app/__init__.py app/accounts.py app/auth.py app/cli.py tests/test_cli.py
9. mcp__linear__list_issues: {"project": "Probe"}
