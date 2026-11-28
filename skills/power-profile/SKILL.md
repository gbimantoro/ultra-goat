---
name: power-profile
description: "Switch between server and laptop power modes"
category: devops
---

# Power Profile Switcher

Switch between server and laptop power modes.

## Usage

```bash
power-profile server   # always-on (current)
power-profile laptop   # suspend on lid close, auto-lock, power saving
```

## Server mode
- Lid close → ignore
- Screen blank → off
- Auto-lock → off
- Network power saving → off

## Laptop mode
- Lid close → suspend
- Screen blank → 5 min
- Auto-lock → on
- Network power saving → on

## Files
- Script: `~/.hermes/scripts/power-profile`
- Config: `/etc/systemd/logind.conf.d/server-mode.conf`
