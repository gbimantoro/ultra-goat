# Reclaim yields — 200G root, 90% used (2026-11-24, Zorin OS 18.1)

Baseline: 170G used, 21G avail. After: 136G used, 55G avail (72%). **Freed: 34G.**

| Target | Yield | Notes |
|--------|-------|-------|
| Docker container json.log (senalogy-core) | 18G | Single running container's unbounded json.log under /var/lib/docker/containers/<id>/ — check `find /var/lib/docker -name '*.log' -size +50M` FIRST; truncate -s 1M (fd stays open) |
| Docker unused images | 2.65G | `docker image prune -af` (26 images, 5 in use, 6 services running) |
| journald | 2.8G | vacuum to 200M |
| snap cache /var/lib/snapd/cache | 3.3G | rm -rf cache/* — safe; disabled snap revisions (base snaps) NOT removed |
| Browser flatpak profiles (Chrome/Vivaldi/Edge/Brave) | ~3.5G | rm Cache/Code Cache/GPUCache/Service Worker/File System/Cache Storage per Profile*; kept IndexedDB/site data. Running Chrome instance used a different --user-data-dir (WebAppHub) so Default profile was safe to clean |
| ~/.cache misc (ms-playwright, electron, node-gyp, headless, mesa, prisma, updater caches) | ~2.5G | all regrowable |
| AionUi (running) | ~0.9G | Cache/ + GPUCache/ rm'd, logs >10M truncated, runtime/ untouched |
| Waydroid images | 2.3G | session STOPPED, mtime 3.5 months old; rm -rf /var/lib/waydroid/images; restore via waydroid_init |
| Trash | 0.5G | |
| apt clean/autoremove | ~0.2G | 0 packages removable |
| Flatpak | 0G | `flatpak uninstall --unused` found nothing; 14G repo is all referenced by installed apps (user has 4 browsers) |

Kept (load-bearing or user data): uv tools (browser-use + crewai — browser_exec depends on them), opencode 1.7G, antigravity 2.4G, flutter, rustup, crm/open-design node_modules, dejadup backup 1.8G, Downloads 8.6G, ~/.var/app browser IndexedDB/site data, waydroid base (images only removed).

