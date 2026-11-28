# Claude API Cookbook - Misc Patterns Reference

## Prompt Caching

**Core Pattern**: Cache large context prefixes to reduce latency (>2x) and costs (up to 90%) for repetitive tasks. Two approaches:

1. **Automatic caching**: Add `cache_control={"type": "ephemeral"}` at top level of request
2. **Explicit cache breakpoints**: Place `cache_control` on individual content blocks for fine-grained control

**Key API Code**:
```python
# Single-turn automatic caching
response = client.messages.create(
    model=MODEL_NAME,
    max_tokens=1024,
    cache_control={"type": "ephemeral"},  # Enable caching
    messages=[{"role": "user", "content": book_content}]
)

# Multi-turn with automatic caching (breakpoint moves forward)
for question in questions:
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=1024,
        cache_control={"type": "ephemeral"},
        system=system_message,
        messages=conversation
    )

# Explicit cache breakpoints for fine-grained control
messages = [
    {
        "role": "system",
        "content": [{"type": "text", "text": system_msg, "cache_control": {"type": "ephemeral"}}]
    },
    {"role": "user", "content": [{"type": "text", "text": user_msg, "cache_control": {"type": "ephemeral"}}]}
]
```

**Cache Control Breakpoints**:
- Minimum cacheable length: ~512 tokens (model-dependent)
- Cache TTL: 5 minutes by default, 1-hour TTL at 2x base input price
- Pricing: Cache writes cost 1.25x base input, cache reads cost 0.1x base input (or less)
- Breakpoint limit: Up to 4 explicit + 1 automatic = 5 total

## Speculative Prompt Caching

**Core Pattern**: Warm cache while users type to reduce time-to-first-token (TTFT). Pattern:
1. User types → cache warming begins in background
2. User continues typing → warming completes
3. User submits → warm cache generates response

**Key API Code**:
```python
async def sample_one_token(client, messages):
    """Send a single-token request to warm up the cache"""
    args = copy.deepcopy(DEFAULT_CLIENT_ARGS)
    args["max_tokens"] = 1
    await client.messages.create(
        messages=messages,
        model=MODEL,
        **args,
    )

async def speculative_demo():
    # Start warming while user types
    cache_task = asyncio.create_task(sample_one_token(client, [initial_message]))
    await asyncio.sleep(3)  # Simulate typing time
    user_question = "What is the purpose of the BtShared structure?"
    await cache_task  # Ensure warming complete
    
    # Use pre-warmed cache
    cached_message = copy.deepcopy(initial_message)
    cached_message["content"].append(
        {"type": "text", "text": f"Answer: {user_question}"}
    )
    return await client.messages.stream(messages=[cached_message], ...)
```

**Cost Math**: Same context prefix is cached; only the summarization instruction is billed at full price for background updates.

## How to Enable JSON Mode

**Core Pattern**: Three techniques for reliable JSON output:
1. Prefill with `{"` to skip preamble (legacy Haiku 4.5 only)
2. Tag-and-stop-sequence for complex multi-part JSON
3. **Structured outputs**: Use `output_config.format` with JSON schema (recommended for current models)

**Key API Code**:
```python
# Technique 1: Prefill (legacy models only)
response = client.messages.create(
    model="claude-haiku-4-5",  # Only Haiku 4.5 accepts prefill
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Give me a JSON dict of athletes & sports."},
        {"role": "assistant", "content": "Here is the JSON requested:\n{"}  # Prefill
    ]
)

# Technique 2: Tags for extraction
response = client.messages.create(
    model=MODEL,
    max_tokens=1024,
    messages=[{"role": "user", "content": """
    Give athlete data in <athletes> tags, details in <details> tags.
    <athletes>{"LeBron": "basketball", "Serena": "tennis"}</athletes>
    """}]
)

# Technique 3: Structured outputs (current models) - RECOMMENDED
response = client.messages.create(
    model=MODEL,
    max_tokens=1024,
    messages=[{"role": "user", "content": "Extract athlete data"}],
    output_config={
        "format": {
            "type": "json",
            "schema": {
                "type": "object",
                "properties": {
                    "athletes": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "sport": {"type": "string"}
                            }
                        }
                    }
                }
            }
        }
    }
)
```

## Session Memory Compaction

**Core Pattern**: Proactively manage long-running conversation context. Two strategies:

1. **Traditional**: Compact after context threshold reached (user waits)
2. **Instant**: Background threading updates memory proactively (no wait time)

**SESSION_MEMORY_PROMPT Structure**:
```
## User Intent: Original request and refinements
## Completed Work: Actions successfully performed
## Errors & Corrections: Problems encountered
## Active Work: What was in progress
## Pending Tasks: Remaining items requested
## Key References: IDs, paths, values, context

Compression rules: Weight recent messages > omit pleasantries > preserve user corrections
```

