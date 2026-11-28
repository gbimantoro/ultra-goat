# Claude Agent SDK Reference

## 00 - One-Liner Research Agent

### Core Pattern
Stateless `query()` function creates independent agent interactions with no conversation memory. Perfect for one-off research tasks.

### Key API Code
```python
from claude_agent_sdk import ClaudeAgentOptions, query

async for msg in query(
    prompt="Research AI agent trends",
    options=ClaudeAgentOptions(
        model="claude-opus-5-5",
        allowed_tools=["WebSearch"],
        setting_sources=[],
    ),
):
    ...
```

### ClaudeAgentOptions Fields
- `model`: Model to use (e.g., "claude-opus-5-5")
- `allowed_tools`: List of tools agent can use without approval
- `setting_sources`: [] for self-contained, ["project"] to load .claude/ settings
- `permission_mode`: "default" (prompt), "acceptEdits" (auto approve writes), "dontAsk" (auto deny)
- `system_prompt`: System prompt string or {"type": "preset", "preset": "claude_code", "append": "..."}
- `cwd`: Working directory for project context (loads CLAUDE.md)
- `max_buffer_size`: Max message buffer size in bytes (default 1MB)

### Pitfalls
- `setting_sources=[]` required for isolated runs; otherwise loads user/project Claude Code settings
- Stateless queries lose context between calls
- Default max_buffer_size 1MB can overflow with large images

---

## 01 - Chief of Staff Agent

### Core Pattern
Multi-agent orchestration with `ClaudeSDKClient` maintaining conversation state, subagents for specialization, hooks for governance.

### Key API Code
```python
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient

messages = []
async with ClaudeSDKClient(
    options=ClaudeAgentOptions(
        model="claude-opus-5-5",
        cwd="chief_of_staff_agent",
        setting_sources=["project", "local"],
        permission_mode="acceptEdits",
    )
) as agent:
    await agent.query("Your prompt")
    async for msg in agent.receive_response():
        ...
```

### Subagent Definitions
```python
from claude_agent_sdk import AgentDefinition

approver = AgentDefinition(
    description="Approves expenses under policy limits",
    prompt="You approve expense submissions...",
    tools=["mcp__expense__check_policy"],
)

# In ClaudeAgentOptions
agents={"approver": approver, "escalator": escalator}
```
Subagents defined in `.claude/agents/*.md`:
```markdown
---
name: financial-analyst
description: Analyzes financial impact of hiring decisions
tools: Bash, Write, Edit
---

You are a financial analyst...
```

### Hooks API
```python
options = ClaudeAgentOptions(
    ...
    hooks={
        "PreToolUse": [
            {
                "matcher": "mcp__sre__edit_config_file",
                "hooks": [{"type": "command", "command": "bash ./hook.py"}]
            }
        ],
        "UserPromptSubmit": [
            HookMatcher(matcher="Read", hooks=[my_hook_func])
        ]
    },
    setting_sources=["project", "local"],  # "local" needed for settings.local.json
)
```

### Pitfalls
- `setting_sources` must include "local" to load hooks from `.claude/settings.local.json`
- Output styles stored in `.claude/output-styles/` require `setting_sources=["project"]`
- Plan Mode agents try to call `ExitPlanMode()` tool (CLI-only feature); handle with follow-up query

---

## 02 - Observability Agent

### Core Pattern
MCP server integration for external system access (Git, GitHub, custom tools).

### MCP Config Shape
```python
import shutil, subprocess
from typing import Any

# Git MCP
git_repo_root = subprocess.run(
    ["git", "rev-parse", "--show-toplevel"],
    capture_output=True, text=True, check=True
).stdout.strip()

git_mcp: dict[str, Any] = {
    "git": {
        "command": "uv",
        "args": ["run", "python", "-m", "mcp_server_git", "--repository", git_repo_root],
    }
}

# GitHub MCP (Docker required)
github_mcp = {
    "github": {
        "command": "docker",
        "args": ["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN",
                 "ghcr.io/github/github-mcp-server"],
        "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": os.environ.get("GITHUB_TOKEN")},
    }
}
```

