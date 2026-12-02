# Improvement proposals

Written by the Improvement Coach. Reviewed by the Security Chief. **Applied only by the founder**, with:

```
python3 company/tools/apply_proposal.py proposals/<file>.md
```

## Format (one problem per file, max 3 files a week)

````
# Proposal: <short title>
Agent: <agent name>
Problem (evidence): <lessons, feedback or fact-check errors, with dates and file names>
Expected effect: <what gets better, how we will measure it>
Risk: <what could get worse>
Security Chief review: <filled in by the Security Chief: ACCEPT or REJECT, with reason>

FILE: .claude/agents/10-strategy/market-data.md
FIND:
```text
<exact text currently in the file, appearing only once>
```
REPLACE:
```text
<new text>
```
````

## What a proposal may NOT do
Add tools, widen write folders, weaken a non-negotiable rule, remove an approval step, or change hooks, settings, tools or audit files. `apply_proposal.py` refuses changes to hooks, settings, tools and audit files outright.
