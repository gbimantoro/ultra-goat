---
name: agentic-design-patterns
description: Agentic Design Patterns reference for AI agent building.
trigger: Use when working with AI agent design patterns, multi-agent systems, or agentic workflows.
---

# Agentic Design Patterns - Skill Reference

## Repository Overview
- **Source**: `https://github.com/evoiz/Agentic-Design-Patterns`
- **Book**: "Agentic Design Patterns" by Antonio Gulli (424 pages, 21 chapters + 7 appendices)
- **Local path**: `~/Agentic-Design-Patterns/`
- **Key files**: `Agentic_Design_Patterns_Complete.pdf`, `chapter_notebooks/` (60+ notebooks)

## Chapter Map (21 Patterns)

### Part One: Core Patterns (Chapters 1-7)
| Ch | Pattern | Key Concepts | Frameworks |
|----|---------|--------------|------------|
| 1 | **Prompt Chaining** | Sequential decomposition, LCEL | LangChain |
| 2 | **Routing** | Dynamic path selection | LangGraph, Google ADK |
| 3 | **Parallelization** | Concurrent processing | LangChain, Google ADK |
| 4 | **Reflection** | Self-improvement | LangChain, Google ADK |
| 5 | **Tool Use** | External capabilities | CrewAI, LangChain, Vertex AI |
| 6 | **Planning** | Strategic task mgmt | Deep Research API |
| 7 | **Multi-Agent** | Collaborative systems | CrewAI, Google ADK |

### Part Two: Advanced (Chapters 8-11)
| Ch | Pattern | Key Concepts | Frameworks |
|----|---------|--------------|------------|
| 8 | **Memory** | State persistence | LangGraph, Google ADK |
| 9 | **Learning** | Dynamic improvement | OpenEvolve |
| 10 | **MCP** | Standardized interfaces | Google ADK, FastMCP |
| 11 | **Goal Setting** | Objective tracking | Custom iteration |

### Part Three: Production (Chapters 12-14)
| Ch | Pattern | Key Concepts | Frameworks |
|----|---------|--------------|------------|
| 12 | **Exception Handling** | Error mgmt, fallback | Custom |
| 13 | **Human-in-the-Loop** | Human-AI collaboration | Customer support |
| 14 | **RAG** | Knowledge retrieval | LangChain, Vertex AI |

### Part Four: Enterprise (Chapters 15-21)
| Ch | Pattern | Key Concepts | Frameworks |
|----|---------|--------------|------------|
| 15 | **A2A** | Agent networking | Google ADK |
| 16 | **Resource Optimization** | Efficient usage | Code snippets |
| 17 | **Reasoning** | CoT, ToT, GoD, RLVR | CoT, DeepSearch |
| 18 | **Guardrails** | Safety, content policy | CrewAI, ADK |
| 19 | **Evaluation** | LLM-as-Judge | Gemini |
| 20 | **Prioritization** | P0/P1/P2 task mgmt | LangChain ReAct |
| 21 | **Exploration** | Autonomous learning | Agent Laboratory |

## Frameworks: LangChain/LangGraph, CrewAI, Google ADK, OpenRouter, FastMCP

## Quick Code Patterns

**Prompt Chaining**: `extraction_chain = prompt_extract | llm | StrOutputParser(); full_chain = {"specs": extraction_chain} | prompt_transform | llm | StrOutputParser()`

**Routing**: Use `RunnableBranch` with router chain outputting 'booker'/'info'/'unclear'

**Parallelization**: `RunnableParallel({"summary": c1, "questions": c2, "terms": c3, "topic": RunnablePassthrough()}) | synthesis_prompt | llm`

**CrewAI Multi-Agent**: `Agent(role=..., goal=..., backstory=...)` + `Task(...)` + `Crew(agents=[...], tasks=[...], process=Process.sequential)`

**LangGraph Memory**: `InMemoryStore(index={"embed": fn, "dims": 1536})` with `put(namespace, key, val)` and `search(namespace, query)`

**Guardrails**: Policy enforcer agent + Pydantic guardrail returning `compliance_status: compliant/non-compliant`

**LLM-as-Judge**: Structured rubric prompt → JSON with scores, rationale, feedback

## Learning Path: Ch 1-7 → Ch 8-14 → Ch 15-21 → Appendices