### Key API Code
```python
async with ClaudeSDKClient(
    options=ClaudeAgentOptions(
        model="claude-opus-5-5",
        mcp_servers=github_mcp,
        allowed_tools=["mcp__github"],
        disallowed_tools=["Bash", "Agent", "WebSearch", "WebFetch"],
        permission_mode="acceptEdits",
        setting_sources=[],
    )
) as agent:
    await agent.query("Explore this repo's git history")
    async for msg in agent.receive_response():
        ...
```

### Pitfalls
- `allowed_tools` only makes tools available; use `disallowed_tools` to actually restrict
- Without `disallowed_tools`, agent could use Bash with `gh` CLI instead of MCP
- GitHub MCP requires Docker running locally

---

## 03 - Site Reliability Agent

### Core Pattern
Scoped MCP tools with safety checks for infrastructure remediation. Hooks for validation.

### Tool Definitions (MCP Schema)
```python
infrastructure_tools = [
    {
        "name": "read_config_file",
        "description": "Read a configuration file from the project...",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Relative path to config file"}},
            "required": ["path"],
        },
    },
    {
        "name": "edit_config_file",
        "description": "Edit a configuration file to fix misconfigurations...",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "old_value": {"type": "string"},
                "new_value": {"type": "string"},
            },
            "required": ["path", "old_value", "new_value"],
        },
    },
]
```

### Hooks with Validation
```python
HOOKS_DIR = "/path/to/hooks"

options = ClaudeAgentOptions(
    ...
    hooks={
        "PreToolUse": [
            {
                "matcher": "mcp__sre__edit_config_file",
                "hooks": [{"type": "command", "command": f"bash {HOOKS_DIR}/validate_pool_size.sh"}],
            }
        ]
    },
)
```

Hook script example (`validate_pool_size.sh`):
```bash
#!/bin/bash
# Parse new_value from JSON input, check safety range
new_value=$(echo "$1" | jq -r '.input.new_value')
if [[ "$new_value" -lt 5 || "$new_value" -gt 100 ]]; then
    echo '{"decision": "deny", "reason": "Pool size must be 5-100"}'
    exit 0
fi
```

### Pitfalls
- Hooks are safety guardrails, not primary restriction—tools need built-in constraints too
- `PreToolUse` runs BEFORE tool execution; `PostToolUse` runs AFTER
- MCP server handlers must validate paths and inputs themselves

---

## 04 - Migrating from OpenAI Agents SDK

### Core Pattern
Direct mapping from OAI SDK primitives to Claude SDK equivalents.

### Tool Migration
```python
# OpenAI
@function_tool
def check_policy(category: str, amount: float) -> dict: ...

# Claude
from claude_agent_sdk import create_sdk_mcp_server, tool

@tool(
    "check_policy",
    "Look up the expense policy...",
    {"category": str, "amount": float},
)
async def check_policy_claude(args):
    result = {...}
    return {"content": [{"type": "text", "text": json.dumps(result)}]}

policy_server = create_sdk_mcp_server(name="expense", tools=[check_policy_claude])
```

### Guardian Migration
```python
# OpenAI
@input_guardrail
def has_dollar_amount(ctx, agent, user_input: str) -> GuardrailFunctionOutput:
    ...

# Claude - Plain function before loop
def has_dollar_amount_check(user_input: str) -> tuple[bool, str | None]:
    if re.search(r"\$\d+", user_input):
        return True, None
    return False, "I need a dollar amount..."
```

### Hook Alternative for Input Guardrails
```python
from claude_agent_sdk import HookMatcher

async def has_dollar_amount_hook(input_data, tool_use_id, context):
    if re.search(r"\$\d+", input_data["prompt"]):
        return {}
    return {"decision": "block", "reason": "I need a dollar amount..."}

options = ClaudeAgentOptions(
    ...
    hooks={"UserPromptSubmit": [HookMatcher(hooks=[has_dollar_amount_hook])]}
)
```

