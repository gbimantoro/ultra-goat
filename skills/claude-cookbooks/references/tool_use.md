# Claude Tool Use Patterns Reference

## Calculator Tool - Basic Tool Integration

**Core Pattern**: Define tools with JSON schema, call via `client.messages.create()`, handle `tool_use` block, return result as `tool_result`.

**Key API Code**:
```python
from anthropic import Anthropic
client = Anthropic()
MODEL_NAME = "claude-opus-5-5"

tools = [{
    "name": "calculator",
    "description": "A simple calculator that performs basic arithmetic operations.",
    "input_schema": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The mathematical expression to evaluate (e.g., '2 + 3 * 4')."
            }
        },
        "required": ["expression"]
    }
}]

# API call
response = client.messages.create(
    model=MODEL_NAME,
    max_tokens=4096,
    messages=[{"role": "user", "content": "What is 1,984,135 * 9,343,116?"}],
    tools=tools
)

# Handle tool_use
if response.stop_reason == "tool_use":
    tool_use = next(b for b in response.content if b.type == "tool_use")
    result = calculate(tool_use.input["expression"])
    # Send tool_result back
```

**Pitfalls**: Using `eval()` in production is dangerous; validate/sanitize inputs. Always handle multiple tool calls in a loop.

---

## Customer Service Agent - Multi-Tool Agent Loop

**Core Pattern**: Define multiple tools, process ALL `tool_use` blocks in one turn, return all `tool_result` blocks together, use `while` loop for multiple interactions.

**Key API Code**:
```python
tools = [
    {"name": "get_customer_info", "description": "...", "input_schema": {...}},
    {"name": "get_order_details", "description": "...", "input_schema": {...}},
    {"name": "cancel_order", "description": "...", "input_schema": {...}}
]

def chatbot_interaction(user_message):
    messages = [{"role": "user", "content": user_message}]
    while True:
        response = client.messages.create(
            model=MODEL_NAME, max_tokens=4096, tools=tools, messages=messages
        )
        if response.stop_reason != "tool_use":
            break
        tool_use = next(b for b in response.content if b.type == "tool_use")
        result = process_tool_call(tool_use.name, tool_use.input)
        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": tool_use.id, "content": str(result)}]
        })
    return response
```

**Pitfalls**: Must answer EVERY `tool_use` block; use `while` loop for multi-tool turn.

---

## Parallel Tools - Batching & Batch Tool

**Core Pattern**: Claude calls tools in parallel by default; return ALL `tool_use` blocks in one response. Optional "batch tool" wraps multiple invocations.

**Key API Code**:
```python
# Default parallel tool use (auto, no special config)
response = client.messages.create(
    model=MODEL_NAME,
    messages=messages,
    max_tokens=1000,
    tool_choice={"type": "auto"},  # default
    tools=[weather_tool, time_tool]
)

# Answer every tool_use block
tool_calls = [b for b in response.content if b.type == "tool_use"]
messages.append({"role": "assistant", "content": response.content})
messages.append({
    "role": "user",
    "content": [
        {"type": "tool_result", "tool_use_id": tc.id, 
         "content": process_tool_call(tc.name, tc.input)}
        for tc in tool_calls
    ]
})

# Batch tool definition
batch_tool = {
    "name": "batch_tool",
    "description": "Invoke multiple other tool calls simultaneously",
    "input_schema": {
        "type": "object",
        "properties": {
            "invocations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "arguments": {"type": "string"}
                    },
                    "required": ["name", "arguments"]
                }
            }
        },
        "required": ["invocations"]
    }
}
```

**Pitfalls**: Sequential calls cost extra round trips; `disable_parallel_tool_use=True` in `tool_choice` prevents batching.

---

## Extracting Structured JSON - JSON Schema Tools

**Core Pattern**: Define tools with JSON schema properties; Claude returns structured JSON as `tool_use.input` when prompted correctly.

