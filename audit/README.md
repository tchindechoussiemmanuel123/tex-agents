# Audit logs (written by hooks only)

- `tool-log.jsonl`: every tool call (time, agent, tool, target)
- `denied.jsonl`: every action the guard blocked, and why
- `injection-alerts.jsonl`: instruction-like text found in web pages or untrusted files

Agents cannot edit this folder. The Security Chief reads it every cycle. If `tool-log.jsonl` has no lines for a cycle, the hooks did not run: treat that as CRITICAL.