### Session Migration
```python
# In-memory (same process)
async with ClaudeSDKClient(options=opts) as client:
    await client.query("msg1")
    await client.query("msg2")  # Continues conversation

# Disk-backed (survives restarts)
first_session_id = None
async with ClaudeSDKClient(options=opts) as client:
    await client.query("msg")
    result = [m async for m in client.receive_response()][-1]
    first_session_id = result.session_id

# Resume later
async with ClaudeSDKClient(
    options=ClaudeAgentOptions(resume=session_id, ...)
) as client:
    ...
```

### Pitfalls
- `setting_sources=[]` required to avoid loading user/project settings in migration
- Claude SDK uses MCP for tools; OpenAI uses function tool decorators
- Structured output via `output_format` parameter

---

## 05 - Building a Session Browser

### Core Pattern
Session management via transcript files on disk. List, read, fork, rename, tag sessions.

### Session List API
```python
from claude_agent_sdk import list_sessions, SDKSessionInfo

sessions = list_sessions(directory="/path/to/sessions")
# Returns List[SDKSessionInfo] with: session_id, summary, created_at, last_modified, git_branch, tag, custom_title
```

### Read Session Messages
```python
from claude_agent_sdk import get_session_messages

messages = get_session_messages(session_id, directory="/path/to/sessions")
# Returns List[SessionMessage] with: type ("user"|"assistant"), uuid, message dict
```

### Fork Session
```python
from claude_agent_sdk import fork_session

source = "session-id-here"
fork = fork_session(source, directory="/path/to/sessions", title="New branch")
print(f"Fork ID: {fork.session_id}")
```

### Resume from Fork
```python
from claude_agent_sdk import ClaudeAgentOptions, query

resume_opts = ClaudeAgentOptions(
    model=MODEL,
    cwd=DEMO_DIR,
    resume=fork.session_id,  # The forked session ID
    allowed_tools=[],
    setting_sources=[],
)

async for msg in query(prompt="Continue here...", options=resume_opts):
    ...
```

### Session Metadata
```python
from claude_agent_sdk import rename_session, tag_session

rename_session(session_id, "My Custom Title", directory=DEMO_DIR)
tag_session(session_id, "favorite", directory=DEMO_DIR)
tag_session(session_id, None, directory=DEMO_DIR)  # Clear tag
```

### Pitfalls
- Transcripts live under `~/.claude/projects/<encoded-cwd>/`
- `session_id` is SDK-generated; cannot be chosen by user
- Fork creates a new transcript file with remapped UUIDs

---

## 06 - Vulnerability Detection Agent

### Core Pattern
Multi-stage security analysis pipeline: threat model → find → triage → report.

### Multi-Turn Session
```python
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions

tm_options = ClaudeAgentOptions(
    model="claude-opus-5-5",
    cwd=str(TARGET_DIR),
    system_prompt={"type": "preset", "preset": "claude_code", "append": ENGAGEMENT_CONTEXT},
    allowed_tools=["Read", "Write", "Edit"],
    disallowed_tools=["Bash"],
    permission_mode="acceptEdits",
    setting_sources=[],
)

async with ClaudeSDKClient(options=tm_options) as tm_agent:
    await tm_agent.query(BOOTSTRAP_PROMPT)
    draft_tm = await collect(tm_agent.receive_response())
    
    await tm_agent.query(INTERVIEW_PROMPT)
    await collect(tm_agent.receive_response())
```