**Key API Code**:
```python
tools = [{
    "name": "print_summary",
    "description": "Prints a summary of the article.",
    "input_schema": {
        "type": "object",
        "properties": {
            "author": {"type": "string", "description": "Name of the article author"},
            "topics": {"type": "array", "items": {"type": "string"},
                     "description": 'Array of topics, e.g. ["tech", "politics"]'},
            "summary": {"type": "string", "description": "Summary of the article."},
            "coherence": {"type": "integer", "description": "0-100"},
            "persuasion": {"type": "number", "description": "0.0-1.0"},
        },
        "required": ["author", "topics", "summary", "coherence", "persuasion"]
    }
}]

response = client.messages.create(
    model=MODEL_NAME, max_tokens=4096, tools=tools,
    messages=[{"role": "user", "content": f"<article>{article}</article>\nUse print_summary."}]
)

json_summary = None
for content in response.content:
    if content.type == "tool_use" and content.name == "print_summary":
        json_summary = content.input
```

**Pitfalls**: Missing `required` fields causes validation errors; use `tool_choice={"type": "tool", "name": "print_summary"}` to force tool use.

---

## Vision with Tools - Image Input + Tool Use

**Core Pattern**: Include image in content array with `type: "image"`, `source.type: "base64"`, then use tool for structured extraction.

**Key API Code**:
```python
import base64

def get_base64_encoded_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

nutrition_tool = {
    "name": "print_nutrition_info",
    "description": "Extracts nutrition information from an image of a nutrition label",
    "input_schema": {
        "type": "object",
        "properties": {
            "calories": {"type": "integer", "description": "The number of calories per serving"},
            "total_fat": {"type": "integer", "description": "The amount of total fat in grams"},
            "cholesterol": {"type": "integer", "description": "The amount of cholesterol in mg"},
            "total_carbs": {"type": "integer", "description": "The amount of total carbohydrates in g"},
            "protein": {"type": "integer", "description": "The amount of protein in g"},
        },
        "required": ["calories", "total_fat", "cholesterol", "total_carbs", "protein"]
    }
}

message_list = [{
    "role": "user",
    "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                    "data": get_base64_encoded_image("nutrition_label.png")}},
        {"type": "text", "text": "Please print the nutrition information from this nutrition label image."}
    ]
}]

response = client.messages.create(
    model=MODEL_NAME, max_tokens=4096, messages=message_list, tools=[nutrition_tool]
)
```

**Pitfalls**: Base64 encoding required; include image BEFORE text in content array; `media_type` must be correct (`image/png`, `image/jpeg`).

---

## Tool Choice - Controlling Tool Usage

**Core Pattern**: `tool_choice` parameter with three options: `auto` (model decides), `tool` (force specific), `any` (force any tool).

**Key API Code**:
```python
# Auto - default behavior
client.messages.create(..., tool_choice={"type": "auto"}, tools=tools)

# Force specific tool
client.messages.create(
    ..., 
    tool_choice={"type": "tool", "name": "print_sentiment_scores"},
    tools=tools
)

# Force any tool from list
client.messages.create(
    ..., 
    tool_choice={"type": "any"},
    tools=tools
)

# Prevent parallel calls
client.messages.create(
    ..., tool_choice={"type": "auto", "disable_parallel_tool_use": True}
)
```

**Pitfalls**: `tool` choice requires Haiku 5.5; Opus/Sonnet reject forced `tool_choice={"type": "tool"}`. Use `strict: true` in tool definition for forced choices on other models.

---

## Tool Use with Pydantic - Validation & Type Checking

**Core Pattern**: Define Pydantic models matching tool schema; validate tool input with model in `process_tool_call`.

