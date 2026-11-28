# Claude Capabilities Reference

## Classification

**What problem:** Categorize unstructured text into predefined labels when training data is limited, requiring explainable results and handling complex business rules.

**Recommended approach:** Progressive refinement starting with simple prompting → RAG (retrieval-augmented generation) → chain-of-thought reasoning.

**Key prompt patterns:**
- Structured XML tags: `<categories>...</categories>`, `<ticket>...</ticket>`, `<example>...</example>`
- Few-shot examples with `<query>` and `<label>` tags
- Stop sequences: `["</category>"]` for constrained output
- Chain-of-thought: `<scratchpad>...</scratchpad><category>Label</category>`

**Key API params:** `model`, `max_tokens=4096`, `stop_sequences`, `messages=[{role: "user", content: prompt}]`

**Pitfalls:** Similar categories cause confusion; random baseline at ~10% with 10 classes; need retrieval context for subtle distinctions.

**Snippet:**
```python
prompt = f"""
You will classify a customer support ticket into one of the following categories:
<categories>{categories}</categories>
Here is the customer support ticket:
<ticket>{ticket_text}</ticket>
Use these examples to help you classify the query:
<examples>{examples}</examples>
Respond with just the label between category tags.
"""
response = client.messages.create(
    model=MODEL, messages=[{"role": "user", "content": prompt}],
    stop_sequences=["</category>"], max_tokens=4096
)
```

---

## Content Moderation

**What problem:** Enforce written content policies against user-generated content (ads, listings, comments) with explainable, auditable decisions.

**Recommended approach:** 4-stage pipeline: (1) Define extraction schema, (2) Compile policy prose to rules via LLM, (3) Extract typed fields from content using structured outputs, (4) Pure rule engine evaluates decisions.

**Key prompt patterns:**
- Schema definition: JSON with field types, enums, descriptions
- Rule compilation: Map policy clauses to `when` (violation) and `scope` (WHERE applies)
- Extraction: XML tags for text and images; Pydantic schema for typed output
- Three-valued logic: `true/false/null` → `fired/clear/unknown` → `block/flag/approve/needs_review`

**Key API params:** `model=sonnet-5-5` for extraction, `output_config.format.json_schema` for structured outputs, `messages=[{role: "user", content: [...]}]` with mixed text/image blocks

**Pitfalls:** LLM might invent fields; compiler repair loop catches hallucinations via static validator; `null` fields route to human review.

**Snippet:**
```python
# Rule structure
{
    "id": "rule_5_1",
    "action": "block",  # or "flag"
    "scope": {"all": [{"field": "state", "op": "eq", "value": "NJ"}]},
    "when": {"not": {"field": "disclaimer_text", "op": "regex", "value": "1-800-GAMBLER"}}
}
```

---

## Contextual Embeddings

**What problem:** Improve retrieval quality when document chunks lack sufficient context in isolation, leading to irrelevant search results.

**Recommended approach:** Prepend Claude-generated siting context to each chunk before embedding; use prompt caching for cost efficiency.

**Key prompt patterns:**
- Document context: `<document>{full_doc}</document>`
- Chunk context: `<chunk>{chunk_text}</chunk>` → "Give a short succinct context to situate this chunk..."
- Embedding: `{context}\n\n{chunk_content}`

**Key API params:** `model=haiku-5-5`, `cache_control.type: "ephemeral"` for 90% discount, batch embedding with VOYAGE model

**Pitfalls:** Token limit truncation if contextualized chunks exceed embedding model limits; cache lasts 5 minutes so process documents sequentially.

**Snippet:**
```python
context_prompt = {
    "role": "user",
    "content": [
        {"type": "text", "text": f"<document>{doc}</document>",
         "cache_control": {"type": "ephemeral"}},
        {"type": "text", "text": f"<chunk>{chunk}</chunk>"}
    ]
}
response = client.messages.create(model=MODEL, messages=[context_prompt])
context = response.content[0].text
contextualized = f"{context}\n\n{chunk}"
```

---

## Knowledge Graph Construction

**What problem:** Answer multi-hop questions spanning multiple documents where no single source contains all facts (e.g., "who worked with people who worked on project X?").

**Recommended approach:** Extract entities and relations via structured outputs → resolve entity variants via LLM clustering → build NetworkX graph → serialize subgraphs for reasoning.

**Key prompt patterns:**
- Extraction schema: Pydantic model with `Entity(name, type, description)` and `Relation(source, predicate, target)`
- Entity resolution: Group aliases by descriptions to disambiguate
- Subgraph serialization: `(source) --[predicate]--> (target)` format
- QA prompt: "Answer using only the knowledge graph below. Cite the specific edges..."

**Key API params:** `model=haiku-5-5` for extraction (schema-constrained), `model=sonnet-5-5` for resolution/synthesis, `output_format=StructuredModel`

**Pitfalls:** Over-merging entities with similar descriptions; under-merging variant surface forms; need alias_map for evaluation scoring.

**Snippet:**
```python
EXTRACTION_PROMPT = f"""
Extract entities and relations from:
<document>{text}</document>
Entities: name, type, description. Relations: source, predicate, target.
"""
response = client.messages.parse(
    model="haiku-5-5",
    messages=[{"role": "user", "content": EXTRACTION_PROMPT}],
    output_format=ExtractedGraph
)
```