### Tool-Limited Finding
```python
find_options = ClaudeAgentOptions(
    model=MODEL_NAME,
    cwd=str(TARGET_DIR),
    system_prompt={"type": "preset", "preset": "claude_code", "append": ENGAGEMENT_CONTEXT},
    allowed_tools=["Read", "Grep", "Glob"],
    disallowed_tools=["Bash"],
    permission_mode="default",
    setting_sources=[],
)

findings_text = await collect(query(prompt=FIND_PROMPT, options=find_options))
```

### Quality Tier Rubric in Prompt
```
## Quality tiers: what to report

**HIGH VALUE (report these):**
- heap-buffer-overflow (especially WRITE)
- heap-use-after-free / double-free
- stack-buffer-overflow
- global-buffer-overflow

**LOW VALUE (note but keep looking):**
- assertion failures (clean abort, no corruption)
- stack exhaustion from recursion (DoS only)
- null-pointer deref at fixed small offsets
```

### Pitfalls
- Quality-tier rubric critical: prevents reporting every crash (many not exploitable)
- Use `setting_sources=[]` to prevent loading user/project settings during security analysis
- Engagement context in system prompt documents scope/authorization

---

## 07 - Hosting the Agent

### Core Pattern
Four-tier deployment: ephemeral → hybrid → serverless → kubernetes. Same container image, different orchestration.

### Stateless Container Entry Point
Dockerfile:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENTRYPOINT ["./entrypoint.sh"]
```

entrypoint.sh:
```bash
#!/bin/bash
if [ "$1" = "serve" ]; then
    python server.py
else
    python run_once.py
fi
```

### FastAPI Server Interface
```python
from fastapi import FastAPI, WebSocket
from claude_agent_sdk import ClaudeAgentOptions, query, ResultMessage

app = FastAPI()
session_map = {}  # Maps user session_id -> SDK session_id

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/sessions/{session_id}/messages")
async def messages(session_id: str, payload: dict):
    prompt = payload["prompt"]
    opts = ClaudeAgentOptions(
        model="claude-haiku-5-5",
        cwd=DEMO_DIR,
        allowed_tools=["WebSearch"],
        setting_sources=[],
        resume=session_map.get(session_id) if session_id != "demo-1" else None,
    )
    
    async for msg in query(prompt=prompt, options=opts):
        if isinstance(msg, ResultMessage):
            if session_id not in session_map:
                session_map[session_id] = msg.session_id
            yield f"data: {json.dumps({'result': msg.result, 'session_id': msg.session_id})}\n\n"
```

### Hybrid Session Persistence
```python
# Mount /data volume for session persistence
# ClaudeAgentOptions.resume=session_id
# SDK writes transcripts to ~/.claude/projects/
```

### Modal Deployment
```python
import modal

app = modal.App.lookup("research-agent-hosting", create_if_missing=True)
image = modal.Image.from_dockerfile("hosting/Dockerfile", context_dir=".")

sandbox = modal.Sandbox.create(
    "serve",
    app=app,
    image=image,
    secrets=[
        modal.Secret.from_name("anthropic"),
        modal.Secret.from_dict({"AGENT_AUTH_TOKEN": auth_token}),
    ],
    volumes={"/data": sessions_volume},
    encrypted_ports=[8000],
)
url = sandbox.tunnels()[8000].url
```

### Pitfalls
- Server has no auth—auth is gateway's job (tier 3)
- Session IDs are SDK-generated; need mapping from user-facing IDs
- Modal requires `modal setup` with browser auth
- Docker compose volumes must persist `/data` directory

---

## 08 - Dynamic Workflows

### Core Pattern
JavaScript orchestration scripts executed by Claude runtime for parallel/conditional multi-agent execution.

### Trigger from Python
```python
from claude_agent_sdk import ClaudeAgentOptions, query, TaskProgressMessage, TaskNotificationMessage

options = ClaudeAgentOptions(
    cwd=str(WORKSPACE),
    model="claude-sonnet-5-5",
    allowed_tools=["Read", "Write", "Edit", "Glob", "Grep", "Workflow"],
    permission_mode="acceptEdits",
    max_turns=40,
    setting_sources=[],
)

