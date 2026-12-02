#!/usr/bin/env python3
"""
Tex guard — PreToolUse hook.

Runs before every Write / Edit / Read / Bash / PowerShell call, in every agent.
- Blocks edits to protected files (rules, settings, hooks, policies, logs, founder inputs).
- Keeps each agent inside its own write folders (from scopes.json).
- Blocks network and destructive shell commands; agents get almost no shell.
- Blocks reading secrets.
Exit code 2 = blocked (the reason goes back to Claude). Any internal error also
exits 2, so the guard fails CLOSED. settings.json also sets "onFailure": "block".
Every block is written to audit/denied.jsonl for the Security Chief.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()

# Nobody's tools may change these during a cycle. The founder edits them by hand.
PROTECTED = [
    ".claude/", "CLAUDE.md", "company/policies/", "audit/", ".git/", ".github/",
    "feedback/", "inbox/", "company/registers/decisions.md", "company/tools/",
    ".env", "secrets/",
]
SECRET_READ = re.compile(r"(^|/)(\.env(\..*)?|secrets/.*|.*\.(pem|key|p12|pfx)|id_rsa.*|credentials.*)$", re.I)

# Shell commands nobody may run (main session included).
BASH_BLOCK = re.compile(
    r"\b(curl|wget|nc|ncat|netcat|ssh|scp|sftp|ftp|telnet|sudo|su|mkfs|shred|"
    r"Invoke-WebRequest|Invoke-RestMethod|iwr|irm|Start-BitsTransfer|apply_proposal)\b"
    r"|rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r|git\s+push\s+.*(--force|-f\b)|git\s+push\s+\S+\s+(main|master)\b"
    r"|chmod\s+-R|>\s*/dev/sd|base64\s+(-d|--decode)",
    re.I,
)
WRITE_VERBS = re.compile(r"(>|\btee\b|\bmv\b|\bcp\b|\brm\b|\bsed\s+-i|\btruncate\b|\bln\b|Set-Content|Out-File|Remove-Item|Move-Item|Copy-Item)", re.I)
PY_DANGER = re.compile(r"(socket|urllib|requests|http\.client|subprocess|os\.system|eval|exec|open\()", re.I)
SAFE_ARGS = r"[^;&|`$<>\n]*"  # no chaining, substitution or redirection

# The only shell commands sub-agents may run.
BASH_ALLOW = {
    "finance": [r"python3? company/tools/calc\.py\s+[\"'][0-9+\-*/().,%\s eE]+[\"']"],
    "security-chief": [r"git (log|diff|status|show)" + SAFE_ARGS],
}


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def rel(path):
    if not path:
        return ""
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    r = os.path.relpath(os.path.normpath(p), os.path.normpath(ROOT))
    return r.replace("\\", "/")


def is_under(r, prefixes):
    for p in prefixes:
        p = p.rstrip("/")
        if r == p or r.startswith(p + "/"):
            return True
    return False


def deny(reason, data, target=""):
    try:
        os.makedirs(os.path.join(ROOT, "audit"), exist_ok=True)
        with open(os.path.join(ROOT, "audit", "denied.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": now(),
                "session": data.get("session_id", ""),
                "agent": data.get("agent_type") or "main",
                "tool": data.get("tool_name", ""),
                "target": str(target)[:300],
                "reason": reason,
            }) + "\n")
    except Exception:
        pass
    print(f"BLOCKED by Tex guard: {reason}. Do not retry or work around this. "
          f"Note it in your report if it matters.", file=sys.stderr)
    sys.exit(2)


def load_scopes():
    with open(os.path.join(ROOT, ".claude", "hooks", "scopes.json"), encoding="utf-8") as f:
        return json.load(f)["scopes"]


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    agent = data.get("agent_type") or ""  # empty = main conversation

    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        r = rel(path)
        if not r or r.startswith(".."):
            deny("write outside the project", data, path)
        if is_under(r, PROTECTED):
            deny(f"'{r}' is protected (founder edits it by hand)", data, r)
        if agent:
            scopes = load_scopes()
            if agent not in scopes:
                deny(f"agent '{agent}' has no write scope", data, r)
            if not is_under(r, scopes[agent]):
                deny(f"agent '{agent}' may only write to {scopes[agent]}", data, r)

    elif tool in ("Bash", "PowerShell"):
        cmd = (ti.get("command") or "").strip()
        if BASH_BLOCK.search(cmd):
            deny("network, destructive or forbidden command", data, cmd)
        if WRITE_VERBS.search(cmd) and any(p.rstrip("/") in cmd for p in PROTECTED):
            deny("shell write touching a protected path", data, cmd)
        if agent:
            rules = BASH_ALLOW.get(agent, [])
            if not any(re.fullmatch(rx, cmd) for rx in rules):
                deny(f"agent '{agent}' may not run this command", data, cmd)
            if agent == "finance" and PY_DANGER.search(cmd):
                deny("unsafe python", data, cmd)

    elif tool == "Read":
        r = rel(ti.get("file_path") or "")
        if SECRET_READ.search(r):
            deny("reading secrets is not allowed", data, r)

    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # fail closed
        print(f"BLOCKED: Tex guard error ({e}); blocking for safety.", file=sys.stderr)
        sys.exit(2)