---

## Retrieval Augmented Generation (RAG)

**What problem:** Ground LLM responses in proprietary data when the model lacks knowledge of your specific domain.

**Recommended approach:** Chunk documents → embed with Voyage → cosine similarity search → augment prompt with top-k results → generate grounded response.

**Key prompt patterns:**
- Document wrapper: `<documents>{context}</documents>`
- Query marker: `<query>{user_query}</query>`
- Grounding instruction: "Be faithful to the underlying context..."

**Key API params:** `model=haiku-5-5` for generation, similarity threshold tuning (0.75 default), k=5-20 retrieved chunks

**Pitfalls:** Hallucinating when context doesn't contain answer; retrieval errors compound; need separate evaluation of retrieval vs end-to-end accuracy.

**Snippet:**
```python
def answer_query(query, db, k=5):
    results = db.search(query, k=k)
    context = "\n".join(r["metadata"]["text"] for r in results)
    prompt = f"""
    <context>{context}</context>
    <query>{query}</query>
    Answer faithfully using only the context above.
    """
    return client.messages.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
```

---

## Summarization

**What problem:** Condense long documents into key points while preserving important details and maintaining structured, parseable output.

**Recommended approach:** Multi-shot prompting with examples → guided summarization with specific sections → chunked meta-summarization for very long texts.

**Key prompt patterns:**
- Tag wrapper: `Wrap your entire summary in <summary></summary> tags`
- Stop sequence: `["</summary>"]`
- Guided structure: "Provide summary in bullet points under each category"
- Few-shot examples with `<original>` and `<summary>` tags

**Key API params:** `model=sonnet-5-5`, `max_tokens=8192`, stop sequences for output parsing, `system` prompt for persona ("legal analyst")

**Pitfalls:** Inconsistent output format without examples; losing important details; parsing errors on unstructured responses.

**Snippet:**
```python
prompt = f"""
Summarize the following legal document. Focus on:
1. Parties involved
2. Main subject matter
3. Key terms and conditions
4. Important dates or deadlines

Document:
{text}

Wrap entire summary in <summary></summary> tags.
"""
response = client.messages.create(
    model="sonnet-5-5", max_tokens=8192,
    system="You are a legal analyst...",
    messages=[{"role": "user", "content": prompt}],
    stop_sequences=["</summary>"]
)
```

---

## Text to SQL

**What problem:** Enable non-technical users to query databases via natural language, handling complex schema relationships.

**Recommended approach:** Schema introspection → few-shot examples in prompt → chain-of-thought reasoning for complex queries → RAG for large schemas.

**Key prompt patterns:**
- Schema presentation: `<schema>{table_info}</schema>`
- Query input: `<query>{natural_language}</query>`
- Thought process: `<thought_process>step by step reasoning</thought_process>`
- SQL output: `<sql>SELECT ...;</sql>`

**Key API params:** `model=sonnet-5-5`, `<sql>` tags with stop sequence, examples for consistent formatting

**Pitfalls:** SQL syntax errors; incorrect table/column references; JOIN complexity; need to handle ambiguous column names.

**Snippet:**
```python
prompt = f"""
You are an AI assistant that converts natural language queries into SQL.
<schema>{schema_info}</schema>
<examples>
<query>List all employees in HR.</query>
<sql>SELECT name FROM employees WHERE dept='HR';</sql>
</examples>
<query>{user_query}</query>
Within <thought_process> tags explain your reasoning.
Then provide SQL in <sql> tags.
"""
response = client.messages.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
sql = extract_between_tags(response, "<sql>", "</sql>")
```

---

## Frontend Aesthetics

**What problem:** Avoid generic "AI slop" designs; generate distinctive, polished frontends with creative typography, color, and motion.

**Recommended approach:** Explicitly guide design dimensions in system prompt; reference concrete inspirations; avoid common defaults.

**Key prompt patterns:**
- System prompt with `<frontend_aesthetics>` section
- Typography guidance: Specific font recommendations (JetBrains Mono, Playfair Display, Clash Display)
- Color guidance: Cohesive palettes, CSS variables
- Motion guidance: Page load animations, staggered reveals
- Background guidance: Gradients, geometric patterns

**Key API params:** `model=sonnet-5-5`, `max_tokens=64000` for full HTML, system prompt with aesthetics section

**Pitfalls:** Defaulting to Inter/Arial; predictable purple gradients; cookie-cutter layouts; convergence on Space Grotesk across generations.

**Snippet:**
```html
<frontend_aesthetics>
Avoid generic, "AI slop" outputs. Make creative, distinctive frontends.
Focus on:
- Typography: Use Bricolage Grotesque, Obviously, or similar distinctive fonts
- Color: Dominant colors with sharp accents, not evenly-distributed palettes
- Motion: One well-orchestrated page load with staggered reveals
- Backgrounds: Layered gradients, geometric patterns for atmosphere
- Never use: Inter, Roboto, Arial, or purple gradients on white
</frontend_aesthetics>
```