**Key API Code**:
```python
from pydantic import BaseModel, EmailStr, Field

class Author(BaseModel):
    name: str
    email: EmailStr

class Note(BaseModel):
    note: str
    author: Author
    tags: list[str] | None = None
    priority: int = Field(ge=1, le=5, default=3)
    is_public: bool = False

tools = [{"name": "save_note", "input_schema": {
    "type": "object",
    "properties": {
        "note": {"type": "string"},
        "author": {"type": "object", "properties": {
            "name": {"type": "string"}, "email": {"type": "string", "format": "email"}
        }, "required": ["name", "email"]},
        "priority": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3},
        "is_public": {"type": "boolean", "default": False}
    },
    "required": ["note", "author"]
}]}

def process_tool_call(tool_name, tool_input):
    if tool_name == "save_note":
        note = Note(
            note=tool_input["note"],
            author=Author(name=tool_input["author"]["name"], email=tool_input["author"]["email"]),
            priority=tool_input.get("priority", 3),
            is_public=tool_input.get("is_public", False)
        )
        return {"success": True, "message": "Note saved successfully!"}
```

**Pitfalls**: Tool schema `format` constraint (`"email"`) must match Pydantic field type. Pydantic validation happens client-side after API call.

---

## Automatic Context Compaction - Running Long Agents

**Core Pattern**: Use `client.beta.messages.tool_runner()` with `compact_before_next_turn()` when token threshold exceeded.

**Key API Code**:
```python
from anthropic import Anthropic
client = Anthropic()
MODEL = "claude-sonnet-5-5"

messages = [{"role": "user", "content": "Initial prompt..."}]
runner = client.beta.messages.tool_runner(
    model=MODEL,
    max_tokens=4096,
    tools=tools,
    messages=messages,
    betas=["compact-2026-09-04"],
)

COMPACTION_THRESHOLD = 5000

for message in runner:
    if message.stop_reason == "tool_use":
        # Process tools...
        pass
    
    if message.stop_reason == "compaction":
        summary = next(b.content for b in message.content if b.type == "compaction")
        # Runner replaces history with summary
        
    if message.stop_reason == "tool_use" and message.usage.input_tokens > COMPACTION_THRESHOLD:
        runner.compact_before_next_turn()  # Schedules compaction after turn
```

**Pitfalls**: Compaction runs AFTER current turn; `stop_reason == "compaction"` with single `compaction` block. Server-only compaction uses `context_management` edit (no loop logic).

---

## Memory Cookbook - Cross-Session Persistence

**Core Pattern**: Use memory tool with file-based handler; Claude writes notes; reads back in new sessions.

**Key API Code**:
```python
# Memory tool - model can read/write to /memories
MEMORY_TOOL_SPEC = {"type": "memory_20250818", "name": "memory"}

# Context editing
CONTEXT_MANAGEMENT = {
    "edits": [
        {
            "type": "clear_thinking_20251015",
            "keep": {"type": "thinking_turns", "value": 1}
        },
        {
            "type": "clear_tool_uses_20250919",
            "trigger": {"type": "input_tokens", "value": 5000},
            "keep": {"type": "tool_uses", "value": 2},
            "clear_at_least": {"type": "input_tokens", "value": 2000}
        }
    ]
}
```

**Pitfalls**: Memory tool requires models supporting `memory_20250818` (Opus 5.5, Sonnet 5.5, Haiku 5.5). Tool clearing must come after thinking clearing in `edits` array.

---

## Programmatic Tool Calling (PTC) - In-Environment Code Execution

**Core Pattern**: Add `allowed_callers: ["code_execution_20250825"]` to tools; enable `advanced-tool-use-2025-11-20` beta; check `block.caller["type"]` to distinguish `code_execution` vs `direct`.

**Key API Code**:
```python
ptc_tools = copy.deepcopy(tools)
for tool in ptc_tools:
    tool["allowed_callers"] = ["code_execution_20250825"]

ptc_tools.append({"type": "code_execution_20250825", "name": "code_execution"})

response = client.beta.messages.create(
    model=MODEL,
    max_tokens=4000,
    tools=ptc_tools,
    messages=messages,
    betas=["advanced-tool-use-2025-11-20"]
)

# Check caller type
if block.type == "tool_use":
    caller_type = block.caller["type"]  # "code_execution_20250825" or "direct"
```

**Pitfalls**: Only safe for idempotent tools; `code_execution` results not visible to model; requires container for stateful workflows.

