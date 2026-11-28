---
name: systemd-service-management
description: Create and debug systemd user/system services.
category: devops
tags: [systemd, linux, services, daemon, user-services, linger, systemctl]
---

# systemd Service Management

Use when: setting up any long-running process as a systemd service (user or system), debugging service failures, configuring auto-start, or managing service lifecycle.

## Quick Reference

### User Service (preferred for user apps)
```bash
# Create service file
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/<name>.service << 'EOF'
[Unit]
Description=<description>
After=network.target

[Service]
Type=simple
ExecStart=<full-path-to-executable>
WorkingDirectory=<working-dir>
Environment=HOME=%h
Environment=XDG_CONFIG_HOME=%h/.config
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=default.target
EOF

# Reload, enable, start
systemctl --user daemon-reload
systemctl --user enable <name>.service
systemctl --user start <name>.service

# Persist across logouts
loginctl enable-linger $USER
```

### System Service (requires sudo)
```bash
sudo cat > /etc/systemd/system/<name>.service << 'EOF'
[Unit]
Description=<description>
After=network.target

[Service]
Type=simple
User=<username>
ExecStart=<full-path-to-executable>
WorkingDirectory=<working-dir>
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable <name>.service
sudo systemctl start <name>.service
```

## Common Pitfalls & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Failed at step STDIN spawning: Permission denied` | TTY access not available | Remove `StandardInput=tty`, `TTYPath` — use `StandardInput=null` |
| `Failed at step CAPABILITIES spawning: Operation not permitted` | Hardening flags (NoNewPrivileges, etc.) conflict | Remove security hardening flags or run as system service with proper caps |
| `Failed to connect to bus: $DBUS_SESSION_BUS_ADDRESS not defined` | No user bus (common in SSH/non-graphical) | Export `XDG_RUNTIME_DIR=/run/user/$(id -u)` and `DBUS_SESSION_BUS_ADDRESS=unix:path=${XDG_RUNTIME_DIR}/bus` |
| Service exits immediately | `Type=simple` but process forks/daemonizes | Use `Type=forking` with `PIDFile=` or fix the app to not daemonize |
| `Start request repeated too quickly` | Service fails and restarts too fast | Increase `RestartSec=`, fix root cause, or add `StartLimitIntervalSec=0` |
| Service depends on Tailscale but starts before it's ready | `After=tailscale.service` (wrong name) | Use `After=tailscaled.service` — the daemon is `tailscaled`, not `tailscale` |
| `systemctl enable` fails in foreground session | Needs sudo for system services | Run `sudo systemctl enable <name>.service`; add `tailscale.service`→`tailscaled.service` fix in `[Unit]` section |
| Using `systemctl edit --full` in non-interactive script | Requires TTY | Use `sudo sed -i` or write file directly with `sudo tee` |

## Debugging Commands

```bash
# View status and recent logs
systemctl --user status <name>.service
journalctl --user -u <name>.service -f          # follow logs
journalctl --user -u <name>.service -n 50       # last 50 lines

# Check service file syntax
systemd-analyze verify ~/.config/systemd/user/<name>.service

# Show full unit with drop-ins
systemctl --user cat <name>.service

# List all user services
systemctl --user list-units --type=service

# Check if linger is enabled
loginctl show-user $USER --property=Linger
```

## Service Types

| Type | Use Case |
|------|----------|
| `simple` | Default; process stays in foreground (most apps) |
| `forking` | Process daemonizes; parent exits (traditional daemons) |
| `oneshot` | Runs once, exits (scripts, setup tasks) |
| `notify` | App calls `sd_notify()` when ready (systemd-aware apps) |
| `dbus` | App acquires DBus name |

## Drop-in Overrides (non-destructive config)

```bash
# Create override directory
mkdir -p ~/.config/systemd/user/<name>.service.d/

# Add override file (e.g., override.conf)
cat > ~/.config/systemd/user/<name>.service.d/override.conf << 'EOF'
[Service]
Environment=DEBUG=1
RestartSec=10
EOF

systemctl --user daemon-reload
```

## References
- `references/terminal-app-gotchas.md` — TTY/capability issues for terminal-based apps like serverhub, htop, etc.
- `references/opencode-server-example.md` — Real-world example: opencode server on fixed port with Tailscale hostname, auto-restart on reboot, dynamic hosts update wrapper, tailscaled dependency.
- `references/gnome-keyring-autounlock.md` — Auto-unlock GNOME Keyring on boot via systemd user service (empty-password unlock or PAM integration).