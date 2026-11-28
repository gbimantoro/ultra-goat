# Claude API Production Operations Reference

## Cost & Latency Optimization

### Core Pattern: Pareto Frontier Optimization
Measure cost per *task* (not per token), establish quality bar via eval, optimize caching then inputs then outputs/models.

### Key API Code

**Prompt Caching (Auto & Explicit)**
```python
# Auto caching - breakpoint slides to end of system block
response = client.messages.create(
    model=MODEL,
    system=SYSTEM_PROMPT,
    messages=messages,
    cache_control={"type": "ephemeral"}  # Auto caching
)

# Explicit system breakpoint
response = client.messages.create(
    model=MODEL,
    system=[{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
    messages=messages,
)
# Cache write: 1.25x input rate for 5m TTL, 2.0x for 1h TTL
# Cache read: 0.10x input rate (models 5.5)
```

**Batch API (50% off, 24h SLA)**
```python
batch = client.messages.batches.create(
    requests=[
        {"custom_id": "task1", "params": {...}}
        for task in tasks
    ]
)
while client.messages.batches.retrieve(batch.id).processing_status != "ended":
    time.sleep(10)
# Usage has batch=True for cost calculation
```

**Effort Levels (adaptive thinking)**
```python
# Claude 3.5/5 models
client.messages.create(
    model="claude-opus-5-5",
    thinking={"type": "adaptive"},  # or {"type": "disabled"} for Haiku
    output_config={"effort": "low"},  # low|medium|high|xhigh|max
)
```

**Model Selection**
```python
# Haiku 5.5 fastest tokens (~581 tok/s) but fewer tokens to task
# Opus 5.5 slowest tokens (~153 tok/s) but most capable
# Fast mode: Opus 5.5 at 2.5x OTPS, 2x price

OPUS = "claude-opus-5-5"
SONNET = "claude-sonnet-5-5"
HAIKU = "claude-haiku-5-5"
# Pricing (Oct 2026): Opus $4/$20, Sonnet $2/$10, Haiku $0.10/$0.50 per 1M tokens
```

### Pitfalls
- Cache breaks on timestamp/Request ID in system prompt → move to user turn
- Model switching resets cache
- Changing `effort` invalidates cache (use per-message form on 5.5 models)
- Batch is single-shot, no tool loop

### Minimal Snippet
```python
# Cost-optimized agentic loop
for turn in range(1, max_turns+1):
    r = client.beta.messages.create(
        model=SONNET, thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        system=[{"type": "text", "text": SYSTEM_PROMPT, 
                 "cache_control": {"type": "ephemeral"}}],
        tools=TOOLS, messages=messages,
    )
    # Context editing at 150K to clear old tool results
    if input_tokens > 150_000:
        # Clear-tool-edits with betas
        ...
```

---

## Vision/Multimodal

### Core Pattern: Token-Efficient Vision
Downscale images to ~1280x720 (≈1,200 tokens). Use document type for PDFs. Use tool search deferral for many tools.

### Key API Code

**Image Input**
```python
message_list = [{
    "role": "user",
    "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64_string}},
        {"type": "text", "text": "Describe the visible damage."}
    ]
}]
```

**URL-based Image**
```python
import httpx
image_response = httpx.get(IMAGE_URL, follow_redirects=True)
IMAGE_DATA = base64.b64encode(image_response.content).decode("utf-8")
```

**Document/PDF Input**
```python
# PDF with both text and vision
messages = [{
    "role": "user",
    "content": [
        {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": base64_string}},
        {"type": "text", "text": "What's in this document?"}
    ]
}]
# Max 100 pages per request
```

**Multiple Images**
```python
message_list = [{
    "role": "user",
    "content": [
        {"type": "image", "source": {...}},  # Image 1
        {"type": "image", "source": {...}},  # Image 2
        {"type": "text", "text": "Compare these images."}
    ]
}]
```

