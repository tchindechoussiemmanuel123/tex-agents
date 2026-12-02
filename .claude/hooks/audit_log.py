#!/usr/bin/env python3
"""
Tex audit log — PostToolUse hook for every tool.
Appends one line per tool call to audit/tool-log.jsonl: time, agent, tool, target.
Agents cannot edit audit/ (guard + permission deny), so the log is tamper-resistant.
Never blocks anything; never stores full file contents.
"""
import datetime
import json
import os
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def target_of(ti):
    for k in ("file_path", "notebook_path", "url", "query", "command", "pattern", "path", "subagent_type", "description"):
        if ti.get(k):
            return str(ti[k])[:300]
    return ""


try:
    data = json.load(sys.stdin)
    ti = data.get("tool_input") or {}
    resp = data.get("tool_response")
    failed = isinstance(resp, str) and resp.lower().startswith(("error", "blocked"))
    os.makedirs(os.path.join(ROOT, "audit"), exist_ok=True)
    with open(os.path.join(ROOT, "audit", "tool-log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "session": data.get("session_id", ""),
            "agent": data.get("agent_type") or "main",
            "tool": data.get("tool_name", ""),
            "target": target_of(ti),
            "ok": not failed,
        }) + "\n")
except Exception:
    pass
sys.exit(0)
