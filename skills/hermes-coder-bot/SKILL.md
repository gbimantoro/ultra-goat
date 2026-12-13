---
name: hermes-coder-bot
description: "Build a Hermes coder profile: plan, kanban, test, merge."
version: 1.0.0
author: learned from Wanderloots, \"How I Give Hermes Coding Powers\" (2026-11-20)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hermes, coding-agent, profiles, docker, kanban, delegation, workflow, testing]
    related_skills: [hermes-agent, codex, claude-code]
---

# Hermes Coder Bot — Plan → Kanban → Test → Merge

## When to Use
Use when the user wants a dedicated/standing Hermes coding bot: a separate agent profile for software work, isolation via a Docker sandbox, delegation to a coding CLI (Codex/Claude Code/etc.), or a plan → build → test → merge pipeline with human gates. Also use when reproducing the Wanderloots "Hermes coding powers" setup.

Pattern: one persistent Hermes profile ("coder") acts as the stable orchestrator and runs the SAME fixed workflow for every feature, while the actual implementation is delegated to a swappable coding CLI (Codex, Claude Code, Antigravity, OpenCode, …). When the "best coding agent" changes, you re-auth a new CLI — the workflow, board shape, and gates stay.

Source video: https://youtu.be/BDdy1MamCfE — companion article: https://www.patreon.com/wanderloots/posts/build-hermes-for-175843670. Hermes mechanics below verified against the `hermes-agent` skill + official docs (2026-12-13).

## 1. Create the profile
- `hermes profile create coder` — create FRESH, don't `--clone`: the coder gets a deliberately curated skill set, not a copy of the default profile's habits.
- Edit the profile's `SOUL.md` (`~/.hermes/profiles/coder/SOUL.md`): keep the default working-style section, ADD a coding section that pins the standing workflow — plan → build → test locally → push PR → deploy preview → test live → human review → merge.
- Why: the plan doc + SOUL.md are the contract; the coder must behave identically every run, and a human must see the gate list before anything runs.

## 2. Sandbox it (Docker terminal backend)
- `hermes -p coder config set terminal.backend docker` (profile config lives at `~/.hermes/profiles/coder/config.yaml`).
- Verified config keys in the profile `config.yaml`:
  ```yaml
  terminal:
    backend: docker
    docker_volumes:
      - "~/coding-projects:/workspace/projects"   # git repos the coder works on
      - "~/hermes-saved:/workspace/saved"         # persistent tool mount
    docker_forward_env:
      - "GITHUB_TOKEN"
  ```
  `container_persistent: true` (default) = one long-lived container per agent; `delegate_task` children share the parent's container. Skills dir + skill credential files are auto-mounted read-only.
- Install ALL CLIs (gh, the coding CLI, the test tool) into the persistent `saved` mount. Why: sandbox containers get reset; anything installed outside the mount (including auth state) dies with it.
- If the delegated CLI spawns its OWN nested sandbox (Codex does), the Hermes container needs extra Docker permissions — the companion article ships a permissions file for this. Review it before applying; it weakens the isolation you just built.
- Hard rule: edit the profile `config.yaml` OUTSIDE the coder session (its terminal already runs in Docker and can't see the host file), then `hermes -p coder gateway restart` (or `/restart` in a coder gateway chat).
- Verify after restart: ask the coder "what is our working environment and how do we operate on coding projects?" — confirm the mounts are visible and the workflow comes back from SOUL.md.

## 3. Equip the environment (in the coder session, into the saved mount)
- GitHub CLI: install into the saved folder; `gh auth login` via device-code flow (the code prints in the container session — paste it on any device); `gh repo clone` projects into /workspace.
- Coding CLI: use the official Hermes skill for it (e.g. the `codex` skill) for install + auth; then run a READ-ONLY sandbox check ("run a read-only check and answer with the exact value only") to prove the nested sandbox works BEFORE any real work.
- Test tool (any: TestSprite, Playwright, …): install into the saved folder + store its API key outside the container image.
- Repo root `AGENTS.md`: short boot instructions (how to run, how to test, where things live) so every worker session starts correctly.

## 4. Learn the test skill
- Run `/learn` on the test tool's docs/guide to produce a reusable "app testing" skill: smoke tests, verifying local or deployed changes, interpreting results — and build in "requires my explicit approval before every run" (human-in-the-loop).
- Why: a learned skill loads only when relevant and encodes the exact regression procedure, instead of re-deriving it per session.

## 5. Per-feature workflow
1. **Plan** — in a project session: `/plan <feature request>` → markdown implementation plan (goal, context, architecture, step tasks, tests). Review it; nothing executes. Keep the plan file as the single source of truth for the feature.
2. **Kanban** — create a board for the project; set orchestrator + default assignee = coder; use MANUAL orchestration (auto-decompose off) when one agent should drive. Ask: "turn the plan into kanban cards and show me the board before starting." Link cards parent→child so they run in sequence (children wait in `todo` until their parent is `done`).
   - Human approval = moving a card into Todo/Ready. Dispatcher ticks ~every 60s; the dashboard "Nudge dispatcher" runs a tick immediately.
   - Model per card can be switched (incl. local models) to match task complexity/cost. Each card's context is isolated like a subagent — the main session doesn't bloat (video: ~290k tokens across a whole feature with zero compaction).
3. **Test — three layers, in order:**
   - Manual: start the app locally, click through the new feature, log bugs.
   - Automated local: run the learned test skill against the local build (agent-driven plain-English user journeys).
   - CI/deployed: push branch + open PR from the coder; hosting provider builds the PR preview; trigger the test tool on the preview URL (webhook or send-test-event); results comment on the PR.
   - Failure triage rule: on any failed test, decide "did the APP do the wrong thing, or did the TEST check the wrong thing?" — fix the app (a nameless close button is an accessibility gap → name it) or harden the test. Never skip, never merge red.
4. **Merge** — only after all three layers green: agent reviews the PR (conflict check vs base branch), a human confirms the merge (or explicitly delegates it), then verify the feature on the live deployed URL.

## Standing rules
- The coder never pushes to main directly: branch → PR → preview test → human merge, always.
- Every outward action (test-suite runs, merge, deploy) sits behind an explicit human gate.
- Swapping coding CLIs is a re-auth + read-only check, not a re-architecture.
- Config changes happen on the host, outside the sandboxed session; then restart the gateway and re-verify the environment from the agent's own mouth.
