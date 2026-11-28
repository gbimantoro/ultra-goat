# Measured Reclaim Yields — 58G root partition, Aug 2026

Real-world calibration from a single-machine cleanup pass (94% → 41% free, ~31 GB reclaimed total).
Environment: Ubuntu dev workstation running Hermes agent, AionUi (Electron), Docker snap, ML Python stacks, multiple AI CLIs.

## Pass 1 — caches & crash dumps (~22 GB)

| Item | Reclaimed | Notes |
|------|-----------|-------|
| AionUi Crashpad (user `~/.config` AND `/root/.config`) | **12.2 G** | Single biggest win. Both copies must go. Regrows over weeks. |
| `uv cache clean` (`~/.cache/uv`) | **7.4 G** | |
| journald vacuum to 200M | **4.0 G** | `sudo journalctl --vacuum-size=200M` |
| pip cache | **3.1 G** | |
| npm `_cacache` + `_npx` | **2.8 G** | |
| electron + node-gyp + root npm caches | ~0.34 G | |

## User-directed removal (~5.8 GB)

| Item | Reclaimed | Notes |
|------|-----------|-------|
| headroom-ai uv tool venv | **5.8 G** | Tool had pulled full torch+nvidia+triton stack. `uv tool uninstall headroom-ai` + remove stray `~/.local/bin/headroom`. Only on explicit user direction. |

## Pass 2 — services & logs (~9 GB)

| Item | Reclaimed | Notes |
|------|-----------|-------|
| Docker system prune (0 containers, idle daemon) | **2.2 G** | `sudo docker ps -a` verified empty first |
| bun install cache | **1.4 G** | Kept `~/.bun/install`, removed only `cache/` subdir |
| Rotated syslogs (syslog 753M + syslog.1 469M + older) | **1.3 G** | Active syslog truncated, rotated deleted |
| Stale lxd snap revision | ~0.5 G | `snap list --all \| grep disabled`; core20 skipped (in use by notion-desktop) |
| aionui-web-dev logs | **0.17 G** | Today's active log TRUNCATED (`truncate -s 1M`), old-day logs deleted. 168M→4.5M |

## Deliberately kept (verified in use)

- `~/.local/lib/python3.10/site-packages` torch/nvidia/triton stack (6.4 G) — powers docling/transformers skills
- Remaining uv tool venvs crewai/browser-use/deepagents-code/nano-pdf (~1.1 G)
- AionUi app + node_modules (~3.9 G, process running)
- Duplicate uv python 3.11.15 vs 3.11.16 (~90 M each; Hermes venv symlink resolves through alias dir — left intact after breakage incident)

## Incident log

Deleting `~/.local/share/uv/python/*` broke Hermes: `venv/bin/python` symlinks into `cpython-3.11-linux-x86_64-gnu/bin/python3.11`. Recovery: `uv python install 3.11` recreated versioned dir AND unversioned alias dir; `hermes --version` confirmed healthy. Full procedure in SKILL.md Pitfall #1.

## Post-cleanup verification results (all green)

`hermes --version` v0.20.4 · crewai 1.15.16 · python3 3.10.12 · AionUi webui RUNNING · df 24G used / 35G free (41%)
