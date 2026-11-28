# Terminal App Gotchas for systemd

## Common Issues with Terminal-Based Apps (serverhub, htop, btop, glances, etc.)

### TTY/STDIN Issues
**Problem:** `Failed at step STDIN spawning: Permission denied`
**Cause:** Service tries to allocate a TTY but systemd user services don't have one by default
**Fix:** Use `StandardInput=null` and `StandardOutput=journal` instead of TTY settings

### Capability/Hardening Issues
**Problem:** `Failed at step CAPABILITIES spawning: Operation not permitted`
**Cause:** Security hardening flags (`NoNewPrivileges`, `ProtectSystem`, etc.) conflict with terminal apps that need certain capabilities
**Fix:** Remove or relax hardening flags for terminal apps:
```ini
# Instead of strict hardening, use minimal:
NoNewPrivileges=no
PrivateTmp=yes
# Remove: ProtectSystem=strict, ProtectHome=read-only, etc.
```

### Environment Issues
**Problem:** App can't find config, database, or widgets
**Cause:** Wrong `HOME`, `XDG_CONFIG_HOME`, or working directory
**Fix:** Explicitly set in service:
```ini
Environment=HOME=%h
Environment=XDG_CONFIG_HOME=%h/.config
WorkingDirectory=%h/.config/<app-name>
```

### D-Bus/Session Bus Issues
**Problem:** `Failed to connect to bus: $DBUS_SESSION_BUS_ADDRESS not defined`
**Cause:** No user D-Bus session in SSH/non-graphical contexts
**Fix:** Export before systemctl commands:
```bash
export XDG_RUNTIME_DIR=/run/user/$(id -u)
export DBUS_SESSION_BUS_ADDRESS=unix:path=${XDG_RUNTIME_DIR}/bus
```

## Working Template for Terminal Monitoring Apps

```ini
[Unit]
Description=<App Name> - Terminal monitoring dashboard
After=network.target

[Service]
Type=simple
ExecStart=/full/path/to/app
WorkingDirectory=%h/.config/<app-name>
Environment=HOME=%h
Environment=XDG_CONFIG_HOME=%h/.config
Environment=TERM=xterm-256color
Restart=on-failure
RestartSec=5
StandardInput=null
StandardOutput=journal
StandardError=journal

# Minimal hardening - terminal apps need some privileges
NoNewPrivileges=no
PrivateTmp=yes

[Install]
WantedBy=default.target
```

## Key Differences: Interactive vs Background

| Aspect | Interactive (run in terminal) | Background (systemd service) |
|--------|------------------------------|------------------------------|
| TTY | Available | Not available |
| STDIN | Keyboard input | Null/closed |
| STDOUT | Terminal | Journal/log file |
| Display | Direct | Not applicable |
| Config | Auto-detected | Must specify paths |

**Note:** Terminal dashboard apps like serverhub are designed for interactive use. Running as a service keeps data collection running, but you still run the app interactively to view the dashboard.