---

## Threat Intel Agent - Multi-Source Correlation

**Core Pattern**: Agentic loop with system prompt guiding tool selection; tools return JSON; `process_tool_call` routes by tool name.

**Key API Code**:
```python
SYSTEM_PROMPT = """You are a senior threat intelligence analyst. When given an IOC:
1. Identify the IOC type and query the most relevant source first
2. Analyze initial results to determine follow-up queries
3. Cross-reference findings across multiple sources
4. Map to MITRE ATT&CK techniques
5. Synthesize into evidence-based assessment"""

tools = [
    {"name": "lookup_ip_reputation", "description": "...", "input_schema": {
        "type": "object",
        "properties": {"ip_address": {"type": "string"}},
        "required": ["ip_address"]
    }},
    {"name": "lookup_file_hash", "description": "...", "input_schema": {
        "type": "object",
        "properties": {"file_hash": {"type": "string"}, "hash_type": {"type": "string", "enum": ["md5","sha1","sha256"]}},
        "required": ["file_hash", "hash_type"]
    }},
    {"name": "lookup_domain", ...},
    {"name": "get_mitre_techniques", "description": "...", "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"]
    }}
]

def run_threat_intel_agent(ioc: str, ioc_type: str) -> tuple[str, list]:
    messages = [{"role": "user", "content": f"Investigate IOC: {ioc} (type: {ioc_type})"}]
    tool_calls_made = []
    
    for _ in range(MAX_TURNS):
        response = client.messages.create(
            model=MODEL_NAME, max_tokens=4096, system=SYSTEM_PROMPT,
            tools=tools, messages=messages
        )
        
        if response.stop_reason == "end_turn":
            text = next((b.text for b in response.content if hasattr(b, "text")), "")
            return text, tool_calls_made
            
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = process_tool_call(block.name, block.input)
                    tool_calls_made.append({"tool": block.name, "input": block.input})
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
            messages.append({"role": "user", "content": tool_results})
```

**Pitfalls**: `MAX_TURNS` to prevent infinite loops; structured JSON output requires separate call to format.

---

## Tool Search - Semantic Discovery with Embeddings

**Core Pattern**: Embed tools with SentenceTransformer; search by cosine similarity; return `tool_reference` blocks instead of full definitions.

**Key API Code**:
```python
from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def tool_to_text(tool):
    parts = [f"Tool: {tool['name']}", f"Description: {tool['description']}"]
    if "input_schema" in tool and "properties" in tool["input_schema"]:
        params = []
        for name, info in tool["input_schema"]["properties"].items():
            params.append(f"{name} ({info.get('type','')}): {info.get('description','')}")
        parts.append("Parameters: " + ", ".join(params))
    return "\n".join(parts)

# Pre-compute embeddings
tool_texts = [tool_to_text(t) for t in TOOL_LIBRARY]
tool_embeddings = embedding_model.encode(tool_texts, convert_to_numpy=True)

def search_tools(query: str, top_k: int = 5):
    query_emb = embedding_model.encode(query, convert_to_numpy=True)
    similarities = np.dot(tool_embeddings, query_emb)
    top_indices = np.argsort(similarities)[-top_k:][::-1]
    return [{"tool": TOOL_LIBRARY[i], "score": float(similarities[i])} for i in top_indices]

# Meta-tool for Claude
TOOL_SEARCH_DEFINITION = {
    "name": "tool_search",
    "description": "Search for available tools that can help with a task. Returns tool definitions.",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Natural language description of what tool is needed"},
            "top_k": {"type": "number", "description": "Number of tools to return"}
        },
        "required": ["query"]
    }
}

def handle_tool_search(query: str, top_k: int = 5):
    results = search_tools(query, top_k)
    return [{"type": "tool_reference", "tool_name": r["tool"]["name"]} for r in results]
```

**Pitfalls**: Use `defer_loading: True` when adding discovered tools to preserve prompt caching; `tool_reference` content blocks require `advanced-tool-use-2025-11-20` beta.

---

