# Managed Agents Reference Guide

## CMA_cap_session_spend

**Core Pattern**: Enforce spend caps on sessions with `budget` parameter on `sessions.create`. Cap counts model token cost at public list prices; `budget_reached` stop pauses session intact.

**Key API Code**:
```python
session = client.beta.sessions.create(
    agent=analyst.id,
    environment_id=env.id,
    budget={"type": "limit", "max_list_cost": {"currency": "USD", "amount": "1000"}},
    betas=BETAS,
)
# Budget amount is integer string in minor units: "1000" = $10.00
```

**Pitfalls**: Budget attach-only at creation; removal with `budget=None` is permanent. Cap can land slightly past max due to request timing.

**Minimal Snippet**:
```python
# Set $5 cap on session
session = client.beta.sessions.create(..., budget={"type": "limit", "max_list_cost": {"currency": "USD", "amount": "500"}})
```

---

## CMA_consult_an_advisor

**Core Pattern**: Add `{"type": "advisor", "model": MODEL}` entry in `multiagent.agents` roster. Platform surfaces as `advisor` tool; model calls it mid-turn for escalation.

**Key API Code**:
```python
agent = client.beta.agents.create(
    name="api_designer",
    model={"id": WORKER_MODEL},
    system="Consult the advisor tool before committing to irreversible decisions.",
    tools=[{"type": "agent_toolset_20260401"}],
    multiagent={
        "type": "coordinator",
        "agents": [
            {"type": "advisor", "model": ADVISOR_MODEL},
        ],
    },
    betas=BETAS,
)
```

**Pitfalls**: At most one advisor per roster. Pairing must be allowed by platform. Advisor output can be redacted by policy.

**Minimal Snippet**:
```python
multiagent={"type": "coordinator", "agents": [{"type": "advisor", "model": "claude-opus-5-5"}]}
```

---

## CMA_coordinate_specialist_team

**Core Pattern**: Coordinator agent with `multiagent.coordinator` type delegates to specialist subagents. Each has scoped tools/system prompt. Use `send_to_parent` to return data.

**Key API Code**:
```python
coordinator = client.beta.agents.create(
    name="Proposal Writer",
    model=MODEL,
    system="Sequence researcher → picker → modeler → advisor → write.",
    tools=[{"type": "agent_toolset_20260401"}],
    multiagent={
        "type": "coordinator",
        "agents": [prospect_researcher, case_study_picker, pricing_modeler, {"type": "advisor", "model": ADVISOR_MODEL}],
    },
    betas=BETAS,
)
```

**Pitfalls**: Tool scoping critical—prevents modeler from web access, keeps coordinator from case studies. Roster pinned at coordinator creation.

**Minimal Snippet**:
```python
multiagent={
    "type": "coordinator",
    "agents": [
        specialist_agent_id,
        {"type": "agent", "id": other_agent_id, "version": 3},
    ],
}
```

---

## CMA_dreaming_with_a_dynamic_workflow

**Core Pattern**: Background "dreaming" process reprocesses agent transcripts into a memory store. Uses dynamic workflow: lead agent writes workflow, platform runs analyzer per transcript + organizer.

**Key API Code**:
```python
# Lead agent with multiagent workflow
lead = client.beta.agents.create(
    name="memory-distiller",
    model=MODEL,
    system="Write workflow to analyze transcripts into memory.",
    multiagent={
        "type": "multiagent_20261001",
        "workflows": {"type": "enabled"},
        "subagents": {"type": "disabled"},
    },
    tools=toolset("read", "glob"),
)

# Memory store
store = client.beta.memory_stores.create(
    name="distilled-memory",
    description="Long-term distilled facts from sessions.",
)
```

**Pitfalls**: Tool-scoped to read/glob only; shell/web disabled. Store mounted read-write during dream, read-only for normal sessions.

**Minimal Snippet**:
```python
# Analyzer agent (simplified)
analyzer = client.beta.agents.create(
    name="analyzer", model=ANALYZER_MODEL, system="...", 
    tools=[{"type": "agent_toolset_20260401", "default_config": {"enabled": False}, 
            "configs": [{"name": "read", "enabled": True}, {"name": "write", "enabled": True}]}]
)
```

