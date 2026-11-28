---
name: hermes-mcp
description: "Set up and troubleshoot MCP servers in Hermes Agent."
---

# Hermes MCP Configuration

## When to Use

Use this when you need to:
- Add an MCP server to Hermes Agent (HTTP or stdio transport)
- Troubleshoot MCP connection failures (401, timeout, import errors)
- Verify MCP tools are loaded and available
- Restart the gateway after config changes

## Adding an MCP Server

MCP servers are configured in `~/.hermes/config.yaml` under the `mcp_servers` key:

```yaml
mcp_servers:
  server_name:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer <KEY>"
    timeout: 180
    connect_timeout: 60
```

For stdio (command-based) servers:

```yaml
mcp_servers:
  server_name:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_..."
```

## The Config-Set Redaction Pitfall

**CRITICAL:** `hermes config set` redacts API-key-shaped values before writing to `config.yaml`. Keys matching patterns like `oseo_...`, `sk-...`, `ghp_...` are replaced with `***`. The actual key never lands in the file, and the MCP server gets a `401 Unauthorized` on every attempt.

**Symptoms:**
- Gateway logs show `POST https://.../mcp "HTTP/1.1 401 Unauthorized"` repeatedly
- `MCP server '<name>' failed initial connection after 3 attempts, parking until a reconnect is requested`
- `MCP: registered 0 tool(s) from 0 server(s) (1 failed)`
- `hermes config show` displays `Authorization: Bearer ***` instead of the real key

**Fix — write the key directly with Python + yaml:**

```bash
python3 << 'PYEOF'
import yaml
with open('/home/bimomos/.hermes/config.yaml') as f:
    d = yaml.safe_load(f)
d['mcp_servers']['<server>']['headers']['Authorization'] = 'Bearer <KEY>'
with open('/home/bimomos/.hermes/config.yaml', 'w') as f:
    yaml.dump(d, f, default_flow_style=False, allow_unicode=True)
PYEOF
```

**Verify the key landed correctly** (should show the full key, not `***`):

```bash
python3 -c "import yaml; d=yaml.safe_load(open('/home/bimomos/.hermes/config.yaml')); print(d['mcp_servers']['<server>']['headers']['Authorization'])"
```

## Restarting the Gateway

After editing `config.yaml`, restart the gateway from a **separate shell** (not from inside a running gateway session):

```bash
hermes gateway restart
```

**Note:** Running `hermes gateway restart` from inside a gateway session (e.g., Telegram DM) is blocked — the gateway would kill the command before it completes.

## Verifying MCP Tools Loaded

After restart, check gateway logs:

```bash
tail -50 ~/.hermes/logs/agent.log | grep -i "mcp\|registered"
```

Look for: `MCP: registered N tool(s) from M server(s)`

MCP tools are named `mcp_{server_name}_{tool_name}` and appear alongside built-in tools.

## Troubleshooting

### 401 Unauthorized
- Key was redacted by `hermes config set` → use Python+yaml fix above
- Key is expired or revoked → regenerate at the provider
- Wrong header format → use `Authorization: Bearer <KEY>` or `x-api-key: <KEY>` per provider docs

### MCP SDK not available
```bash
pip install mcp
```

### Connection timeout
- Check `connect_timeout` (default 60s) — increase for slow servers
- Verify the URL is correct and reachable: `curl -I <url>`

### Tools not appearing after restart
- Check `mcp` Python package is installed in the Hermes venv: `/home/bimomos/.hermes/hermes-agent/venv/bin/python -c "import mcp; print('OK')"`
- Check gateway logs for import errors or transport failures

## Transport Types

### HTTP / StreamableHTTP
For remote/shared MCP servers. Requires the `mcp` package with HTTP client support.

```yaml
mcp_servers:
  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer sk-..."
```

### Stdio (command-based)
Hermes launches the server as a subprocess. Environment variables are filtered (only `PATH`, `HOME`, `USER`, `LANG`, etc. are inherited) — add secrets via `env:`.

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_..."
```

## Security

- For stdio servers, Hermes does NOT pass your full shell environment. Only safe baseline variables are inherited.
- Credential-like patterns in error messages are automatically redacted before being shown to the LLM.
- API keys in `config.yaml` are NOT encrypted at rest — protect the file with filesystem permissions.