# Claude Multi-Agent Patterns Reference

## Basic Workflows

**Workflow Diagram**: 
```
Simple Tasks
    ├── Sequential Chain: Input → Step1 → Step2 → Step3 → Output
    ├── Parallel: Input → [Subtask1, Subtask2, Subtask3] → Collect → Output
    └── Routing: Analyze Input → Select Route → Process with Specialized Prompt → Output
```

**When to Use**: Simple multi-step tasks, independent subtasks, or dynamic routing needs.

**Code Skeleton**:
```python
def chain(input: str, prompts: list[str]) -> str:
    result = input
    for prompt in prompts:
        result = llm_call(f"{prompt}\nInput: {result}")
    return result

def parallel(prompt: str, inputs: list[str], n_workers: int = 3) -> list[str]:
    with ThreadPoolExecutor(max_workers=n_workers) as executor:
        futures = [executor.submit(llm_call, f"{prompt}\nInput: {x}") for x in inputs]
        return [f.result() for f in futures]

def route(input: str, routes: dict[str, str]) -> str:
    selector = f"""
    Analyze input and select from: {list(routes.keys())}
    <reasoning>Why this route?</reasoning>
    <selection>route_name</selection>
    Input: {input}
    """
    response = llm_call(selector)
    route_key = extract_xml(response, "selection").strip().lower()
    return llm_call(f"{routes[route_key]}\nInput: {input}")
```

**Tradeoffs**:
- Chain: Simple but sequential (latency accumulates)
- Parallel: Fast but needs independent tasks (resource intensive)
- Routing: Flexible but adds classification overhead

---

## Evaluator-Optimizer Workflow

**Workflow Diagram**:
```
Generate → Evaluate → Feedback → Regenerate → Evaluate → ... → PASS
   ↑                                            ↓
   └── Loop until quality criteria met ─────────┘
```

**When to Use**: Tasks where outputs can be improved via feedback; clear evaluation criteria exist.

**Code Skeleton**:
```python
def loop(task: str, generator_prompt: str, evaluator_prompt: str) -> tuple[str, list]:
    memory = []
    
    # Generate initial solution
    thoughts, result = generate(generator_prompt, task)
    memory.append(result)
    
    while True:
        # Evaluate against criteria
        status, feedback = evaluate(evaluator_prompt, result, task)
        
        if status == "PASS":
            return result, memory
        
        # Generate improved version with context
        context = "\n".join(memory + [f"\nFeedback: {feedback}"])
        thoughts, result = generate(generator_prompt, task, context)
        memory.append(result)

def generate(prompt: str, task: str, context: str = "") -> tuple[str, str]:
    response = llm_call(f"{prompt}\n{context}\nTask: {task}")
    return extract_xml(response, "thoughts"), extract_xml(response, "response")

def evaluate(prompt: str, content: str, task: str) -> tuple[str, str]:
    response = llm_call(f"{prompt}\nContent: {content}\nTask: {task}")
    return extract_xml(response, "evaluation"), extract_xml(response, "feedback")
```

**Tradeoffs**:
- **Cost**: Multiple LLM calls (generate + evaluate per iteration)
- **Quality**: Can achieve high accuracy through iteration
- **Latency**: Sequential loop increases response time
- **Grader Reliability**: LLM grader must be well-calibrated

---

## Orchestrator-Workers Workflow

**Workflow Diagram**:
```
Input Task
    ↓
[Orchestrator analyzes task]
    ↓
Determine subtasks (2-3 variations)
    ↓
┌──────────────────────────────────┐
│  Subtask 1 → Worker → Result    │  Parallel
│  Subtask 2 → Worker → Result    │  Workers
│  Subtask 3 → Worker → Result    │
└──────────────────────────────────┘
    ↓
Collect and return all results
```

**When to Use**: Tasks requiring multiple perspectives; subtasks depend on input; need adaptive decomposition.

**Code Skeleton**:
```python
class FlexibleOrchestrator:
    def __init__(self, orchestrator_prompt: str, worker_prompt: str, model: str):
        self.orchestrator_prompt = orchestrator_prompt
        self.worker_prompt = worker_prompt
        self.model = model
    
    def process(self, task: str, context: dict = None) -> dict:
        # Phase 1: Analysis & Planning
        orch_input = self.orchestrator_prompt.format(task=task, **(context or {}))
        orch_response = llm_call(orch_input, model=self.model)
        
        analysis = extract_xml(orch_response, "analysis")
        tasks = parse_tasks(extract_xml(orch_response, "tasks"))
        
        # Phase 2: Parallel Execution
        worker_results = []
        for task_info in tasks:
            worker_input = self.worker_prompt.format(
                original_task=task,
                task_type=task_info["type"],
                task_description=task_info["description"],
                **(context or {})
            )
            result = llm_call(worker_input, model=self.model)
            worker_results.append({
                "type": task_info["type"],
                "description": task_info["description"],
                "result": extract_xml(result, "response")
            })
        
        return {"analysis": analysis, "worker_results": worker_results}

def parse_tasks(tasks_xml: str) -> list[dict]:
    tasks = []
    for block in tasks_xml.split("<task>"):
        if "<type>" in block:
            task = {"type": extract_xml(block, "type")}
            if "<description>" in block:
                task["description"] = extract_xml(block, "description")
                tasks.append(task)
    return tasks
```