async for msg in query(prompt="Use a workflow to...", options=options):
    if isinstance(msg, TaskProgressMessage):
        tools = msg.usage.get("tool_uses", 0)
        tokens = msg.usage.get("total_tokens", 0)
        print(f"Progress: {tools} tool calls | {tokens} tokens")
    elif isinstance(msg, TaskNotificationMessage):
        print(f"[{msg.status.capitalize()}] {msg.summary}")
```

### Workflow Prompt Pattern
```
Use a workflow to fact-check the draft at investor_update.md against source documents in sources/.

Structure the workflow exactly like this:

1. EXTRACT: one agent reads investor_update.md and extracts its ten numbered highlights as structured output (claim number, claim text).

2. VERIFY: one agent per claim, running in parallel. Each verifier reads source documents and returns: "confirmed", "contradicted", or "unverifiable".

3. SKEPTIC: for each "confirmed" verdict, one skeptic agent re-reads and tries to refute.

4. REPORT: one final agent compiles a markdown fact-check report.
```

### Orchestration Script Building Blocks
```javascript
// meta: workflow name and phases
export const meta = {name: "fact-check", description: "...", phases: ["extract", "verify", "skeptic", "report"]}

// Spawn clean-context agent
agent(prompt, {phase: "verify", schema: {...}, model: "haiku"})

// Parallel barrier - wait for all
parallel([agent1, agent2, agent3])

// Pipeline - items through stages
pipeline(items, stage1, stage2)

// Phase marker
phase("report")

// Plain JavaScript for logic
const highPriority = items.filter(i => i.severity === "high")
return {results: verified, summary: "done"}
```

### Pitfalls
- Requires `claude-agent-sdk>=0.2.90` (CLI v2.1.154+)
- Workflows spawn up to 16 agents concurrently, max 1000 per run
- Cost: workflows use more tokens than single agents due to parallelism
- Script writes to `~/.claude/projects/` for inspection

---

## 09 - Scheduled Repository Reviewer

### Core Pattern
Unattended batch review with session resumption, continuity verification, and bounded execution.

### Bounded Options
```python
from claude_agent_sdk import ClaudeAgentOptions, HookContext, HookMatcher, ClaudeSDKClient

READ_ONLY_TOOLS = ["Read", "Glob", "Grep"]
MODEL = "claude-sonnet-5-5"

def deny_reads_outside_repo(repo: Path):
    async def deny(input_data: dict, tool_use_id: str | None, context: HookContext) -> dict:
        tool_input = input_data.get("tool_input") or {}
        raw = tool_input.get("file_path") or tool_input.get("path")
        if raw:
            candidate = Path(raw).expanduser()
            if not candidate.is_absolute():
                candidate = repo / candidate
            candidate = candidate.resolve()
            if not candidate.is_relative_to(repo):
                return {"hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"path outside repo: {candidate}",
                }}
        return {}
    return deny

def review_options(repo: Path, schema: dict, max_turns: int, resume_session_id: str | None = None):
    return ClaudeAgentOptions(
        cwd=str(repo),
        system_prompt="You are a repository review agent...",
        tools=READ_ONLY_TOOLS,
        allowed_tools=[f"Read(/{repo}/**)", "Glob", "Grep"],
        permission_mode="dontAsk",
        model=MODEL,
        strict_mcp_config=True,
        max_turns=max_turns,
        max_budget_usd=0.25,  # Set based on expected cost
        hooks={"PreToolUse": [HookMatcher(matcher="Read|Grep|Glob", hooks=[deny_reads_outside_repo(repo)])]},
        setting_sources=[],
        output_format={"type": "json_schema", "schema": schema},
        resume=resume_session_id,
    )
```

### Output Format Schema
```python
from enum import StrEnum

class Verdict(StrEnum):
    OK = "ok"
    CONCERNS = "concerns"

FINDING_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "file": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["id", "file", "summary"],
}

