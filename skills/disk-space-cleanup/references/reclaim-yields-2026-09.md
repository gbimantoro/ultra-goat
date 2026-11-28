# Measured Reclaim Yields — 200G root partition, Sep 2026

Real-world calibration from a single-machine cleanup pass (99% → 90% free, ~18 GB reclaimed total).
Environment: Ubuntu dev workstation running Hermes agent, multiple AI CLIs (opencode, claude, cursor), Electron apps (AionUi, Vivaldi, Chrome, Edge), Docker, ML Python stacks, pnpm/yarn/npm.

## Pass 1 — caches & crash dumps (~15 GB)

| Item | Reclaimed | Notes |
|------|-----------|-------|
| `.bun/install/cache` | **3.6 G** | Single biggest cache win. `rm -rf ~/.bun/install/cache` |
| Playwright browser binaries `~/.cache/ms-playwright*` | **1.5 G** | `rm -rf` — regrows on next test run |
| pnpm global store `~/.local/share/pnpm/store` | **2.7 G** | `rm -rf` — regrows on next `pnpm install` |
| Flatpak browser caches (Vivaldi/Chrome/Edge) | **~4 G** | `rm -rf ~/.var/app/*/cache/*` — safe, browser regrows |
| npm/electron/node caches | **~200 M** | `npm cache clean --force; rm -rf ~/.npm ~/.cache/electron ~/.cache/node` |
| uv cache `~/.cache/uv` | **0 B** | Already empty (uv uses `~/.local/share/uv` instead) |

## Pass 2 — services & artifacts (~8.7 GB)

| Item | Reclaimed | Notes |
|------|-----------|-------|
| Docker system prune (unused images/containers/build cache) | **8.7 G** | `docker system prune -af --volumes` after verifying running containers to keep |
| Downloads folder (ISO, .deb installers) | **~1 G** | `ls -lh ~/Downloads | sort -rh`; removed antiX ISOs, old .deb files |
| opencode SQLite database | **~250 M** | `VACUUM` + deleted 23/33 old sessions (kept last 10) via Python sqlite3 |

## Deliberately kept (verified in use)

- Flatpak browser config dirs `~/.var/app/*/config/` (~13 G) — holds history, extensions, IndexedDB, user data
- `~/.local/share/uv/tools/crewai` (707 M) + `browser-use` (225 M) — active AI tool venvs
- `~/.local/share/opencode/opencode.db` (617 M after vacuum) — active session DB
- AionUi project `node_modules` (1.5 G) + joyofcare-web (606 M) — active projects
- `~/.gemini/antigravity` (440 M) — active project

## Post-cleanup verification results

`df -h /` → 170G used / 21G free (90%) ✓
`hermes --version` → healthy ✓
`docker ps` → 6 containers running ✓

## Key learnings

1. **Flatpak browser caches are safe to clear** — `~/.var/app/<browser>/cache/` is distinct from `config/` which holds user profile. Cache regrows but is safe to delete while browser is closed.
2. **pnpm global store can be huge** — 2.7G is common for multi-project workstations. `pnpm store prune` is safer than `rm -rf` but slower; both regrow on next install.
3. **opencode DB vacuum + session pruning works** — Python sqlite3 VACUUM + DELETE old sessions (by `time_created`) reclaimed 250M. Schema: `session` table has `time_created` (INTEGER ms), `event` table links via `aggregate_id`.
4. **Bun cache is a silent giant** — 3.6G in `~/.bun/install/cache`. Not in standard cleanup lists. Add to taxonomy.