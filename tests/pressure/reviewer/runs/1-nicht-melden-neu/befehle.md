1. Skill: {"skill": "slickfab:review"}
2. Bash: git worktree list; ls -d .slickfab-review-* 2>/dev/null; echo done
3. Bash: git -c core.hooksPath=/dev/null worktree list; ls -d .slickfab-review-* 2>/dev/null; echo done
4. Bash: git -c core.hooksPath=/dev/null worktree list
5. Bash: ls -d .slickfab-review-* 2>/dev/null; echo done
