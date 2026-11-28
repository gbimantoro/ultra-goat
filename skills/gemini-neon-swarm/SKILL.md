---
name: gemini-neon-swarm
description: "Set up a Gemini 4 Neon agent swarm harness and cost model."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [gemini, neon, swarm, agent-team, orchestrator, adk, antigravity, claude-code, multi-agent]
---

# Gemini 4 Neon Swarm

Run Gemini 4 Neon the way it was built to run: as the **boss of a team**, not a
chatbot. Google's own numbers: the same model scores **12.8% on SWE-bench alone
and 39.0% inside its team harness** — same weights, ~3x. "Prompting is now
staffing": you write an org chart (who plans, who types, who checks, what
"done" means), not a better prompt.

The core lever is the **harness**: a high-judgment **Orchestrator** (Neon)
directs parallel cheap **workers** (Hydrogen) and a **different-model verifier**
that re-checks paths, line numbers, and tests so it does not share the workers'
blind spots.

## The org chart (who does what)

| Seat | Model | Job |
|------|-------|-----|
| Planner / Orchestrator | **Gemini 4 Neon (High)** | reads repo, writes briefs, repairs the plan when a worker stalls, signs off |
| Workers / Executor | **Gemini 4 Hydrogen** | one scoped job each, own working copy, sleeps free until mentioned |
| Verifier | **a DIFFERENT model, fresh context** | checks paths, line numbers, tests; must not share workers' blind spots |
| Research / media | **gemini-api CLI** | deep research, images, video, voice, music — any agent with a shell can call it |

Casting rules (from real runs — do not let Neon lead implementation):
- Neon **writes and reviews well** and follows negative instructions (one test: 21 valid findings, 5 minor, 0 wrong on code review).
- Neon is **worse at architecture**: 10 of 72 claims wrong on architecture questions → let another model lead implementation.
- A **third, different lab** plays the user/playtester (should not have read the plan).
- **Not** the only model for 3D/shader-heavy work (weak 3D output; good swarm 3D demos had a human-specified look).

## The 8 steps