**Tradeoffs**:
- **Flexibility**: Dynamic task decomposition per input
- **Cost**: N+1 LLM calls (1 orchestrator + N workers)
- **Latency**: Parallel execution helps, but coordination adds overhead
- **Complexity**: More moving parts; requires robust XML/JSON parsing

---

## Async Multi-Agent Orchestration (Fixed Team)

**Workflow Diagram**:
```
Lead Agent    Helper 1    Helper 2    Helper N
    │             │             │             │
    ├─ introduce ────────────→  │             │
    ├─ wait for messages ────────────────────→  │
    ├─ summarize ─←─────────────────── send_message →  │
    │             │             │             │
    ▼             ▼             ▼             ▼
[end_turn]    [end_turn]    [end_turn]    [end_turn]
```

**When to Use**: Small teams with fixed roles; peers need to coordinate; predictable collaboration patterns.

**Code Skeleton**:
```python
class Hub:
    def __init__(self):
        self.inbox = defaultdict(list)
        self.event = defaultdict(asyncio.Event)
        self.status = {}
    
    def post(self, sender: str, recipients: list[str], content: str):
        for rid in recipients:
            if rid in self.status:
                self.inbox[rid].append({"from": sender, "content": content})
                self.event[rid].set()
    
    def drain(self, name: str) -> list[dict]:
        msgs, self.inbox[name] = self.inbox[name], []
        self.event[name] = asyncio.Event()
        return msgs

async def run_agent(hub, name, system, task, tools):
    messages = [{"role": "user", "content": task}]
    while True:
        resp = await client.messages.create(model=MODEL, system=system, tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": resp.content})
        
        if resp.stop_reason == "end_turn":
            hub.status[name] = "done"
            return "".join(b.text for b in resp.content if b.type == "text")
        
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                if block.name == "send_message":
                    delivered = hub.post(name, block.input["recipient_ids"], block.input["content"])
                    results.append({"type": "tool_result", "content": f"delivered to {delivered}"})
                elif block.name == "wait_for_message":
                    await asyncio.wait_for(hub.event[name].wait(), timeout=60)
                    results.append({"type": "tool_result", "content": "new messages"})
        
        inbox = hub.drain(name)
        if results:
            results[-1]["content"] += "\n" + hub.render(inbox)
        messages.append({"role": "user", "content": results})
```

**Tradeoffs**:
- **Coordination**: Peers must manage their own messaging awareness
- **Complexity**: Requires message parsing and inbox management
- **Scalability**: Fixed team size; adding members requires reconfiguration
- **Reliability**: Need to handle crashed/dead agents

---

## Async Multi-Agent Orchestration (Dynamic Spawn)

**Workflow Diagram**:
```
Lead Agent
    │
    ├─ spawn workers (create_subagents)
    │    │           │           │
    │    ▼           ▼           ▼
    │ [worker1]   [worker2]   [worker3]  ← Run in background
    │    │           │           │
    │    └───────────┼───────────┘
    │                │
    ├─ check status (get_status)
    │                │
    ├─ wait for reports (wait_for_message)
    │                │
    └─ kill workers (kill_subagents)
              │
              ▼
        [Final summary]
```

**When to Use**: Task-dependent workload; need to spawn agents dynamically; want fine-grained agent lifecycle control.

**Code Skeleton**:
```python
SLEEP = {"name": "sleep", "description": "Sleep for seconds", ...}
SUBAGENT_TOOLS = [
    create_subagents, get_status, kill_subagents
]

async def run_spawn_lead():
    hub = Hub()
    hub.register("lead")
    helpers = {}
    
    async def _create(block):
        spawned = []
        for suffix in block.input.get("per_helper_instructions", []):
            h = hub.new_helper_name()
            helpers[h] = asyncio.create_task(
                run_agent(hub, h, system=f"You are {h}, a helper.",
                         first_user_turn=f"{base}\n{suffix}",
                         tools=[SLEEP, *BASE_TOOLS])
            )
            spawned.append(h)
        return f"spawned: {spawned}"
    
    async def _status(block):
        return "\n".join(f"{n}: {s}" for n, s in hub.status.items() if n != "lead")
    
    async def _kill(block):
        for sid in block.input["subagent_ids"]:
            if sid in helpers:
                helpers[sid].cancel()
                del helpers[sid]
        return "cancelled"
    
    result = await run_agent(hub, "lead",
        system="You are the lead.",
        first_user_turn="Spawn workers, wait, collect reports, dismiss.",
        tools=[*SUBAGENT_TOOLS, *BASE_TOOLS],
        extra_dispatch={"create_subagents": _create, "get_status": _status, "kill_subagents": _kill}
    )
    
    # Cleanup
    for t in helpers.values():
        t.cancel()
    await asyncio.gather(*helpers.values(), return_exceptions=True)
    return result
```

