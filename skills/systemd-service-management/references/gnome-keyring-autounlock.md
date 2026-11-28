# GNOME Keyring Auto-Unlock on Boot

## Problem
GNOME Keyring starts locked on boot. Applications that need stored secrets (Chrome, VS Code, git credentials, etc.) fail or prompt for the keyring password.

## Solution
Create a systemd user service that sends an empty password to `gnome-keyring-daemon --unlock` after the daemon starts.

## Service File
```ini
[Unit]
Description=Unlock GNOME Keyring on boot
After=gnome-keyring-daemon.service
Requires=gnome-keyring-daemon.service

[Service]
Type=oneshot
ExecStart=/bin/bash -c 'echo "" | /usr/bin/gnome-keyring-daemon --unlock --components=secrets'
RemainAfterExit=yes

[Install]
WantedBy=graphical-session.target
```

## Setup
```bash
mkdir -p ~/.config/systemd/user
# Write the service file above to ~/.config/systemd/user/gnome-keyring-unlock.service
systemctl --user daemon-reload
systemctl --user enable gnome-keyring-unlock.service
systemctl --user start gnome-keyring-unlock.service
```

## Key Details
- The `echo ""` sends an empty password, which unlocks keyrings created without a password.
- `After=gnome-keyring-daemon.service` ensures the daemon is running before unlock.
- `Requires=gnome-keyring-daemon.service` fails the unlock if the daemon isn't available.
- `WantedBy=graphical-session.target` — runs on GUI login, not just default.target.
- `RemainAfterExit=yes` — keeps the service "active" after the oneshot completes.

## Verification
```bash
systemctl --user status gnome-keyring-unlock.service
# Should show "Active: active (exited)"

# Verify keyring is accessible
export DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus"
/usr/bin/python3 -c "
import secretstorage
bus = secretstorage.dbus_init()
collection = secretstorage.get_default_collection(bus)
print('Locked:', collection.is_locked())
"
# Should print "Locked: False"
```

## Alternative: PAM Integration (requires sudo)
If you have sudo access, the more robust approach is PAM integration so the keyring auto-unlocks with the login password:
```bash
# Add Auth/Session lines to /usr/share/pam-configs/gnome-keyring
# Then run:
sudo pam-auth-update --enable gnome-keyring
```
This avoids the empty-password tradeoff and unlocks with the user's actual login password.

## Pitfalls
- `keyring` Python module may not be installed — use `secretstorage` (system package `python3-secretstorage`) instead.
- `secretstorage` is at `/usr/bin/python3`, not necessarily the venv python.
- The `default` file in `~/.local/share/keyrings/` controls which keyring is the default collection.
- If keyrings were created with a password, the empty-password unlock won't work — either change the password or use PAM integration.