### Pitfalls
- Images tokenized by pixel area (~1 token per 28×28 patch)
- Larger images don't mean more information, just more cost
- Few-shot examples with images may not always work

### Minimal Snippet
```python
# Vision with tool use
from PIL import Image
thumb = photo.copy()
thumb.thumbnail((1280, 720))  # Downscale to ~1200 tokens

buf = io.BytesIO()
thumb.save(buf, format="JPEG")
image_b64 = base64.standard_b64encode(buf.getvalue()).decode()

response = client.messages.create(
    model=MODEL, max_tokens=1024,
    messages=[{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": image_b64}},
        {"type": "text", "text": "Is this bumper dented?"}
    ]}]
)
```

---

## Skills (Claude Skills System)

### Core Pattern: Progressive Disclosure
Skills load in 3 tiers: 1) Metadata (name+description, 64+1024 chars), 2) Instructions (<5k tokens), 3) Linked Files (scripts/templates). Claude discovers skills via `client.skills.list()` and loads on-demand.

### Key API Code

**Skill Directory Structure**
```
skill_name/
├── SKILL.md           # REQUIRED: YAML frontmatter + instructions
├── *.md               # Additional .md files (all loaded)
├── scripts/           # Optional: Python/JS executables
│   └── process.py
└── resources/         # Optional: templates, data files
    └── template.xlsx
```

**SKILL.md Format**
```yaml
---
name: financial-analyzer
description: Analyze company financial health and calculate key ratios
version: 1.0.0
author: your-org
---

## Instructions

You are a financial analyst expert. When using this skill:
- Calculate ROE, P/E, Current Ratio, Debt-to-Equity
- Provide industry context
- Output results in JSON format

## Usage

Use the code_execution tool to run Python scripts from the scripts/ folder.
```

**Using Skills**
```python
# List Anthropic skills
skills = client.skills.list(source="anthropic")
# Returns: xlsx, pptx, pdf, docx, code_interpreter, web_search, etc.

# Create with custom skill
response = client.beta.messages.create(
    model=MODEL,
    max_tokens=4096,
    container={
        "skills": [
            {"type": "anthropic", "skill_id": "xlsx", "version": "latest"},
            {"type": "custom", "skill_id": "my-skill", "version": "latest"}
        ]
    },
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],
    messages=[{"role": "user", "content": "Create an Excel budget..."}],
    betas=["code-execution-2025-08-25", "files-api-2025-04-14", "skills-2025-10-02"]
)
```

### Pitfalls
- `container` param only in beta API (`client.beta.messages.create()`)
- MUST include `code_execution` tool when using Skills
- Skills cannot have duplicate display names
- Cache hits inside batch are best-effort (concurrent requests)

### Minimal Snippet
```python
# Create Excel with xlsx skill
response = client.beta.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4096,
    container={"skills": [{"type": "anthropic", "skill_id": "xlsx", "version": "latest"}]},
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],
    messages=[{"role": "user", "content": "Create budget spreadsheet with income, expenses, and bar chart"}],
    betas=["code-execution-2025-08-25", "files-api-2025-04-14", "skills-2025-10-02"]
)
# Download: extract file_id from response and use Files API
```

---

## Extended Thinking

### Core Pattern: Adaptive Reasoning Control
Use `thinking={"type": "adaptive"}` (default) with `output_config={"effort": "low|medium|high|xhigh|max"}`. Thinking tokens count toward max_tokens and cost.

### Key API Code
```python
# Basic adaptive thinking
response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},  # "omitted" is default
    output_config={"effort": "xhigh"},
    messages=[{"role": "user", "content": "Solve complex problem..."}]
)

# Streaming with thinking
with client.messages.stream(
    model=MODEL, max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},
    output_config={"effort": "high"},
    messages=messages
) as stream:
    for event in stream:
        if event.type == "content_block_delta":
            if event.delta.type == "thinking_delta":
                print(event.delta.thinking, end="")  # Summary appears
```

