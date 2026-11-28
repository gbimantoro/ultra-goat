---
name: 9router
description: Use when the user mentions 9Router or NINEROUTER_URL.
---

# 9Router

Local/remote AI gateway exposing OpenAI-compatible REST. One key, many providers, auto-fallback.

## Setup

```bash
export NINEROUTER_URL="http://localhost:20128"      # or VPS / tunnel URL
export NINEROUTER_KEY="sk-..."                      # from Dashboard → Keys (only if requireApiKey=true)
```

All requests: `${NINEROUTER_URL}/v1/...` with header `Authorization: Bearer ${NINEROUTER_KEY}` (omit if auth disabled).

Verify: `curl $NINEROUTER_URL/api/health` → `{"ok":true}`

## Discover models

```bash
curl $NINEROUTER_URL/v1/models                  # chat/LLM (default)
curl $NINEROUTER_URL/v1/models/image            # image-gen
curl $NINEROUTER_URL/v1/models/tts              # text-to-speech
curl $NINEROUTER_URL/v1/models/embedding        # embeddings
curl $NINEROUTER_URL/v1/models/web              # web search + fetch (entries have `kind` field)
curl $NINEROUTER_URL/v1/models/stt              # speech-to-text
curl $NINEROUTER_URL/v1/models/image-to-text    # vision
```

Use `data[].id` as `model` field in requests. Combos appear with `owned_by:"combo"`.

Response shape:
```json
{ "object": "list", "data": [
  { "id": "openai/gpt-5", "object": "model", "owned_by": "openai", "created": 1735000000 },
  { "id": "tavily/search", "object": "model", "kind": "webSearch", "owned_by": "tavily", "created": 1735000000 }
]}
```

## Capability skills

When the user needs a specific capability, fetch that skill's `SKILL.md` from its raw URL:

| Capability | Raw URL |
|---|---|
| Chat / code-gen | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-chat/SKILL.md |
| Image generation | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-image/SKILL.md |
| Text-to-speech | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-tts/SKILL.md |
| Speech-to-text | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-stt/SKILL.md |
| Embeddings | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-embeddings/SKILL.md |
| Web search | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-web-search/SKILL.md |
| Web fetch (URL → markdown) | https://raw.githubusercontent.com/decolua/9router/refs/heads/master/skills/9router-web-fetch/SKILL.md |

## Errors

- 401 → set/refresh `NINEROUTER_KEY` (Dashboard → Keys)
- 400 `Invalid model format` → check `model` exists in `/v1/models/<kind>`
- 503 `All accounts unavailable` → wait `retry-after` or add another provider account

## Local deployment (this host)

9Router runs as Docker+Tailscale sidecar on this host: deploy dir `/home/bimomos/9router-tailscale/9router-source`, URL `https://9router.tail13b60a.ts.net`, dashboard password `bimomos`. Containers `9router` + `ts-9router`, restart=unless-stopped. Use the Tailscale URL as NINEROUTER_URL; check Dashboard → Keys if 401.

### Get an API key (remote access)

Remote LLM endpoints (`/v1/*`) require a dashboard-issued key even when `REQUIRE_API_KEY=false` in `.env`. Retrieve it:

```bash
# login (dashboard password) → grab key → use it
curl -s -c /tmp/9r-cookies.txt -X POST https://9router.tail13b60a.ts.net/api/auth/login \
  -H 'Content-Type: application/json' -d '{"password":"<dashboard-pw>"}'
KEY=$(curl -s -b /tmp/9r-cookies.txt https://9router.tail13b60a.ts.net/api/keys \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["keys"][0]["key"])')
curl -s -H "Authorization: Bearer $KEY" https://9router.tail13b60a.ts.net/v1/models
```

Send `"stream":false` on chat completions for plain JSON; default streaming returns SSE.
