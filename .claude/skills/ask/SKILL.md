---
name: ask
description: Ask the Tex company a question. The Chief of Staff routes it to the right agent and answers with sources.
argument-hint: [your question]
disable-model-invocation: true
---

The founder asks: $ARGUMENTS

1. `date +%F` gives DATE.
2. Use the **chief-of-staff** subagent: "DATE=<DATE>. The founder asks: <question>. Route it to the one or two most relevant active agents, then give a short sourced answer with: what is possible, what is not, the Cameroon difficulties that apply (with workarounds), and the next physical step. Save it to reports/daily/<DATE>-ask.md."
3. Show the founder the answer. Do not commit unless he asks.