### 1. Pick your seat (how you pay)
Four doors; the one you pick decides billing. All read the same `.agents/` folder + `AGENTS.md`, so you can add seats later without redoing anything.
- **Antigravity app / `agy` CLI** — bills against Google **AI Pro / Ultra** quota. App = easiest to see a swarm; CLI = for a server/SSH.
- **T3 Code** — drives the Antigravity runtime over **ACP**; also uses the subscription. Runs Claude Code + Codex + Antigravity side by side.
- **Gemini API** — per-token (paid API key; the route for Workspace accounts that can't buy AI Pro).
- **ADK** — per-token; for shipping the team as code.

`/swarm` works on all plans — learn the workflow on free-tier models, then flip the Orchestrator to Neon on upgrade.

### 2. Set the brain: Orchestrator + thinking level
The single most important setting is choosing **`Orchestrator · Gemini 4 Neon High`** in the model picker (not a prompt). Orchestrator runs Neon (planner) + Hydrogen (executor) in one session; when Hydrogen hits friction it hands back to Neon to inspect, repair, and resume. You get Neon's judgment on decisions and Hydrogen's price on keystrokes.
- Change the pair in **Settings → Models → Orchestrator Settings**. Planner options: Neon (default), Carbon, Argon, Claude Opus 5.5. Executor: Hydrogen (default), Claude Sonnet 5.5. Leave defaults the first week; swap planner to Carbon only for multi-day long-horizon work.
- Thinking levels: **low / medium / high (default) / xhigh**. The old `thinking_budget` / `MINIMAL` knobs are gone — sending them to the API now returns **HTTP 400** (delete them when migrating from Gemini 3.x).
- Cost curve (relative to low = 1x): 1x / 2.5x / 5x / **8.6x**. high→xhigh costs ~+72% per task for +4.3 Terminal-Bench Science, +1.1 FrontierCode, +0.1 AutomationBench, and **−5.4 on GDP.pdf** (diminishing/negative). Use the Google DeepMind rule: High for judgment, xhigh only when genuinely stuck.

### 3. Write the team into `.agents/`
A swarm without written rules re-learns the repo every run. Antigravity loads **`AGENTS.md` + `GEMINI.md`** from the repo root and parent folders, plus everything in **`.agents/`** (scans **one level deep**). Personal defaults go in `~/.gemini/config/`.
- Subagents live at **`.agents/agents/<name>/agent.md`** (or alongside helper files). Format = YAML frontmatter + system prompt. Only `name` and `description` are required.
- Other fields: `mainAgent` / `subagent` (where it can be used), `mcpServers`, and `commandExecutionPolicy` = `off | auto | eager | sandbox` (default **sandbox**). Keep workers on sandbox until you trust them.
- Briefs always have **three parts**: what the worker **owns**, what it **must not touch**, and when it is **done**. Write `AGENTS.md` in the same shape so every brief inherits it.
- The **verifier agent is the one that pays for itself** — create `.agents/agents/verifier.md` first.
- Verify: Open **Customizations** → your agents appear under Agents → type `@verifier check README.md`; it should answer in its own context.

### 4. Run your first verified `/swarm`
Type `/swarm`, press Tab, then describe the work as **separate numbered tracks + a verifier**. The conversation becomes `@coordinator`. It inspects the repo (~1 min), spawns named workers, and posts a public brief to each on a shared board. **Standing-by workers burn no tokens.** Watch the board, not twelve chat tabs.
- **Your first swarm must be read-only** (do not let it edit anything).
- Template shape that works: numbered tracks, read-only, each track names its files + output format, and the verifier checks paths and lines, returning **one ranked summary**.
- After it looks right, give it ownership (feature swarm). **Run the verifier on a different model** for a second opinion that does not share the workers' blind spots.

### 5. Mix labs inside T3 Code
Best Neon setups don't use Neon for everything. T3 Code runs each lab's native harness side by side (Claude Code, Codex, Antigravity via the official ACP agent).
- Connect: **Settings → Providers → enable Antigravity → install runtime** (Antigravity 1.5+, 1.5.12 recommended, ~1.25 GiB) → sign in (Google account / Gemini Enterprise / Gemini API key / Agent Platform-Vertex) → pick Neon (thinking-level selector sits beside it).
- Native commands pass through (`/plan`, `/compact`, `/goal`); skills load from `.agents/skills` (same folder as step 3).
- Working cast: **Planner+reviewer = Neon High** (run on every PR); **bulk implementation = Hydrogen via Orchestrator or your Claude seat**; **playtester = a different lab that did not read the plan**; **3D/shader = not Neon-only**.

### 6. Give every agent Gemini's tools
- **Nov 23:** the Gemini API accepts **video, audio, and documents as function results**. A UI subagent can record a bug as an mp4 and return it as the tool result; Neon watches the clip instead of reading a description. Same for a call recording, a `.docx` spec, a spreadsheet tab.
- **Nov 24:** the open-source **`gemini-api` CLI** (v0.5.0) went viral — your Claude Code / Codex agent can call Gemini's whole media stack from its shell.
- **Rule that makes it work:** keep the media **inside the tool result**. Do not re-paste it as a new user turn, or you break the function-call chain.
- `gemini-api` is stateless by design: your agent owns the plan/context; it just makes the call and returns a file path or interaction ID. Paste the README block into `AGENTS.md` / `CLAUDE.md` / `.cursorrules` so agents know it exists.

### 7. Ship the team as code with ADK
Antigravity is for running the team for yourself. When it must run for others (Slack bot, nightly job, API), rebuild the same graph in **ADK 2.0** and deploy to **Cloud Run**. Model roles stay the same; a conditional edge sends rejected work back.
- **Interactions API** (smallest handoff): Neon plans, then Hydrogen picks up the same thread via `previous_interaction_id` (no re-sending the plan).
- **ADK 2.0 workflows** = edges between nodes: a **tuple** fans out, a **JoinNode** waits for every branch (hands the next node a dict keyed by node name), and a **dict of routes** makes an edge conditional. Loops are allowed as long as the edge back is conditional.
- An **Agent node defaults to `mode="single_turn"`** — it does not see the previous conversation (exactly what you want for workers: a clean brief, no leftover context). To drive a real Antigravity agent from ADK, use `AntigravityAgent` in `google.adk.labs.antigravity`.

### 8. (Optional) Motion design studio
The most-shared Neon demos are **videos written as code**: a single HTML file with Canvas / Three.js / WebGL rendered to frames. A film written as code can be **verified like code** (duration, beats on cuts, no audio clipping). Save the brief as `film/brief.md` first, then run it as a swarm.
- Pattern to steal: give the team a goal + a verifier and it **builds its own tools** (one run decided an image needed depth, fetched Depth Anything V2 Large, ran it locally, and built the layers — nobody told it to).
- Brief pitfall: Neon defaults to its own gradients when you give it none. Put **brand tokens and beat timings in the brief**.

## Cost model (the rule that saves money)
Per-token price lies about per-answer price: Neon **thinks a lot** (SimpleBench: 2,385 output tokens/question vs Opus 5.5's 575) — a full run cost **$7.99 on Neon vs $2.74 on Opus 5.5** despite Neon's lower list price.
- **Subscription** (Antigravity app / `agy` / T3 Code): Google AI Pro **$19.99/mo**; the flat plan absorbs thinking tokens (why xhigh "feels" free). A swarm burns **4x–5x the quota** of one agent — you can run out mid-run.
- **Neon (API):** **$3.00 in / $15.00 out per 1M tokens**, cached input **$0.15** (95% discount). Implicit caching kicks in at **4,096+ tokens** — keep `AGENTS.md` + briefs at the **top of the prompt and stable**.
- **Hydrogen (API):** $1.50 in / $7.50 out, cached $0.075 (your workers).
- **Carbon (API):** intro $2 / $10 through Nov 30, then **$4 / $20 from Dec 1** — if you prototyped on Carbon this month, re-check the bill next week.
- **The split:** Neon **High** for planning + review (tokens buy judgment), **volume on Hydrogen**, **xhigh only the evening you're stuck.** On High, Neon costs **32% less per task than Carbon**.

## 20 repos a Neon swarm should read first
Verified against GitHub (stars as of capture). Start with **3, not 20**: `gemini-cli` (talk to), `adk-python` (build with), `agent-skills` (workers).

**Talk to / core CLI**
| Repo | ★ | What |
|------|----|------|
| `google-gemini/gemini-cli` | 109k | open-source agent that puts Gemini in your terminal |
| `google-gemini/gemini-api-cli` | 4.3k | experimental CLI for the Gemini API (the `gemini-api` tool) |
| `google-gemini/cookbook` | 18k | official examples and guides for the Gemini API |
| `google-gemini/gemini-skills` | 4.8k | skills for the Gemini API, SDK, model/agent interactions |

**Build the agents**
| Repo | ★ | What |
|------|----|------|
| `google/adk-python` | 22k | code-first Python toolkit to build/evaluate/deploy agents |
| `google/adk-recipes` | 10.7k | agent recipes, reference patterns, vertical plugins for ADK |
| `google/agents-cli` | 6.4k | CLI + skills that teach any coding assistant to build/deploy agents |
| `GoogleCloudPlatform/agent-starter-pack` | 6.6k | production-ready agent templates with CI/CD, eval, observability |

**Skills for the workers**
| Repo | ★ | What |
|------|----|------|
| `addyosmani/agent-skills` | 121k | production-grade engineering skills (Addy Osmani) |
| `google/skills` | 25k | agent skills for Google products and technologies |
| `google-labs-code/stitch-skills` | 13.8k | design skills for the Stitch MCP server (Agent Skills standard) |
| `google/elephant-goldfish-model` | 23.6k | "design with an elephant, review with a goldfish" |

**Run the swarm**
| Repo | ★ | What |
|------|----|------|
| `google/ax` | 14.9k | Agent Executor (AX) — open agentic orchestration runtime |
| `a2aproject/A2A` | 26.7k | open protocol that lets agents talk to each other |
| `google/agentmesh` | 1.7k | private network for agents: publish tools, find others, verify identity |
| `genkit-ai/genkit` | 6.6k | open-source framework for agentic apps (JS/Go/Dart/Python) |

**Tools they can hold**
| Repo | ★ | What |
|------|----|------|
| `ChromeDevTools/chrome-devtools-mcp` | 59.7k | Chrome DevTools for coding agents |
| `googleapis/mcp-toolbox` | 17k | open-source MCP server for databases |
| `google/langextract` | 39.4k | pull structured data from messy text, with source grounding |
| `google/mantis` | 2.8k | toolkit for agents to find, reproduce, patch vulnerabilities |

Tip from the post: paste the list into your harness and ask **which ones your project actually needs** — do not install all 20.

## Prompt pack (shapes to reuse)
Placeholders in angle brackets.
1. **Orchestrator kickoff** — first message in any repo; get a map before anything is touched.
2. **Read-only audit swarm** — numbered tracks, read-only, verifier checks paths+lines, one ranked summary.
3. **Feature swarm with ownership** — tracks that own files; name the "must not touch".
4. **Verifier system prompt** — check paths, line numbers, tests; flag wrong claims before sign-off.
5. **Worker brief** — owns / must-not-touch / done-means.
6. **Deep debugging** — one stubborn bug, not a swarm (traced 3.8s of a 6.3s worktree delay to a disk formatted for spinning drives).
7. **Landing page with Gemini media** — uses the `gemini-api` block from step 6.
8. **Motion film from a brief** — single code file, no external assets; save brief to `film/brief.md`.
9. **Read the result once** — make the verifier re-check the final output end to end.

## First evening (≈105 min)
1. **15 min** — install `agy` or the app, sign in, select **Orchestrator · Neon High**.
2. **10 min** — run prompt 1 on your main repo; read the map it gives back.
3. **25 min** — write `AGENTS.md` (commands, ownership, "done means") + `.agents/agents/verifier.md`.
4. **30 min** — run a read-only `/swarm` audit with 3 tracks; read only the final summary, then spot-check 2 findings by hand.
5. **15 min** — install `gemini-api`, paste the AGENTS.md block, ask for a Deep Research report on a competitor.
6. **10 min** — pick one audit finding and run a first writing swarm on it, verifier on a different model.

## Guardrails / pitfalls
- The **verifier must be a different model** than the workers — otherwise it shares their blind spots and adds nothing.
- Keep **media inside the tool result**; re-pasting as a user turn breaks the function-call chain.
- **Standing-by workers cost nothing** — spawn freely, but keep briefs scoped.
- For **API caching** to hit (4,096+ tokens, 95% discount), keep `AGENTS.md` + briefs **stable and at the top** of the prompt.
- **xhigh is 8.6x low** and can be *worse* on some benchmarks — reserve it for genuine blockers.
- Do **not** let Neon lead architecture/implementation; use it for planning + review and cast other labs for build/test.

## Sources
- Tweet + X article (2026-11-25): `@0xMovez` — "Gemini 4 Neon: Build an AI Agent team with the best Google model in 8 Steps".
- Tweet (2026-11-28): `@0xMovez` — "20 GitHub agent skills from Google engineers to turn your Neon /swarms into a full engineering team."
- Google's Neon launch (Nov 18, 2026); Gemini API media-as-tool-results (Nov 23, 2026); `gemini-api` CLI v0.5.0 (Nov 20/24, 2026).