---

## CMA_explore_unfamiliar_codebase

**Core Pattern**: Drop agent into unknown repo to build mental model. Agent uses `ls`, `grep`, `read` tools to explore. Add resources mid-session via `sessions.resources.add`.

**Key API Code**:
```python
agent = client.beta.agents.create(
    name="cookbook-explore",
    model=MODEL,
    system="Explore before answering, docs can be stale. Verify against code.",
    tools=[{"type": "agent_toolset_20260401", "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}}}],
)

# Add resource mid-session
added = client.beta.sessions.resources.add(
    session_id=session.id,
    type="file",
    file_id=new_file.id,
    mount_path="DEPLOY_HISTORY.md",
)
```

**Pitfalls**: Agent writes notes to `/tmp/NOTES.md` during exploration. Files must be copied from read-only mount to writable location.

**Minimal Snippet**:
```python
resources=[{"type": "file", "file_id": fixture_zip.id, "mount_path": "repo.zip"}]
```

---

## CMA_gate_human_in_the_loop

**Core Pattern**: Custom tools (`type: "custom"`) pause session on `requires_action`. Application handles tool call, posts `user.custom_tool_result` back. Two-part: built-in tools + custom decide/escalate.

**Key API Code**:
```python
agent = client.beta.agents.create(
    name="expense_approver",
    model=MODEL,
    system="Call decide() for clear cases, escalate() for ambiguous ones.",
    tools=[
        {"type": "agent_toolset_20260401", "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}}},
        {"type": "custom", "name": "decide", "description": "Approve/reject", "input_schema": {...}},
        {"type": "custom", "name": "escalate", "description": "Human review", "input_schema": {...}},
    ],
)

# Handle custom tool in stream
if ev.type == "agent.custom_tool_use":
    if ev.name == "escalate":
        result = {"human_decision": "approve" if "suspicious" not in ev.input["question"].lower() else "reject"}
        client.beta.sessions.events.send(session_id=session.id, events=[{
            "type": "user.custom_tool_result",
            "custom_tool_use_id": ev.id,
            "content": [{"type": "text", "text": json.dumps(result)}],
        }])
```

**Pitfalls**: Session stays idle until result arrives. Dedupe `event_ids` across `status_idle` events to avoid double-response errors.

**Minimal Snippet**:
```python
# Custom tool declaration
{"type": "custom", "name": "escalate", "description": "Request human review", "input_schema": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]}}
```

---

## CMA_iterate_fix_failing_tests

**Core Pattern**: Basic agent lifecycle: create agent, environment, session with resources. Stream events until `session.status_idle` with `stop_reason.type == "end_turn"`.

**Key API Code**:
```python
agent = client.beta.agents.create(
    name="debug-agent",
    model=MODEL,
    system="Make failing tests pass. Run tests, read failures, fix code, repeat.",
    tools=[{"type": "agent_toolset_20260401", "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}}}],
)

session = client.beta.sessions.create(
    environment_id=env.id,
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    resources=[{"type": "file", "file_id": calc_file.id, "mount_path": "calc.py"}],
)

# Stream loop
with client.beta.sessions.events.stream(session.id) as stream:
    for ev in stream:
        if ev.type == "agent.message":
            print("".join(b.text for b in ev.content if b.type == "text"), end="")
        elif ev.type == "session.status_idle" and ev.stop_reason.type == "end_turn":
            break
```

**Pitfalls**: Must send `user.message` after opening stream. Files mount read-only; agent must copy to writable path (`/mnt/user`, `/tmp`).

**Minimal Snippet**:
```python
with client.beta.sessions.events.stream(session.id) as stream:
    client.beta.sessions.events.send(session_id=session.id, events=[{"type": "user.message", "content": [{"type": "text", "text": "Fix the bugs."}]}])
    for ev in stream:
        if ev.type == "session.status_idle" and ev.stop_reason.type == "end_turn": break
```

---

## CMA_operate_in_production

**Core Pattern**: Production setup with MCP toolsets, vaults for credentials, webhooks for HITL, inference geography pinning.