### Pitfalls
- Use `output_config.effort`, NOT legacy `budget_tokens` (returns 400 error on 5.x models)
- Non-default temperature/top_p/top_k rejected on Sonnet 5.5
- Thinking tokens + output tokens both count toward max_tokens
- Haiku 5.5 only model with `thinking: {"type": "disabled"}`

### Minimal Snippet
```python
# Per-turn effort on Opus 5.5
messages = []
for n, cid in enumerate(SESSION):
    if label == "after" and n == 4:  # Raise effort for hard claim
        messages.append({"role": "system", "content": [], "output_config": {"effort": "high"}})
    messages.append({"role": "user", "content": claim_file(cid)})
    r = client.beta.messages.create(
        model=OP, max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "low" if label == "after" else "high"},
        system=SESSION_SYSTEM, tools=TOOLS, messages=messages
    )
```

---

## Observability & Evals

### Core Pattern: Opentelemetry Spans + Task Budgets
SDK emits CLIENT spans per request; API emits SERVER spans for model runs, tools, compaction. Task budgets pace the model to finish within time limits.

### Key API Code

**OpenTelemetry Setup**
```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

provider = TracerProvider(resource=Resource.create({"service.name": "otel-app"}))
memory_exporter = InMemorySpanExporter()
provider.add_span_processor(SimpleSpanProcessor(memory_exporter))
if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
trace.set_tracer_provider(provider)
```

**Task Budget**
```python
# Budget pacing
response = client.messages.create(
    model=MODEL,
    max_tokens=64000,
    thinking={"type": "adaptive"},
    output_config={
        "effort": "max",
        "task_budget": {"type": "tokens", "total": 3_000_000}
    },
    context_management={
        "edits": [{
            "type": "compact_20260112",
            "trigger": {"type": "input_tokens", "value": 200_000},
            "instructions": "Restate original question verbatim in <original_question></original_question> tags..."
        }]
    },
    messages=messages
)
```

**Usage/Cost API**
```python
# Admin API key: sk-ant-admin...
admin_url = "https://api.anthropic.com/v1/organizations"
headers = {"anthropic-version": "2023-06-01", "x-api-key": admin_key}

# Usage report
params = {
    "starting_at": "2024-01-01T00:00:00Z",
    "ending_at": "2024-01-02T00:00:00Z",
    "bucket_width": "1d",
    "group_by[]": ["model", "workspace_id"]
}
response = requests.get(f"{admin_url}/usage_report/messages", headers=headers, params=params)
```

### Pitfalls
- API spans arrive at OTLP destination, not in-process
- `traceparent` header must propagate through your system (W3C format default)
- Content mode: `metadata_only` (default) vs `content` (includes prompts/responses)
- Max content per span: 750KB in SDK, configurable via `traces.max_content_bytes`

### Minimal Snippet
```python
# Full trace with compaction
with tracer.start_as_current_span("agent_loop"):
    r = client.beta.messages.create(
        model=SONNET,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium", "task_budget": {"type": "tokens", "total": 500000}},
        context_management={
            "edits": [{"type": "compact_20260112", "trigger": {"type": "input_tokens", "value": 150000}}]
        },
        cache_control={"type": "ephemeral"},
        messages=history
    )
# Check usage
print(f"Input: {r.usage.input_tokens}, Output: {r.usage.output_tokens}")
print(f"Cache Read: {getattr(r.usage, 'cache_read_input_tokens', 0)}")
```

---

## Evals

### Core Pattern: Model-as-Judge F1 Grading
Use fixed grader model (e.g., Opus 4.6) with consistent prompt format. Extract `<result>` tags for evaluation.

### Key API Code

