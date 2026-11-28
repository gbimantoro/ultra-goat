---
name: whatsapp-mcp
description: "WhatsApp MCP server setup - Go bridge + Python MCP server for WhatsApp Web multidevice API"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [whatsapp, mcp, go, python, messaging, automation]
    related_skills: [service-deployment]
---

# WhatsApp MCP Server Skill

This skill provides a complete WhatsApp MCP (Model Context Protocol) server setup that connects to your personal WhatsApp account via the WhatsApp Web multidevice API using the whatsmeow library. It consists of two components:

1. **Go WhatsApp Bridge** - Connects to WhatsApp, handles QR authentication, stores message history in SQLite
2. **Python MCP Server** - Exposes WhatsApp data and actions as MCP tools for Hermes

## Prerequisites

- Go 1.21+
- Python 3.11+
- UV (Python package manager): `curl -LsSf https://astral.sh/uv/install.sh | sh`
- FFmpeg (optional, for audio message conversion): `apt install ffmpeg` or equivalent

## Installation

### 1. Clone and Build

```bash
# Clone repository
git clone https://github.com/lharries/whatsapp-mcp.git ~/whatsapp-mcp
cd ~/whatsapp-mcp

# Build Go bridge (updates whatsmeow to fix 405 client outdated error)
cd whatsapp-bridge
/home/gobeam/go/bin/go get go.mau.fi/whatsmeow@latest
/home/gobeam/go/bin/go mod tidy
/home/gobeam/go/bin/go build -o whatsapp-mcp-server .

# Setup Python MCP server
cd ../whatsapp-mcp-server
uv venv
uv pip install -e .
```

### 2. First Run - QR Authentication

```bash
# Run bridge manually first to scan QR code
cd ~/whatsapp-mcp/whatsapp-bridge
./whatsapp-mcp-server
```

Scan the QR code with WhatsApp → Linked Devices → Link a Device. Wait for message sync to complete.

### 3. Configure Hermes MCP

Add to `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  whatsapp:
    command: "/home/gobeam/.local/bin/uv"
    args:
      - "--directory"
      - "/home/gobeam/whatsapp-mcp/whatsapp-mcp-server"
      - "run"
      - "main.py"
    enabled: true
    timeout: 300
```

Or via Hermes CLI:
```bash
hermes config set mcp_servers.whatsapp.command "/home/gobeam/.local/bin/uv"
hermes config set mcp_servers.whatsapp.args '["--directory","/home/gobeam/whatsapp-mcp/whatsapp-mcp-server","run","main.py"]'
hermes config set mcp_servers.whatsapp.enabled true
```

### 4. Install as Systemd User Services (Auto-start on boot)

```bash
# Enable user linger for boot-time startup
loginctl enable-linger $USER

# Bridge service
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/whatsapp-bridge.service << 'SVC_EOF'
[Unit]
Description=WhatsApp MCP Bridge
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/home/gobeam/whatsapp-mcp/whatsapp-bridge
ExecStart=/home/gobeam/whatsapp-mcp/whatsapp-bridge/whatsapp-mcp-server
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal
Environment=PATH=/home/gobeam/go/bin:/usr/local/bin:/usr/bin:/bin

[Install]
WantedBy=default.target
SVC_EOF

# MCP Server service
cat > ~/.config/systemd/user/whatsapp-mcp-server.service << 'SVC_EOF'
[Unit]
Description=WhatsApp MCP Server
After=whatsapp-bridge.service
Wants=whatsapp-bridge.service

[Service]
Type=simple
WorkingDirectory=/home/gobeam/whatsapp-mcp/whatsapp-mcp-server
ExecStart=/home/gobeam/.local/bin/uv --directory /home/gobeam/whatsapp-mcp/whatsapp-mcp-server run main.py
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal
Environment=GOPATH=/home/gobeam/go
Environment=GOROOT=/home/gobeam/go

[Install]
WantedBy=default.target
SVC_EOF

# Enable and start
systemctl --user daemon-reload
systemctl --user enable whatsapp-bridge.service whatsapp-mcp-server.service
systemctl --user start whatsapp-bridge.service whatsapp-mcp-server.service
```

## Port Configuration

**Important**: The bridge's REST API runs on port 8081 (changed from 8080 to avoid conflict with tincan). Both Go and Python configs must match:

- Go (`whatsapp-bridge/main.go`): `startRESTServer(client, messageStore, 8081)`
- Python (`whatsapp-mcp-server/whatsapp.py`): `WHATSAPP_API_BASE_URL = "http://localhost:8081/api"`

## Available MCP Tools

Once configured and Hermes is restarted, these tools are available:

