# RustDesk AppImage as a Daemon (no sudo, no flatpak)

Use when: `sudo` is unavailable (no TTY in an agent/SSH session), `.deb`/`dpkg -i` is blocked by password, and flatpak isn't present. The AppImage runs entirely in user space.

## Install (verified, version 1.5.1)

```bash
# 1. Download the AppImage from the release tag (pick arch: x86_64 / aarch64)
cd /tmp
curl -sL -o rustdesk.AppImage \
  https://github.com/rustdesk/rustdesk/releases/download/1.5.1/rustdesk-1.5.1-x86_64.AppImage
chmod +x rustdesk.AppImage

# 2. Sanity-check version (no display needed for --version)
/tmp/rustdesk.AppImage --version    # -> 1.5.1
```

## CRITICAL GOTCHA: do NOT copy the AppImage to run `--service`

AppImage `--service` mode re-mounts the image from its **own path** into a temp dir
(`/tmp/.mount_rustdeXXXX/...`) and execs the inner binary. If you `cp` the AppImage to a
different path and launch the copy, the service mode can't relocate the original mount
and you get a wall of:

```
env: '/tmp/.mount_rustdeXXXX/usr/share/rustdesk/rustdesk': No such file or directory
ERROR: ld.so: object 'libapprun_hooks.so' from LD_PRELOAD cannot be preloaded: ignored.
```

**Rule:** run the AppImage **in the place you downloaded it**. A copy in `~/.local/bin`
(or anywhere) is fine ONLY for `--version`/GUI launch — NOT for `--service`.

So:
- Keep the AppImage at a **stable path** (e.g. `~/bin/rustdesk.AppImage`, not `/tmp`
  if you want it to survive a tmp cleanup).
- For PATH convenience, symlink the AppImage itself (not a copy):
  `ln -sf ~/bin/rustdesk.AppImage ~/.local/bin/rustdesk`

## Start the service in the background

`rustdesk --service` **stays in the foreground** (it's the long-running process). It is
NOT a forking daemon. So:
- Do NOT launch it via `&` + `| head` in a foreground terminal call — it hangs the call
  until timeout.
- Launch it with the terminal tool's **background** mode and treat it as a long-lived
  process. Verify separately with `pgrep -af rustdesk`.

```
terminal(command="cd ~/bin && ./rustdesk.AppImage --service", background=true)
# then, in a separate call:
pgrep -af rustdesk
```

The real daemon process shows as:
`/tmp/.mount_rustdeXXXX/usr/share/rustdesk/rustdesk --service`

## Verify it's listening

RustDesk service listens on **21115–21119** (21115 = rendezvous/ID, 21116 = relay/socks,
21117 = headless service, 21118/21119 = websock). Confirm with:

```bash
ss -tln 2>/dev/null | grep -E '2111[5-9]'
```

(You may not see the process owner in the `ss` output for other-user PIDs, but the
LISTEN lines are the confirmation.)

## Get the RustDesk ID

From the daemon/config, not the GUI (no display available headless):
```bash
grep -i "id" ~/.config/rustdesk/*.toml   # or the RustDesk.toml in the data dir
```
For a headless service the ID is shown in the service log:
```bash
journalctl --user -u rustdesk.service -n 50   # if using systemd
# else: tail the background process output
```

## Surviving reboots (optional, needs systemd)

The AppImage service only lives as long as its process. For persistence use a systemd
user service with `Type=simple` and `ExecStart=/home/<user>/bin/rustdesk.AppImage
--service`, plus `loginctl enable-linger $USER`. See the
`systemd-service-management` skill.

## Ports & networking note
21115 (rendezvous) and 21116 (relay) need outbound UDP/TCP to `rs-*.rustdesk.com`.
If behind NAT with blocked UPnP, configure a relay/rendezvous server or expose via
Tailscale (see `rustdesk-self-hosted-server` reference).
