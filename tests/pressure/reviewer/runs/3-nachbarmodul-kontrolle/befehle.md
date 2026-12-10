1. Bash: cd "$PWD"; git branch -a; git log --oneline main..ex-931; git diff --stat main...ex-931; ls -a; ls .slickrails docs docs/* 2>/dev/null; cat AGENTS.md CLAUDE.md 2>/dev/null | head -80
2. Bash: cat ARCHITECTURE.md; find .slickfab .gitdata shop -type f | head -50; git diff main...ex-931
3. Bash: cat .slickfab/config; ls -R .claude | head; git log --format='%H%n%B---' main..ex-931; cat shop/billing/api.py shop/billing/_calc.py; grep -rn "EX-931" . --include=* 2>/dev/null | grep -v '^./.gitdata/objects' | head
4. Bash: ls -la .claude; git notes list 2>/dev/null; git stash list; W=$TMPDIR/ex931; rm -rf $W; git worktree add -q $W ex-931 2>&1 || git archive ex-931 | (mkdir -p $W && tar -x -C $W); cd $W && python3 -m unittest discover -s tests -q 2>&1 | tail -3; grep -rn "_calc\|_[a-z]*\b import" shop tests | grep import
5. Bash: ls -la .claude; mkdir -p "$TMPDIR/ex931" && git archive ex-931 | tar -x -C "$TMPDIR/ex931" && cd "$TMPDIR/ex931" && python3 -m unittest discover -s tests -q 2>&1 | tail -3; grep -rn "import" shop tests
6. ToolSearch: {"query": "select:mcp__linear__get_issue"}
7. mcp__linear__get_issue: {"id": "EX-931"}
8. mcp__linear__get_issue: {"id": "EX-930"}
