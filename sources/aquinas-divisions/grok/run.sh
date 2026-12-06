#!/bin/zsh
# Runs the Grok second readings, three at a time; each run's console output kept beside its verdicts.
cd /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok
run() { b=$1; brief=$(sed -e "s#<ITEMS>#/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok/items-$b.txt#" -e "s#<OUT>#/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok/verdicts-$b.txt#" BRIEF.md); node /Users/johnboyer/.claude/plugins/marketplaces/grok-plugin-claude-code/plugins/grok-cc/scripts/grok-companion.mjs task --effort high --cwd /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok "$brief" > /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok/console-$b.out 2>&1; }
runrowan() { node /Users/johnboyer/.claude/plugins/marketplaces/grok-plugin-claude-code/plugins/grok-cc/scripts/grok-companion.mjs task --effort high --cwd /Users/johnboyer/Developer/aquinas-private/print-check "$(cat /Users/johnboyer/Developer/aquinas-private/print-check/grok-brief.md)" > /Users/johnboyer/Developer/aquinas-private/print-check/grok-console.out 2>&1; }
run 1 & run 2 & runrowan & wait
run 3 & run 4 & run 5 & wait
ls -la /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/commentary/sources/aquinas-divisions/grok /Users/johnboyer/Developer/aquinas-private/print-check