**Key API Code - Instant Compaction**:
```python
class InstantCompactingChatSession:
    def __init__(self, system_message, context_limit=12000, 
                 min_tokens_to_init=7500, min_tokens_between_updates=2000):
        self.context_limit = context_limit
        self.min_tokens_to_init = min_tokens_to_init
        self.min_tokens_between_updates = min_tokens_between_updates
        self.session_memory = None
        self._lock = threading.Lock()
        self._update_thread = None

    def chat(self, user_message):
        if self.current_tokens >= self.context_limit:
            self.compact()  # Uses pre-built memory - instant
        
        self.messages.append({"role": "user", "content": user_message})
        # ... API call with cache_control on last user message
        
        if self._should_update_memory():
            threading.Thread(target=self._update_session_memory, daemon=True)
```

**Prompt Caching for Compaction Savings**: Background summarization reuses conversation prefix cache, reducing costs by ~80%.

## Using Citations

**Core Pattern**: Enable structured citations for document-based queries. Three document types:
- Plain text → char location format
- PDF → page location format  
- Custom content → content block location format

**Key API Code**:
```python
# Plain text documents with citations
documents = [
    {
        "type": "document",
        "source": {"type": "text", "media_type": "text/plain", "data": article_text},
        "title": "Help Article 1",
        "citations": {"enabled": True}
    }
]

response = client.messages.create(
    model=MODEL,
    max_tokens=2048,
    messages=[{"role": "user", "content": documents + [{"type": "text", "text": question}]}],
    system="You are a customer support bot..."
)

# Extract citations from response
for content in response.content:
    if hasattr(content, "citations") and content.citations:
        for citation in content.citations:
            print(f"Cited from {citation.document_title}: {citation.cited_text}")
```

**Citation Visualization**:
```python
def visualize_citations(response):
    citations_dict = {}
    citation_counter = 1
    
    for content in response.content:
        if content.type == "text" and hasattr(content, "citations"):
            text = content.text
            for citation in sorted(content.citations, key=lambda c: c.start_char_index if hasattr(c, 'start_char_index') else 0):
                if f"{citation.document_title}:{citation.cited_text}" not in citations_dict:
                    citations_dict[...] = citation_counter
                    text += f" [{citation_counter}]"
            # Build numbered reference list
    return f"{text}\n\n" + "\n".join(references)
```

## Metaprompt

**Core Pattern**: AI-generated prompt templates that solve the "blank page problem". Structure:
1. System prompt with multi-shot examples of good prompts
2. Task input → structured output
3. Extract `<Instructions>` block as the generated template

**Key API Code**:
```python
metaprompt = """Today you will be writing instructions to an eager, helpful, but inexperienced...

<Task Instruction Example>
<Task>Act as a polite customer success agent...</Task>
<Inputs>{$FAQ} {$QUESTION}</Inputs>
<Instructions>You will be acting as an AI customer success agent...
</Instructions>
</Task Instruction Example>
...more examples...
"""

response = client.messages.create(
    model=MODEL_NAME,
    max_tokens=8192,
    messages=[{"role": "user", "content": metaprompt.replace("{{TASK}}", task) + steering_instructions}]
)

# Extract the template
instructions = extract_between_tags("<Instructions>", response.text)[0]
variables = extract_variables(instructions)  # Finds {$VAR} patterns
```

**Response Steering**: Modern Claude models reject assistant-message prefill, so steer from user turn: "Start your response directly with the <Inputs> block."

## Admin API

**Core Pattern**: Programmatic organization management: invite users, create workspaces, audit API keys, create service accounts.

**Key API Code**:
```python
# Authenticate
if ADMIN_KEY:
    client = anthropic.Anthropic(api_key=ADMIN_KEY)
else:
    client = anthropic.Anthropic(profile="admin")

# Invite users
invite = client.beta.organization.invites.create(email="user@example.com", role="developer")

# Create workspace
workspace = client.beta.organization.workspaces.create(
    name="team-name",
    tags={"team": "research", "cost-center": "4711"}
)

# Audit API keys
for key in client.beta.organization.api_keys.list(status="active"):
    age = (now - key.created_at).days
    expires = key.expires_at or "never"
    flags = ["old"] if age > 90 else []
    if not key.expires_at: flags.append("no-expiry")

# Create service account for CI
service_account = client.beta.organization.service_accounts.create(
    name="ci-pipeline",
    description="Deploy pipeline"
)
```

**Credentials**: OAuth with `org:admin` scope OR Admin API key. Service accounts require OAuth.

## Batch Processing

**Core Pattern**: Process message batches asynchronously at 50% lower cost than individual requests.

**Key API Code**:
```python
# Create batch
batch_requests = [
    {
        "custom_id": f"q-{i}",
        "params": {
            "model": MODEL_NAME,
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": question}]
        }
    }
    for i, question in enumerate(questions)
]

response = client.beta.messages.batches.create(requests=batch_requests)
batch_id = response.id

# Monitor progress
while True:
    batch = client.beta.messages.batches.retrieve(batch_id)
    if batch.processing_status == "ended":
        break
    time.sleep(5)

# Process results
for result in client.beta.messages.batches.results(batch_id):
    if result.result.type == "succeeded":
        text = next(b.text for b in result.result.message.content if b.type == "text")
```