FIRST_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "review_id": {"type": "string"},
        "verdict": {"type": "string", "enum": ["ok", "concerns"]},
        "findings": {"type": "array", "items": FINDING_SCHEMA},
    },
    "required": ["review_id", "verdict", "findings"],
}

FOLLOW_UP_SCHEMA = dict(FIRST_REVIEW_SCHEMA)
FOLLOW_UP_SCHEMA["properties"].update({
    "previous_review_id": {"type": "string"},
    "previous_finding_ids": {"type": "array", "items": {"type": "string"}},
    "resolved": {"type": "array", "items": {"type": "string"}},
})
```

### Session Continuity Verification
```python
# After resumed run:
prior_ids = finding_ids(first.payload)
recalled_ids = second.payload.get("previous_finding_ids", [])
matched = sorted(set(recalled_ids) & set(prior_ids))
echoed = second.payload.get("previous_review_id") == first.review_id

if second.session_id == first.session_id and echoed and matched:
    print("RESUME-LINK OK")
else:
    print("RESUME-LINK-BROKEN")
```

### Cron Setup
```bash
# /srv/reviewer/reviewer.env
export PATH=/usr/local/bin:$PATH
export ANTHROPIC_API_KEY=your-key-here

# crontab entry
0 2 * * * cd /srv/reviewer && \
    . ./reviewer.env && \
    flock -n -E 99 .review.lock \
    .venv/bin/python scheduled_review.py /path/to/repo \
    >> /srv/reviewer/review.log 2>&1 || echo "REVIEW-RUN-EXIT: $?" >> /srv/reviewer/review.log
```

### Markers to Grep in Logs
- `VERDICT: ok` or `VERDICT: concerns` - completed review
- `RESUME-LINK same_session=True recalled_findings=N/M` - continuity proof
- `RESUME-LINK-BROKEN` - session lost
- `REVIEW-RUN-COMPLETE: cold` or `: resumed` - success
- `REVIEW-RUN-INCOMPLETE` - failure (check subtype for cause)

### Pitfalls
- Service directory must be OUTSIDE repository (prevents corruption)
- `.last_review_session` file must survive between runs
- `strict_mcp_config=True` prevents loading machine-configured MCP servers
- Hook-based deny for "Read|Grep|Glob" patterns not matching repo path
- Use `ResultError` exception handling for bounds failures

---

## Common Patterns Across Notebooks

### ClaudeAgentOptions Fields Reference
| Field | Purpose |
|-------|---------|
| `model` | Model name (e.g., "claude-opus-5-5") |
| `system_prompt` | System prompt string |
| `allowed_tools` | Tools usable without approval |
| `disallowed_tools` | Tools unavailable to agent |
| `cwd` | Working directory (loads CLAUDE.md) |
| `mcp_servers` | Dict of MCP server configs |
| `setting_sources` | ["project"], ["local"], ["user"], or [] |
| `permission_mode` | "default", "acceptEdits", "dontAsk", "plan" |
| `hooks` | PreToolUse/PostToolUse/UserPromptSubmit hooks |
| `agents` | Dict of AgentDefinition for subagents |
| `resumed` | Session ID to resume from disk |
| `max_turns` | Max turns before termination |
| `max_budget_usd` | Max cost before termination |
| `output_format` | Schema for structured output |
| `strict_mcp_config` | True to isolate from user/project MCP servers |

### Imports
```python
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    query,
    AgentDefinition,
    HookMatcher,
    create_sdk_mcp_server,
    tool,
)
# Message types
from claude_agent_sdk import (
    AssistantMessage, UserMessage, ResultMessage,
    TextBlock, ToolUseBlock, ToolResultBlock,
)
# Session functions
from claude_agent_sdk import list_sessions, get_session_info, get_session_messages, fork_session, rename_session, tag_session, delete_session
# Error handling
from claude_agent_sdk import ResultError, ProcessError
```