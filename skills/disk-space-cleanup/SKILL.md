---
name: disk-space-cleanup
description: Use when disk >85% or user asks to free space.
category: devops
tags: [disk-cleanup, storage, maintenance, linux, devops]
version: "1.1.0"
author: "Hermes"
license: "MIT"
metadata:
  hermes:
    tags: [disk-cleanup, storage, maintenance, linux, devops]
---

## When to Use
Disk pressure (df Use% > 85%) or explicit "remove unnecessary packages / free space" request. Also for recurring maintenance after heavy AI-tool usage (Electron apps, ML stacks, package caches).

## Ordered Workflow

1. **Measure first, always**: `df -h /` baseline, then top-down du scans (each level sorted):
```bash
sudo du -xh --max-depth=1 / | sort -rh | head      # then repeat per heavy dir
sudo du -xh --max-depth=1 /home/<user> | sort -rh | head -15
du -sm <dir>/* | sort -rn | head                    # leaf ranking
```
Use generous timeout (300s+) — deep du on 30G+ trees exceeds default 120s.
2. **Classify each heavy item**: regenerable cache / crash dump / stale duplicate / actively-used. When unsure, check `pgrep` for a owning process and file mtimes BEFORE deleting.
3. **Reclaim in safe-order** (see taxonomy below), verifying df between phases.
4. **Smoke-test critical tooling afterward** (see Verification).
5. Report before/after table to user.

## Safe-Target Taxonomy (ranked by typical yield on dev workstations)

| Target | Typical size | Command / notes |
|--------|--------------|-----------------|
| Electron Crashpad dumps `<app>/.config/<App>/Crashpad/{completed,pending,new}` (user AND root) | 3–12 G | `rm -rf` — zero value. Regrows; recheck monthly. |
| Flatpak browser data `~/.var/app/<browser>/config/<browser>/Profile*/{IndexedDB,Service Worker,File System,Cache}` | 2–6 G per browser | `rm -rf ~/.var/app/<browser>/cache/*` for cache only; config dirs hold history/extensions — only clear if resetting profile. Vivaldi/Chrome/Edge common. |
| uv cache `~/.cache/uv` | 5–8 G | `uv cache clean` |
| pip cache | 2–3 G | `pip cache purge; rm -rf ~/.cache/pip` |
| journald | 1–4 G | `sudo journalctl --vacuum-size=200M` |
| Rotated syslogs `/var/log/syslog*`, `*.gz`, `*.1` | 0.5–1.5 G | delete rotated only |
| npm `_cacache` + `_npx` | 1–3 G | `npm cache clean --force; rm -rf ~/.npm/_cacache ~/.npm/_npx` |
| bun cache `~/.bun/install/cache` | 1–4 G | `rm -rf` (keep `~/.bun/install` itself) |
| pnpm global store `~/.local/share/pnpm/store` | 2–4 G | `pnpm store prune` or `rm -rf` — regrows on next install |
| Docker data | 1–9 G | `sudo docker ps -a` FIRST — only prune if no containers wanted: `sudo docker system prune -af --volumes` |
| Playwright browser binaries `~/.cache/ms-playwright*` | 1–2 G | `rm -rf` — regrows on next test run |
| apt cache | ~300 M | `sudo apt-get clean && sudo apt-get autoremove -y` |
| Stale snap revisions | 100–500 M | `snap list --all \| grep disabled` then `sudo snap remove <name>` |
| electron/node-gyp caches | ~300 M | `rm -rf ~/.cache/electron ~/.cache/node-gyp` |
| AI agent databases (opencode, claude, etc.) | 200M–1G | `sqlite3 <db> "VACUUM;"` + delete old sessions if schema allows |
| Downloads folder (ISO, installers, old artifacts) | 1–5 G | `ls -lh ~/Downloads | sort -rh`; remove stale large files |

## Critical Pitfalls

### ⚠️ Hermes venv depends on uv-managed Python — DO NOT blindly delete `~/.local/share/uv/python/*`
`~/.hermes/hermes-agent/venv/bin/python` is a SYMLINK into `~/.local/share/uv/python/cpython-3.11-linux-x86_64-gnu/bin/python3.11`. Deleting uv-managed pythons breaks every `hermes` invocation (exit 127, "No such file or directory").
- **Fix if broken**: `uv python install 3.11` — uv recreates BOTH the versioned dir AND the unversioned alias dir (`cpython-3.11-linux-x86_64-gnu`) the symlink targets. Verify with `hermes --version`.
- Before removing any uv python, grep all `pyvenv.cfg` files for references: `find ~ -maxdepth 6 -name pyvenv.cfg -exec grep -l uv {} \;`

### Active logs: truncate, never delete
Log files held open by running processes (webui backends, gateways) must be shrunk with `truncate -s 1M <file>`. Deleting them frees no space (fd stays open) and breaks the writer.

### Running apps own their runtime dirs
Before removing anything under an app's data dir, `pgrep -f <app>`. E.g. AionUi webui keeps `runtime/node` (350 M) loaded while running. App LOGS are safe to trim; runtime/ is not.

### uv tool venvs look huge but may be load-bearing
`~/.local/share/uv/tools/<name>` can be 5 G+ when a tool pulls torch/nvidia. Check last-used mtime and whether the user still wants it — ask or get explicit direction (e.g. "remove all headroom-ai") before uninstalling: `uv tool uninstall <name>` plus `rm -f ~/.local/bin/<exe>`.

### Duplicated ML stacks are normal
torch+nvidia+triton appearing BOTH in `~/.local/lib/python3.<x>/site-packages` AND inside tool venvs is common (~4–6 G each). Each serves different consumers (system pip user-site vs isolated tool). Verify consumers before removing either.

## Verification (mandatory post-cleanup)

```bash
df -h /                                          # freed-space delta
hermes --version                                 # agent stack alive
<critical CLIs>: crewai --version, python3 --version, docker ps
pgrep -f <running-apps>                          # services survived
```

If `hermes --version` fails with exit 127 → see Pitfall #1, run `uv python install 3.11`.

## Calibration Reference
Measured yields from a real 58G root partition at 94%: see `references/reclaim-yields-2026-08.md`.
Measured yields from a 200G root partition at 99%: see `references/reclaim-yields-2026-09.md`.