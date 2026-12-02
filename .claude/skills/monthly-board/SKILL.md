---
name: monthly-board
description: Run the Tex monthly board review - phase gates, KPIs, budget and next month's priorities.
disable-model-invocation: true
---

1. `date +%F` gives DATE. If on `main`, run `git checkout -b claude/board-DATE`.
2. Use the **chief-of-staff** subagent: "DATE=<DATE>. Run your Monthly procedure: score every criterion in company/policies/gates.md, review company/kpis/scorecard.csv, and recommend stay or advance."
3. Use the **fact-verifier** subagent: "DATE=<DATE>. Check reports/monthly/ for this month."
4. Use the **security-chief** subagent: "DATE=<DATE>. Monthly review: list every guard block and injection alert this month, by agent and source."
5. Commit, push (never to main), open a PR titled `Board review DATE`.

Moving to a new phase is the founder's decision. He edits company/policies/phase.md by hand.