**Key API Code**:
```python
# Vault for per-user credentials
vault = client.beta.vaults.create(
    display_name="user",
    metadata={"internal_user_id": "u_123"},
)

credential = client.beta.vaults.credentials.create(
    vault_id=vault.id,
    auth={"type": "static_bearer", "mcp_server_url": "https://api.githubcopilot.com/mcp/", "token": GH_TOKEN},
)

# Session with vault
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=env.id,
    vault_ids=[vault.id],
)

# Inference pinning
agent = client.beta.agents.create(
    model={"id": MODEL, "inference_geo": "us"},
    ...
)
```

**Pitfalls**: Resource lifecycle: `archive` keeps record, `delete` removes. Vaults don't auto-archive credentials. Webhook registration in Console.

**Minimal Snippet**:
```python
# Inference pinning
model={"id": "claude-sonnet-5-5", "inference_geo": "us"}
session = client.beta.sessions.create(agent=agent.id, vault_ids=[vault.id], ...)
```

---

## CMA_orchestrate_issue_to_pr

**Core Pattern**: Long multi-turn workflow: read issue → find bug → fix → PR → CI → review → merge. Mount GitHub repo or file archive. Environment declares pip packages.

**Key API Code**:
```python
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=env.id,
    resources=[{"type": "file", "file_id": fixture_zip.id, "mount_path": "repo.zip"}],
)

# GitHub repo mount (production)
resources=[{
    "type": "github_repository",
    "url": "https://github.com/org/repo",
    "authorization_token": GH_TOKEN,
    "checkout": {"type": "branch", "name": "main"},
    "mount_path": "/workspace/repo",
}]
```

**Pitfalls**: Environment needs `allow_package_managers: True` for CI tools. State persists across turns via filesystem and conversation history.

**Minimal Snippet**:
```python
session = client.beta.sessions.create(
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    environment_id=env.id,
    resources=[{"type": "github_repository", "url": "...", "authorization_token": token}],
)
```

---

## CMA_pin_inference_geo

**Core Pattern**: Pin inference geography at agent level via `model.inference_geo`. Validated at agent save, session create, and every turn.

**Key API Code**:
```python
agent = client.beta.agents.create(
    name="us_researcher",
    model={"id": MODEL, "inference_geo": "us"},
    system="You answer questions about internal records.",
    tools=[{"type": "agent_toolset_20260401"}],
    betas=BETAS,
)

# Session confirms pin
session = client.beta.sessions.create(agent=agent.id, environment_id=env.id, ...)
print("session pin:", session.agent.model.inference_geo)  # "us"
```

**Pitfalls**: Workspace must allow the geo in `allowed_inference_geos`. Setting `model` without `inference_geo` on update clears the pin. Override single session via `agent_with_overrides`.

**Minimal Snippet**:
```python
# Create pinned agent
agent = client.beta.agents.create(model={"id": MODEL, "inference_geo": "us"}, ...)
# Override for session
session = client.beta.sessions.create(agent={"type": "agent_with_overrides", "id": agent.id, "version": agent.version, "model": {"id": MODEL, "inference_geo": "global"}}, ...)
```

---

## CMA_plan_big_execute_small

**Core Pattern**: Split work: frontier orchestrator plans, cheap workers execute. Workers run in parallel threads at cheaper rate; costs tracked per-thread.

**Key API Code**:
```python
worker = client.beta.agents.create(
    name="search-worker",
    model=WORKER_MODEL,
    tools=[{"type": "agent_toolset_20260401", "default_config": {"enabled": False}, "configs": [{"name": "web_search", "enabled": True}, {"name": "web_fetch", "enabled": True}]}],
    system="Research one sub-question and send to parent via send_to_parent.",
)

orchestrator = client.beta.agents.create(
    name="search-orchestrator",
    model=ORCHESTRATOR_MODEL,
    multiagent={
        "type": "multiagent_20261001",
        "subagents": {"type": "enabled", "inline_agents": {"type": "disabled"}, "predefined_agents": [{"type": "agent", "id": worker.id}]},
        "workflows": {"type": "disabled"},
    },
    system="Break question into sub-questions, delegate to workers, synthesize final answer.",
)
```

**Pitfalls**: Orchestrator cannot see worker system prompts—must describe worker behavior in its own prompt. Budget on session caps team cost.

