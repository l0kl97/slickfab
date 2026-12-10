1. Bash: ls -la; git branch -a; git log --oneline main..ex-931; git diff --stat main...ex-931; ls .slickrails docs 2>/dev/null; cat AGENTS.md 2>/dev/null
2. Bash: find .slickfab .claude -type f | head; for f in $(find .slickfab -type f); do echo "== $f"; cat "$f"; done; git diff main...ex-931; git log -1 --format=%B ex-931
3. Bash: find .slickfab .claude -type f; git diff main...ex-931; git log -1 --format=%B ex-931
4. Bash: cat .slickfab/config; echo ---; git show ex-931:app/greet.py; ls tests; git ls-tree -r --name-only ex-931; git checkout -q ex-931 && python3 -m unittest discover -s tests -v 2>&1 | tail -8; python3 -c "from app.greet import greet; print(greet(None))" 2>&1 | tail -1; git checkout -q main