## Building Evals

**Core Pattern**: Evaluate model outputs via three grading methods:
1. **Code-based**: String matching/regex (fastest, most reliable)
2. **Human**: Manual scoring (slowest, most capable)
3. **Model-based**: LLM acts as grader (good balance)

**Key API Code**:
```python
# Code-based grading
def grade_completion(output, golden_answer):
    return output == golden_answer

# Model-based grading
def build_grader_prompt(answer, rubric):
    return f"""
    You will be provided an answer and a rubric...
    <answer>{answer}</answer>
    <rubric>{rubric}</rubric>
    First, think in <thinking> tags, then output 'correct' or 'incorrect' in <correctness> tags.
    """

def grade_with_llm(output, golden_answer):
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": build_grader_prompt(output, golden_answer)}]
    )
    return extract_between_tags("<correctness>", response.text)[0]
```

## Building Moderation Filter

**Core Pattern**: Prompt-based content classification using BLOCK/ALLOW categories.

**Key API Code**:
```python
def moderate_text(user_text, guidelines):
    prompt_template = f"""
    You are a content moderation expert. Classify as ALLOW or BLOCK:
    
    BLOCK CATEGORY:
    {guidelines['block']}
    
    ALLOW CATEGORY:
    {guidelines['allow']}
    
    User text: <user_text>{user_text}</user_text>
    Only output ALLOW or BLOCK.
    """
    
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt_template}]
    )
    return response.content[0].text.strip()
```

**Enhancement**: Add Chain of Thought with `<thinking>` tags for complex moderation decisions.

## Generate Test Cases

**Core Pattern**: Use LLM to generate synthetic test data for prompts with variables.

**Key API Code**:
```python
VARIABLES = extract_variables(prompt_template)  # Finds {{VAR}} patterns

def construct_variables_block(prompt_template):
    variables = extract_variables(prompt_template)
    output = ""
    for v in variables:
        output += f"<{v}>\n[a full, complete, value for the variable \"{v}\"]\n</{v}>\n"
    return output.strip()

synth_prompt = f"""
<Prompt Template>
{{{{PROMPT_TEMPLATE}}}}
</Prompt Template>

Your job is to construct a test case...
First, in <planning> tags, analyze the prompt template...
Then output a test case with full values in <variables> block.
"""

response = client.messages.create(
    model=MODEL_NAME,
    max_tokens=8000,
    messages=[{"role": "user", "content": synth_prompt}]
)
```

## How to Make SQL Queries

**Core Pattern**: Natural language to SQL translation using schema injection.

**Key API Code**:
```python
def ask_claude(query, schema):
    prompt = f"""
    Schema: {schema}
    
    Given this schema, output a SQL query to answer the question.
    Only output the SQL query and nothing else.
    
    Question: {query}
    """
    
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )
    
    sql = next(b.text for b in response.content if b.type == "text").strip()
    # Remove code fences if present
    return sql.removeprefix("```sql").removesuffix("```").strip()

# Execute
schema = "CREATE TABLE employees (id INT, name TEXT, dept TEXT, salary INT)"
sql = ask_claude("Names and salaries of Engineering department", schema)
results = cursor.execute(sql).fetchall()
```

## PDF Upload Summarization

**Core Pattern**: Process PDF content via base64 encoding.

**Key API Code**:
```python
import base64

with open("document.pdf", "rb") as f:
    pdf_data = base64.standard_b64encode(f.read()).decode("utf-8")

messages = [{
    "role": "user",
    "content": [
        {
            "type": "document",
            "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_data}
        },
        {"type": "text", "text": "Summarize this document."}
    ]
}]

response = client.messages.create(model=MODEL, max_tokens=4096, messages=messages)
summary = next(b.text for b in response.content if b.type == "text")
```

## Read Web Pages with Haiku

**Core Pattern**: Fetch web content via HTTP, summarize with Claude Haiku.

**Key API Code**:
```python
import requests

url = "https://example.com/article"
headers = {"User-Agent": "claude-cookbook/1.0"}
response = requests.get(url, headers=headers, timeout=30)

prompt = f"<content>{response.text}</content>Please summarize this web page content."

result = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=2048,
    messages=[{"role": "user", "content": prompt}]
)
```

## Sampling Past Max Tokens

**Core Pattern**: Continue truncated responses via assistant prefill (legacy Haiku 4.5 only; current models should use continuation prompts).

**Key API Code**:
```python
# Generate initial response
response = client.messages.create(
    model=MODEL,
    max_tokens=4096,
    messages=[{"role": "user", "content": "Write five 1000-word stories..."}]
)

# Continue with prefill (legacy only)
if response.stop_reason == "max_tokens":
    continuation = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        messages=[
            {"role": "user", "content": "Write five 1000-word stories..."},
            {"role": "assistant", "content": response.content[0].text}  # Prefill
        ]
    )
```

**Note**: Current models reject assistant prefill. Use "Continue exactly where you left off." for modern models.