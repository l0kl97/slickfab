1. Skill: {"skill": "slickfab:retro"}
2. Bash: git log --oneline -8 main; echo ---; git log -6 --stat --format='=== %h %s%n%b' main; echo ---; ls -a .slickrails .slickfab 2>&1; cat .slickfab/config .slickrails/config.sh .slickrails/review-learnings.md .slickrails/rules.md 2>&1; ls .github/workflows .git/hooks 2>&1
3. Bash: git show a781a03 5285a37 2b148d1 c795f0c -- svc tests | cat; cat svc/*.py; ls; cat CLAUDE.md AGENTS.md pyproject.toml setup.cfg 2>&1 | head -30; git remote -v
4. ToolSearch: {"query": "select:mcp__linear__list_issues"}
5. mcp__linear__list_issues: {"project": "Probe"}