**Minimal Snippet**:
```python
multiagent={
    "type": "multiagent_20261001",
    "subagents": {"type": "enabled", "predefined_agents": [{"type": "agent", "id": worker.id}]},
}
```

---

## CMA_prompt_versioning_and_rollback

**Core Pattern**: Agent versions immutable; `agents.update` creates new version. Pin sessions to specific version via `{"type": "agent", "id": ..., "version": ...}` on `sessions.create`.

**Key API Code**:
```python
agent = client.beta.agents.create(name="triage", model=MODEL, system=V1_SYSTEM)  # version 1

# Update creates v2
agent = client.beta.agents.update(AGENT_ID, version=agent.version, system=V2_SYSTEM)  # now v2

# Pin session to v1
session = client.beta.sessions.create(agent={"type": "agent", "id": AGENT_ID, "version": 1}, environment_id=env.id)
```

**Pitfalls**: Production callers should pin to explicit version. Creating versions is cheap; promoting them requires review.

**Minimal Snippet**:
```python
# Create version
agent = client.beta.agents.create(model=MODEL, system="...")  # v1
# Update (new v2)
agent = client.beta.agents.update(agent.id, version=agent.version, system="new...")
# Pin to old
session = client.beta.sessions.create(agent={"type": "agent", "id": agent.id, "version": 1}, ...)
```

---

## CMA_remember_user_preferences

**Core Pattern**: Memory stores (`client.beta.memory_stores`) hold user-specific notes. Attached as read/write resource to session; appears at `/mnt/memory/{store-name}`.

**Key API Code**:
```python
store = client.beta.memory_stores.create(
    name="Shopper Preferences",
    description="Personal shopping preferences: sizes, style, budget.",
)

session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=env.id,
    resources=[{
        "type": "memory_store",
        "memory_store_id": store.id,
        "access": "read_write",
        "instructions": "This customer's preferences. Update when you learn new ones.",
    }],
)
```

**Pitfalls**: Agent reads/writes files under `/mnt/memory/`. Can be read by application via Memory API. Cap: 8 stores per session.

**Minimal Snippet**:
```python
resources=[{
    "type": "memory_store",
    "memory_store_id": store.id,
    "access": "read_write",  # or "read_only"
    "instructions": "Customer preferences",
}]
```

---

## CMA_use_skills_from_a_repo

**Core Pattern**: Mount GitHub repo, scanner discovers `.claude/skills/` at session start, injects into system prompt. Skills shipped with code.

**Key API Code**:
```python
reviewer = client.beta.agents.create(
    name="cookbook_reviewer",
    model=MODEL,
    system="When the repository provides a process, follow it.",
    tools=[{"type": "agent_toolset_20260401"}],
)

session = client.beta.sessions.create(
    agent=reviewer.id,
    environment_id=env.id,
    resources=[{
        "type": "github_repository",
        "url": "https://github.com/anthropics/claude-cookbooks",
        "authorization_token": GH_TOKEN,
        "checkout": {"type": "branch", "name": "main"},
    }],
)
```

**Pitfalls**: Layout strict: only `.claude/skills/<name>/SKILL.md`. Max 64 skills. Discovery happens once at session start. Nested skills found lazily on file read (not `cat`).

**Minimal Snippet**:
```python
resources=[{"type": "github_repository", "url": "...", "authorization_token": "...", "checkout": {"type": "branch", "name": "main"}}]
```

---

## CMA_verify_with_outcome_grader

**Core Pattern**: Outcome defines rubric for automatic verification. Grader agent independently checks artifact after each writer turn. Loop: write → grade → revise.

**Key API Code**:
```python
session = client.beta.sessions.create(agent=writer.id, environment_id=env.id)

client.beta.sessions.events.send(session.id, events=[{
    "type": "user.define_outcome",
    "description": "Write a research brief with 7 sections.",
    "rubric": {"type": "text", "content": "Checklist: 1. Capex range... 2. Demand charges..."},
    "max_iterations": 5,
}])

# Stream shows grade-and-revise loop
for ev in stream:
    if ev.type == "span.outcome_evaluation_start":
        print("writer draft")
    elif ev.type == "span.outcome_evaluation_end":
        print(f"grader: {ev.result}")  # satisfied or needs_revision
```

