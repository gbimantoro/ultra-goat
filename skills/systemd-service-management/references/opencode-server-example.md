# Opencode Server Systemd Service Example

Real-world example from session: running `opencode serve` on fixed port 4096 on Tailscale hostname, surviving reboot.

## Actual Service File (verified working)

```ini
# /etc/systemd/system/opencode-serve.service
[Unit]
Description=Opencode Serve on port 4096 with dynamic Tailscale IP
After=network-online.target tailscaled.service
Wants=network-online.target tailscaled.service

[Service]
Type=simple
ExecStart=/usr/local/bin/update-hosts-and-start-opencode.sh
Restart=on-failure
RestartSec=5
Environment=OPENCODE_SERVER_PASSWORD=bimomos

[Install]
WantedBy=multi-user.target
```

**Critical: `After=tailscaled.service` not `tailscale.service`** — the daemon is `tailscaled`. Wrong name = service starts before Tailscale IP is available, bind fails silently.

## Dynamic Hostname Update Wrapper

`/usr/local/bin/update-hosts-and-start-opencode.sh`:
```bash
#!/bin/bash
TAILSCALE_IP=$(tailscale ip -4 | head -1)
if [ -z "$TAILSCALE_IP" ]; then
    echo "Error: Could not get Tailscale IP. Is tailscaled running?" >&2
    exit 1
fi
TMPHOSTS=$(mktemp)
grep -v "bimomos-ai\\.tail13b60a\\.ts\\.net" /etc/hosts > "$TMPHOSTS" || true
echo "$TAILSCALE_IP bimomos-ai.tail13b60a.ts.net" >> "$TMPHOSTS"
mv "$TMPHOSTS" /etc/hosts
exec /usr/local/bin/opencode serve --port 4096 --hostname bimomos-ai.tail13b60a.ts.net
```

This keeps `/etc/hosts` updated if Tailscale IP changes after reconnect.

## Key Points

1. **Full binary path required** — wrapper script at `/usr/local/bin/update-hosts-and-start-opencode.sh`
2. **Dynamic IP via hosts file** — Tailscale IP can change; wrapper updates `/etc/hosts` before each start
3. **System service (not user)** — needs `sudo systemctl enable`
4. **`Restart=on-failure` + `RestartSec=5`** — handles tailscaled race on boot; if opencode starts before tailscaled, restart catches it
5. **Enable after creation** — `sudo systemctl enable opencode-serve.service` (foreground `systemctl enable` fails without sudo)

## Common Mistakes

| Mistake | Why it fails |
|---------|--------------|
| `After=tailscale.service` | Service name is `tailscaled.service` — wrong name means no ordering guarantee |
| `systemctl enable` (no sudo) | System services need root; `Interactive authentication required` error |
| `systemctl edit --full` in scripts | Needs TTY; use `sudo sed -i` or `sudo tee` instead |

## Commands

```bash
sudo systemctl daemon-reload
sudo systemctl enable opencode-serve.service
sudo systemctl start opencode-serve.service
sudo systemctl status opencode-serve.service
sudo journalctl -u opencode-serve.service -f

# Verify tailscale ordering
systemctl list-dependencies opencode-serve.service --after
```