### Read/Query Tools
- `mcp_whatsapp_search_contacts(query)` - Search contacts by name/phone
- `mcp_whatsapp_list_chats(query?, limit?, page?, include_last_message?, sort_by?)` - List chats
- `mcp_whatsapp_get_chat(chat_jid, include_last_message?)` - Get chat metadata
- `mcp_whatsapp_get_direct_chat_by_contact(sender_phone_number)` - Find direct chat
- `mcp_whatsapp_get_contact_chats(jid, limit?, page?)` - Chats involving contact
- `mcp_whatsapp_get_last_interaction(jid)` - Most recent message with contact
- `mcp_whatsapp_list_messages(after?, before?, sender_phone_number?, chat_jid?, query?, limit?, page?, include_context?, context_before?, context_after?)` - Retrieve messages
- `mcp_whatsapp_get_message_context(message_id, before?, after?)` - Context around message

### Write/Send Tools
- `mcp_whatsapp_send_message(recipient, message)` - Send text (phone or JID)
- `mcp_whatsapp_send_file(recipient, media_path)` - Send image/video/document
- `mcp_whatsapp_send_audio_message(recipient, media_path)` - Send as voice message (auto-converts to .ogg Opus)
- `mcp_whatsapp_download_media(message_id, chat_jid)` - Download media to local path

## Data Storage

All data stored locally in SQLite:
- `~/whatsapp-mcp/whatsapp-bridge/store/whatsapp.db` - WhatsApp session & contacts
- `~/whatsapp-mcp/whatsapp-bridge/store/messages.db` - Message history

## Troubleshooting

### 405 Client Outdated Error
Update whatsmeow dependency:
```bash
cd ~/whatsapp-mcp/whatsapp-bridge
go get go.mau.fi/whatsmeow@latest
go mod tidy
go build -o bin/whatsapp-bridge .
```

### Whatsmeow Context API Change (Go 0.0.0-20260929112325+)
After updating whatsmeow, main.go will fail to compile:
- `not enough arguments in call to container.GetFirstDevice`
- `not enough arguments in call to client.GetGroupInfo`
- `not enough arguments in call to client.Store.Contacts.GetContact`
- `not enough arguments in call to sqlstore.New`
- `undefined: ctx` for `client.Download`

Patch:
```bash
sed -i 's/client.Download(downloader)/client.Download(context.Background(), downloader)/g' main.go
sed -i 's/sqlstore.New("sqlite3"/sqlstore.New(context.Background(), "sqlite3"/g' main.go
sed -i 's/container.GetFirstDevice()/container.GetFirstDevice(context.Background())/g' main.go
sed -i 's/client.GetGroupInfo(jid)/client.GetGroupInfo(context.Background(), jid)/g' main.go
sed -i 's/client.Store.Contacts.GetContact(jid)/client.Store.Contacts.GetContact(context.Background(), jid)/g' main.go
go mod tidy
go build -o whatsapp-mcp-server .
```

### QR Code Not Displaying
Run bridge in interactive terminal (not background):
```bash
cd ~/whatsapp-mcp/whatsapp-bridge && ./bin/whatsapp-bridge
```

### Port 8080/8081 Conflicts
Check what's using the port: `ss -ltnp | grep 808`
Change port in both `main.go` and `whatsapp.py` if needed.

### View Logs
```bash
journalctl --user -u whatsapp-bridge.service -f
journalctl --user -u whatsapp-mcp-server.service -f
```

## Export Group Members

Helper script included at `~/whatsapp-mcp/whatsapp-bridge/export_groups.go`:

```bash
cd ~/whatsapp-mcp/whatsapp-bridge
go build -o export_groups export_groups.go
./export_groups
# Outputs: whatsapp_group_members_YYYYMMDD_HHMMSS.xlsx
```

## Copying to Another Machine

1. Copy the entire `~/whatsapp-mcp` directory
2. Copy `~/.config/systemd/user/whatsapp-*.service` files
3. Copy Hermes MCP config from `~/.hermes/config.yaml`
4. On target machine: run `systemctl --user daemon-reload && systemctl --user enable --now whatsapp-bridge whatsapp-mcp-server`
5. Re-authenticate QR if `whatsapp.db` not copied

## Security Notes

- All message data stays local - only sent to LLM when you invoke MCP tools
- The `whatsapp.db` contains your WhatsApp session - treat like a password
- Consider marking the MCP server as `untrusted` in Hermes config for write tools

```yaml
mcp_servers:
  whatsapp:
    # ... existing config ...
    trust: untrusted  # Requires approval for send_message, send_file, etc.
```