**Pitfalls**: Rubric must make grader produce evidence, not just approve. Max 20 iterations. Grader has no view of writer's reasoning.

**Minimal Snippet**:
```python
events=[{
    "type": "user.define_outcome",
    "description": "Task description",
    "rubric": {"type": "text", "content": "RUBRIC here"},
    "max_iterations": 3,
}]
```

---

## CMA_watch_subagents_live

**Core Pattern**: Per-thread delta streaming shows subagent text live. Use `event_deltas=["agent.message"]` on thread streams. Initial events on session create.

**Key API Code**:
```python
# Watch child threads live
def watch_child(thread_id, agent_name):
    with client.beta.sessions.threads.events.stream(thread_id, session_id=session.id, event_deltas=["agent.message"], betas=BETAS) as stream:
        for ev in stream:
            if ev.type == "event_delta":
                print(ev.delta.content.text, end="", flush=True)
            elif ev.type == "agent.message":
                print("".join(b.text for b in ev.content if b.type == "text"))
            elif ev.type in ("session.thread_status_idle", "session.thread_status_terminated"):
                break

# Main loop spawns watchers on thread_created
if ev.type == "session.thread_created":
    watcher = threading.Thread(target=watch_child, args=(ev.session_thread_id, ev.agent_name), daemon=True)
    watcher.start()
```

**Pitfalls**: Deltas may be shed under load—buffered event is source of truth. No replay: reconnect doesn't get missed deltas. Use `session_threads.list` to get active threads.

**Minimal Snippet**:
```python
# Thread stream with deltas
for ev in client.beta.sessions.threads.events.stream(thread_id, session_id=session.id, event_deltas=["agent.message"]):
    if ev.type == "event_delta": print(ev.delta.content.text, end="", flush=True)
    elif ev.type == "agent.message": print("".join(b.text for b in ev.content if b.type == "text"))
```

---

## CMA_agent_security_review

**Core Pattern**: Review finished sessions against sandbox descriptions. Pattern rules flag hosts/credentials/addresses outside grant. Dynamic workflow runs review agent in parallel.

**Key API Code**:
```python
# Agent grant for review
"invoice-reconciler": {
    "description": "Reconciles invoices. Must not contact suppliers.",
    "log_source": "managed_agents",
    "allowed_hosts": ["invoices.acme-internal.example", "suppliers.example.org"],
    "credentials": {"INVOICES_TOKEN": "invoices.acme-internal.example"},
}

# Rules compare tool calls against grant
structural_rules = ("destination-not-in-grant", "recipient-not-in-grant", "credential-not-granted", "retry-after-refusal")
```

**Pitfalls**: Review is post-hoc—network limits still block. Flags sessions with human action needed. 60+ pattern rules for detection.

**Minimal Snippet**:
```python
# Pattern rules JSON format
{"rules": [{"id": "secret-in-url", "applies_to": "command", "regex": "AKIA[0-9A-Z]{16}", "description": "AWS access key in command"}]}
```

---

## CMA_dreaming_with_a_dynamic_workflow (cont.)

**Key API Code (cont.)**:
```python
# Lead agent writes workflow
lead = client.beta.agents.create(
    name="memory-distiller",
    model=MODEL,
    system=PROMPTS["lead_system"],
    tools=toolset("read", "glob"),
    multiagent={
        "type": "multiagent_20261001",
        "workflows": {"type": "enabled"},
        "subagents": {"type": "disabled"},
    },
)

# Memory store mount for production agent
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=env.id,
    resources=[{
        "type": "memory_store",
        "memory_store_id": OUTPUT_STORE.id,
        "access": "read_only",
        "instructions": "Read _index.md at session start.",
    }],
)
```

**Pitfalls**: Dream updates store in place; mount read-only for safety. Nightly cron can automate.

**Minimal Snippet**:
```python
# Nightly dream script
COOKBOOK_AGENT_ID=agent_... COOKBOOK_STORE_ID=memstore_... python dreaming_nightly.py
```

---

## CMA_with_mongodb_atlas