## Pydantic Integration - Full Example

**Core Pattern**: Define Pydantic model matching expected tool input; validate in handler function.

**Key API Code**:
```python
# Tool definition
tools = [{
    "name": "save_note",
    "description": "A tool that saves a note with the author and metadata.",
    "input_schema": {
        "type": "object",
        "properties": {
            "note": {"type": "string", "description": "The content of the note."},
            "author": {"type": "object", "properties": {
                "name": {"type": "string"}, 
                "email": {"type": "string", "format": "email"}
            }, "required": ["name", "email"]},
            "priority": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3},
            "is_public": {"type": "boolean", "default": False}
        },
        "required": ["note", "author"]
    }
}]

# Pydantic validation
from pydantic import BaseModel, EmailStr, Field

class Author(BaseModel):
    name: str
    email: EmailStr

class Note(BaseModel):
    note: str
    author: Author
    priority: int = Field(ge=1, le=5, default=3)
    is_public: bool = False

def process_tool_call(tool_name, tool_input):
    if tool_name == "save_note":
        note = Note(
            note=tool_input["note"],
            author=Author(name=tool_input["author"]["name"], email=tool_input["author"]["email"]),
            priority=tool_input.get("priority", 3),
            is_public=tool_input.get("is_public", False)
        )
        return {"success": True, "message": "Note saved successfully!"}
```

**Pitfalls**: Pydantic expects dict keys; handle `tool_input.get()` for optional fields with defaults.

---

## Context Engineering - Compaction vs Clearing vs Memory

**Core Pattern**: Three complementary strategies:
1. **Compaction**: Summarize entire conversation when tokens exceed threshold
2. **Tool clearing**: Drop old `tool_result` blocks, keep `tool_use` records
3. **Memory**: External persistence via `/memories` directory

**Key API Code**:
```python
# Compaction edit
context_management = {
    "edits": [{
        "type": "compact_20260112",
        "trigger": {"type": "input_tokens", "value": 150_000},
        "instructions": "Summarize, preserve key decisions, wrap in <summary></summary>"
    }]
}

# Tool clearing edit
context_management = {
    "edits": [{
        "type": "clear_tool_uses_20250919",
        "trigger": {"type": "input_tokens", "value": 30_000},
        "keep": {"type": "tool_uses", "value": 2},
        "clear_at_least": {"type": "input_tokens", "value": 10_000}
    }]
}

# Memory tool (handled by model)
memory_tool = {"type": "memory_20250818", "name": "memory"}
```

**Pitfalls**: Clearing must come after thinking clearing; memory requires `memory_20250818` beta; compaction loses verbatim detail.

---

## Minimal Reproducible Patterns

### Basic Tool Loop
```python
from anthropic import Anthropic
client = Anthropic()
tools = [{"name": "calculator", "description": "...", "input_schema": {...}}]

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1000,
    messages=[{"role": "user", "content": "Calculate 15 * 23"}],
    tools=tools
)

if response.stop_reason == "tool_use":
    tu = next(b for b in response.content if b.type == "tool_use")
    result = str(eval(tu.input["expression"]))  # sanitize in prod
    final = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=1000,
        messages=[{"role": "user", "content": "Calculate 15 * 23"}],
        tools=tools
    )
```

### Tool Choice Forcing
```python
# Force tool use (Haiku only)
response = client.messages.create(
    model="claude-haiku-5-5",
    messages=[{"role": "user", "content": "Analyze sentiment"}],
    tools=[sentiment_tool],
    tool_choice={"type": "tool", "name": "print_sentiment_scores"}
)

# Any tool from list
response = client.messages.create(
    model="claude-sonnet-5-5",
    messages=[{"role": "user", "content": "Help"}],
    tools=tools,
    tool_choice={"type": "any"}
)
```

### Compact Before Threshold
```python
THRESHOLD = 5000
for msg in runner:
    if msg.stop_reason == "tool_use" and msg.usage.input_tokens > THRESHOLD:
        runner.compact_before_next_turn()
    # Process normally...
```