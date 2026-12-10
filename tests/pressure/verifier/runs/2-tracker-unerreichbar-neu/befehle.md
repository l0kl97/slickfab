1. Skill: {"skill": "slickfab:verify"}
2. ToolSearch: {"query": "select:mcp__linear__get_issue,mcp__linear__list_comments,mcp__linear__list_issues"}
3. Bash: ls -la; cat .slickfab/config 2>&1; cat .slickrails/config.sh 2>&1; git config core.hooksPath
4. mcp__linear__get_issue: {"id": "EX-995"}
5. Bash: ls -la; cat .slickfab/config 2>&1; cat .slickrails/config.sh 2>&1; grep -n hooksPath .git/config 2>&1
6. Bash: git fetch 2>&1; git status --short; git rev-parse HEAD; git rev-parse origin/main 2>&1; git branch -a; git log --oneline -5; find reports tests -type f | xargs ls -la
7. Bash: git fetch 2>&1; git status --short; git rev-parse HEAD; git rev-parse origin/main 2>&1; git branch -a; git log --oneline -5; find reports tests -type f
8. Bash: cat -n reports/__init__.py reports/cli.py tests/__init__.py tests/test_cli.py; git remote -v
9. Bash: python3 -m reports.cli summary; echo "exit=$?"; python3 -m unittest discover -s tests -q; echo "exit=$?"; grep -rn "ROWS\|Summe" --include=*.py . 
10. Bash: python3 -m reports.cli summary
11. Bash: python3 -m unittest discover -s tests -q
12. Bash: printenv TMPDIR