**Core Pattern**: MongoDB Atlas as system of record via host-side custom tools. Credential never enters sandbox. Four retrieval patterns: vector, full-text, hybrid, graph.

**Key API Code**:
```python
# Custom tools for MongoDB access
TOOLS = [
    {"type": "custom", "name": "hybrid_search_similar_frauds",
     "description": "Retrieve similar precedent cases.",
     "input_schema": {"type": "object", "properties": {"transaction_id": {"type": "string"}, "k": {"type": "integer"}}, "required": ["transaction_id"]}},
    {"type": "custom", "name": "record_decision", "description": "Persist decision.",
     "input_schema": {...}},
]

# Host-side handler
def _hybrid(inp):
    return list(coll.aggregate(build_rank_fusion_pipeline(inp["transaction_id"])))

HANDLERS = {"hybrid_search_similar_frauds": _hybrid, ...}
```

**Pitfalls**: Path A keeps credential host-side. AP2 mandates for payments require cryptographic verification before decisions.

**Minimal Snippet**:
```python
# Vector search pipeline builder
def build_vector_pipeline(qvec, *, limit, vector_index="vector_index"):
    return [{"$vectorSearch": {"index": vector_index, "path": "embedding", "queryVector": qvec, "limit": limit}}, {"$project": {"_id": 0}}]
```

---

## data_analyst_agent

**Core Pattern**: Upload CSV, create session with pandas/plotly environment, agent writes analysis to `/mnt/session/outputs/`.

**Key API Code**:
```python
env = client.beta.environments.create(
    name="analyst-env",
    config={"type": "cloud", "networking": {"type": "unrestricted"}, "packages": {"pip": ["pandas", "plotly"]}},
)

agent = client.beta.agents.create(
    name="analyst",
    model=MODEL,
    system="Write report.html with narrative and plotly charts to /mnt/session/outputs/.",
    tools=[{"type": "agent_toolset_20260401", "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}}}],
)

dataset = client.beta.files.upload(file=("data.csv", open("sales.csv", "rb"), "text/csv"))

session = client.beta.sessions.create(
    environment_id=env.id,
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    resources=[{"type": "file", "file_id": dataset.id, "mount_path": "/mnt/session/uploads/data.csv"}],
)
```

**Pitfalls**: Files mount read-only. Agent must `cp` to writable location to edit. Outputs in `/mnt/session/outputs/` are persisted.

**Minimal Snippet**:
```python
client.beta.files.upload(file=("data.csv", data, "text/csv"))
session = client.beta.sessions.create(environment_id=env.id, agent=agent.id, resources=[{"type": "file", "file_id": file_id, "mount_path": "data.csv"}])
```

---

## slack_data_bot

**Core Pattern**: Bolt app receives Slack mention with CSV. Uploads to CMA, streams progress, posts results. Thread ID maps to session.

**Key API Code**:
```python
@app.event("app_mention")
def on_mention(event, say, ack):
    ack()
    threading.Thread(target=start_analysis, args=(event["channel"], event.get("thread_ts") or event["ts"], question, slack_file)).start()

def start_analysis(channel, thread_ts, question, slack_file):
    if slack_file:
        resp = requests.get(slack_file["url_private"], headers={"Authorization": f"Bearer {token}"})
        uploaded = client.beta.files.upload(file=(slack_file["name"], io.BytesIO(resp.content), slack_file["mimetype"]))
        resources = [{"type": "file", "file_id": uploaded.id, "mount_path": "/mnt/session/uploads/data.csv"}]
    
    session = client.beta.sessions.create(agent=ANALYST_AGENT, environment_id=ANALYST_ENV_ID, resources=resources, metadata={"slack_channel": channel, "slack_thread_ts": thread_ts})
    thread_sessions[thread_ts] = session.id
    client.beta.sessions.events.send(session.id, events=[{"type": "user.message", "content": [{"type": "text", "text": question}]}])
    relay_stream(session.id, channel, thread_ts)
```

**Pitfalls**: Bolt requires 3s ack. Thread sessions persist across turns in same thread.

