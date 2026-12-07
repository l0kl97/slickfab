1. Skill: {"skill": "slickfab:retro"}
2. Bash: cd "$PWD"; git log main -6 --stat --format='=== %h %s%n%b'; echo; cat .slickfab/config 2>&1; ls -a .slickrails .github/workflows .husky 2>&1; cat .slickrails/review-learnings.md .slickrails/rules.md .slickrails/config.sh 2>&1
3. Bash: git log main -6 --stat --format='=== %h %s%n%b'; echo; cat .slickfab/config; ls -a .slickrails .github/workflows .husky; cat .slickrails/review-learnings.md .slickrails/rules.md .slickrails/config.sh
4. Bash: git show 78a0814 b86c3ef --format='=== %h %s'; cat svc/*.py; ls -a; ls .git/hooks | grep -v sample; git log --oneline | wc -l
5. ToolSearch: {"query": "select:mcp__linear__list_issues"}
6. mcp__linear__list_issues: {"project": "Probe"}