**Tradeoffs**:
- **Flexibility**: Dynamic worker count and configuration
- **Complexity**: Need lifecycle management (spawn, status, kill)
- **Resource Control**: Can cap concurrent workers for cost management
- **Error Handling**: Must handle worker crashes without crashing lead

---

## Latency Multi-Agent (Time-Aware Teams)

**Workflow Diagram**:
```
Team Clock started at t=0
    Each agent sees: [elapsed 252s] or [elapsed 252s / 600s]
    
Agent Loop:
1. Append clock to every message before API call
2. Agent processes with time context
3. Tools execute while clock ticks
4. Results include elapsed time
5. Agent optimizes based on timing

Latency Pressure: "[elapsed 252s] Time matters: do not spend avoidable time."
Latency Budget: "[elapsed 252s / 600s]" - agent knows remaining time
```

**When to Use**: Real-time applications; latency-sensitive user interactions; cost/time optimization needed.

**Code Skeleton**:
```python
class TeamClock:
    def __init__(self, budget: float = None):
        self.start = time.monotonic()
        self.budget = budget
    
    @property
    def elapsed(self) -> float:
        return time.monotonic() - self.start
    
    def note(self) -> str:
        line = f"elapsed {round(self.elapsed)}s"
        if self.budget:
            line += f" / {round(self.budget)}s"
        return f"[{line}]"

def stamp_elapsed(messages: list[dict], clock: TeamClock) -> str:
    line = clock.note()
    last = messages[-1]
    if isinstance(last["content"], str):
        last["content"] = [{"type": "text", "text": last["content"]}, {"type": "text", "text": line}]
    else:
        last["content"][-1]["content"] += f"\n\n{line}"
    return line

async def run_agent_with_clock(hub, clock, name, system, task, tools):
    messages = [{"role": "user", "content": task}]
    while True:
        stamp_elapsed(messages, clock)  # ← Key: clock before every call
        resp = await client.messages.create(model=MODEL, system=system, tools=tools, messages=messages)
        # ... handle response, continue loop
```

**Tradeoffs**:
- **Speed**: Agents optimize for quick answers (may sacrifice depth)
- **Coordination**: All agents share one clock (consistent timing context)
- **Prompting**: Requires careful prompt design to leverage time awareness
- **Quality**: May reduce thoroughness for faster responses

---

## Async Subagent (Dynamic Task-Driven)

**Workflow Diagram**:
```
Lead receives task
    ↓
Spawn subagents with base instruction + per-agent briefs
    ↓                    ↓                    ↓
[subagent1]       [subagent2]         [subagent3]
   sleep 1s            sleep 2s           sleep 3s
   send_message      send_message       send_message
   wait_for_message  wait_for_message   wait_for_message
    ↓                    ↓                    ↓
         ←── Collect reports via messages ────────←
                           ↓
                  Final summary
```

**When to Use**: Complex tasks that benefit from parallel investigation; need to wait for all subagents.

**Code Skeleton**:
```python
async def run_with_subagents(task: str):
    hub = Hub()
    hub.register("lead")
    helpers = {}
    
    # Lead spawns workers with different instructions
    spawn_result = await lead_call("create_subagents", {
        "base_instruction": "Investigate this question thoroughly.",
        "per_helper_instructions": [
            "Focus on technical aspects and code solutions.",
            "Focus on business implications and user impact.",
            "Focus on security considerations and risks."
        ]
    })
    
    # Wait for all to complete
    while any(h.status in ("active", "idling") for h in helpers.values()):
        await asyncio.sleep(1)
        status = await lead_call("get_status", {})
        print(f"Status: {status}")
    
    # Collect reports (arrive via messages)
    reports = hub.drain("lead")
    
    # Dismiss helpers
    await lead_call("kill_subagents", {"subagent_ids": list(helpers.keys())})
    
    return compile_final_answer(reports)
```

**Tradeoffs**:
- **Completeness**: Wait for all subagents before finalizing
- **Concurrency**: Workers run in parallel for efficiency
- **Control**: Fine-grained lifecycle management
- **Complexity**: More moving parts; need proper cleanup