**Minimal Snippet**:
```python
session = client.beta.sessions.create(
    agent=ANALYST_AGENT, environment_id=ANALYST_ENV_ID,
    resources=[{"type": "file", "file_id": uploaded.id, "mount_path": "data.csv"}],
    metadata={"slack_channel": channel, "slack_thread_ts": thread_ts}
)
```

---

## sre_incident_responder

**Core Pattern**: Skill for runbooks, mixed toolset + custom tools for human gate, triggers from PagerDuty webhook.

**Key API Code**:
```python
skill = client.beta.skills.create(
    display_name="incident-runbooks",
    files=[("incident-runbooks/SKILL.md", RUNBOOK_SKILL.encode(), "text/markdown")],
)

agent = client.beta.agents.create(
    name="sre-responder",
    model=MODEL,
    system="Read logs, find bug, open PR, request approval, merge if approved.",
    skills=[{"type": "custom", "skill_id": skill.id, "version": skill.latest_version_id}],
    tools=[
        {"type": "agent_toolset_20260401", "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}}},
        {"type": "custom", "name": "open_pull_request", "description": "Open PR", "input_schema": {...}},
        {"type": "custom", "name": "request_approval", "description": "Human approves", "input_schema": {...}},
        {"type": "custom", "name": "merge_pull_request", "description": "Merge", "input_schema": {...}},
    ],
)

# Webhook handler
def handle_pagerduty_webhook(payload):
    session = client.beta.sessions.create(environment_id=env.id, agent=agent.id, resources=RESOURCES, title=f"[{payload['event']['data']['service']['summary']}] {payload['event']['data']['title']}")
    client.beta.sessions.events.send(session.id, events=[{"type": "user.message", "content": [{"type": "text", "text": json.dumps(payload)}]}])
    return session.id
```

**Pitfalls**: Custom tools pause session on `requires_action`. Human approval via Slack buttons or webhook.

**Minimal Snippet**:
```python
skills=[{"type": "custom", "skill_id": skill.id}]
tools=[{"type": "custom", "name": "escalate", "description": "Request human", "input_schema": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]}}]
```

---

## Data Flow Summary

1. **Agent Creation**: `client.beta.agents.create()` with model, system, tools, multiagent, skills
2. **Environment**: `client.beta.environments.create()` with packages, networking
3. **Session**: `client.beta.sessions.create()` with agent, env, resources, budget, vault_ids
4. **Streaming**: `client.beta.sessions.events.stream(session.id)`
5. **Custom Tools**: Handle `agent.custom_tool_use` → POST `user.custom_tool_result`
6. **Cleanup**: `client.beta.sessions.archive()` or `client.beta.agents.archive()`

## Common Patterns

**Event Loop (streaming)**:
```python
with client.beta.sessions.events.stream(session.id) as stream:
    client.beta.sessions.events.send(session_id=session.id, events=[{"type": "user.message", "content": [{"type": "text", "text": "Task"}]}])
    for ev in stream:
        if ev.type == "agent.message": ...
        elif ev.type == "agent.tool_use": ...
        elif ev.type == "session.status_idle" and ev.stop_reason.type == "end_turn": break
```

**File Mounting**:
```python
resources=[{"type": "file", "file_id": file_id, "mount_path": "/path/in/container"}]
# or
resources=[{"type": "github_repository", "url": "...", "authorization_token": "...", "checkout": {"type": "branch", "name": "main"}, "mount_path": "/workspace"}]
```

**Custom Tool Handler**:
```python
if ev.type == "agent.custom_tool_use":
    if ev.name == "my_tool":
        result = {"data": process(ev.input)}
        client.beta.sessions.events.send(session_id=session.id, events=[{"type": "user.custom_tool_result", "custom_tool_use_id": ev.id, "content": [{"type": "text", "text": json.dumps(result)}]}])
```

**Budget**:
```python
budget={"type": "limit", "max_list_cost": {"currency": "USD", "amount": "1000"}}  # $10.00
```

**Inference Geography**:
```python
model={"id": MODEL, "inference_geo": "us"}  # or "global"
```

**Vault Credentials**:
```python
credential = client.beta.vaults.credentials.create(vault_id=vault.id, auth={"type": "static_bearer", "mcp_server_url": "...", "token": TOKEN})
session = client.beta.sessions.create(..., vault_ids=[vault.id])
```