**Agentic Search Loop**
```python
TOOLS = [
    {"type": "code_execution_20260521", "name": "code_execution"},
    {"type": "web_search_20260318", "name": "web_search", "max_uses": 10000,
     "allowed_callers": ["code_execution_20260521"], "response_inclusion": "excluded"},
    {"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": 10000,
     "allowed_callers": ["code_execution_20260521"], "response_inclusion": "excluded"},
]

response = client.beta.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=64000,
    thinking={"type": "adaptive"},
    output_config={"effort": "max", "task_budget": {"type": "tokens", "total": 3000000}},
    context_management={
        "edits": [{
            "type": "compact_20260112",
            "trigger": {"type": "input_tokens", "value": 200000},
            "instructions": "Restate original question in <original_question> tags..."
        }]
    },
    tools=TOOLS,
    messages=messages
)
```

**Grading**
```python
GRADER = "claude-opus-4-6"
grade_prompt = f"""
Question: <question>{question}</question>
Correct answer (type: {answer_type}): <correct_answer>{answer}</correct_answer>
Response: <response>{response}</response>

Extract <result> tag and compute precision/recall/F1.
Reply in exact XML format:
<evaluation>
  <explanation>one sentence</explanation>
  <correctness_details>
    <item answer="expected" correct="true|false"/>
  </correctness_details>
  <excessive_answers>
    <item>extra_if_any</item>
  </excessive_answers>
</evaluation>
"""
grade = client.messages.create(model=GRADER, max_tokens=1000, messages=[{"role": "user", "content": grade_prompt}])
```

### Pitfalls
- Server-tool rate limits separate from token limits
- `pause_turn` requires container persistence for multi-turn
- Always truncate pre-compaction history to avoid 32MB body limit
- Use streaming to prevent read-timeout on long responses

### Minimal Snippet
```python
def evaluate_sample(question, answer):
    r = sample(question)  # Agentic search loop
    grade = client.messages.create(
        model=GRADER, max_tokens=1000,
        messages=[{"role": "user", "content": f"""
Question: {question}
Correct answer: {answer}
Response: {r['text']}
Evaluate - is <result> correct? Output JSON with exact_match boolean.
"""}]
    )
    return json.loads(grade.content[0].text)
```

---

## Finetuning

### Core Pattern: JSONL Dataset + Bedrock Training
Dataset must be JSONL with `system` (optional) and `messages` arrays. User/assistant must alternate, user first, assistant last.

### Key API Code

**Dataset Format**
```json
{"system": "You respond in JSON", "messages": [
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "{\"result\": 4}"}
]}
```

**Bedrock Finetuning**
```python
import boto3
bedrock = boto3.client("bedrock")

bedrock.create_model_customization_job(
    customizationType="FINE_TUNING",
    jobName="my-finetune-job",
    customModelName="my-model",
    roleArn="arn:aws:iam::123:role/bedrock-role",
    baseModelIdentifier="arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-haiku-4-5-20251001-v1:0:200k",
    hyperParameters={
        "epochCount": "5",
        "batchSize": "4",
        "learningRateMultiplier": "1.0"
    },
    trainingDataConfig={"s3Uri": "s3://bucket/dataset.jsonl"},
    outputDataConfig={"s3Uri": "s3://bucket/output/"}
)
```

### Pitfalls
- Min 2 messages per line, must start with user, end with assistant
- Max 50K examples recommended for best results
- No extraneous keys allowed in JSON
- Model must be provisioned via Provisioned Throughput to serve

### Minimal Snippet
```python
# Quick finetune setup
import boto3, json

# Upload dataset
s3.upload_file("training.jsonl", bucket, "path/training.jsonl")

# Start job
bedrock.create_model_customization_job(
    customizationType="FINE_TUNING",
    jobName="my-job-20240101",
    customModelName="my-custom-model",
    roleArn=role_arn,
    baseModelIdentifier="arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-5-haiku-20241022-v2:0",
    trainingDataConfig={"s3Uri": f"s3://{bucket}/training.jsonl"},
    outputDataConfig={"s3Uri": f"s3://{bucket}/output/"}
)

# Check status
status = bedrock.get_model_customization_job(jobIdentifier="my-job-20240101")["status"]
```