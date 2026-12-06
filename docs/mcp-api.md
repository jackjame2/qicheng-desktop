# Qicheng Desktop MCP, OpenAI & REST Integration Guide

> **Managed Endpoint Base URL:** `https://app.getqicheng.com`  
> **Desktop MCP Streamable HTTP Endpoint (12 tools):** `https://app.getqicheng.com/mcp`  
> **Zero-Auth Open Hub MCP Endpoint (4 marketplace tools, 748+ items):** `https://getqicheng.com/mcp/hub`  
> **MCP Server Discovery Card:** `https://getqicheng.com/.well-known/mcp/server-card.json`  
> **Official Portal:** [https://getqicheng.com/en.html](https://getqicheng.com/en.html) · [中文专题](https://getqicheng.com/computer-use.html)

This guide documents how external AI agents (**Claude Code**, **Grok / xAI**, **Cursor**, OpenAI-compatible SDKs, and custom automation scripts) securely interact with your Qicheng Desktop instance on Windows 10/11 and macOS 13+.

---

## 1. Opt-In Security & API Key Setup

All external interfaces (`MCP`, `OpenAI`, `REST`) are **disabled by default** on every account. Disabled endpoints return HTTP `404` (`interface_disabled`).

1. Install and sign in to Qicheng Desktop ([download from getqicheng.com](https://getqicheng.com/en.html)).
2. Open **Settings → Plugins → Connections** (**设置 → 插件 → 连接**).
3. Enable the interface(s) you intend to use (e.g., **MCP Service**).
4. Create a scoped API key:
   - **Read-only key** (`can_operate` unchecked): allows `qidi_status`, `qidi_list_devices`, `qidi_screenshot`, and `qidi_get_task`.
   - **Operator key** (`can_operate` checked): additionally allows `qidi_run_task`, `qidi_pause`, `qidi_resume`, and `qidi_stop_task`.
   - **Device binding (optional):** restrict a key to a single registered computer.
   - **Live control & revocation:** toggle `can_operate` or revoke a key at any time; revoking immediately terminates in-flight tasks initiated by that key.
5. Store the key in an environment variable (`QIDI_API_KEY`) and never commit plaintext keys to Git repositories.

### Accepted Authentication Headers

| Header Format | Example | Notes |
| :--- | :--- | :--- |
| Standard Bearer | `Authorization: Bearer <your-api-key>` | Recommended for Claude Code, Cursor, and OpenAI SDKs |
| Bare Authorization | `Authorization: <your-api-key>` | Supported |
| Custom Header | `X-Api-Key: <your-api-key>` | Convenient for proxies and custom scripts |

---

## 2. MCP Streamable HTTP (`POST /mcp`)

- **Endpoint:** `https://app.getqicheng.com/mcp`
- **Supported Protocol Versions:** `2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05`
- **Streaming & Cancellation:**
  - Supports SSE progress/keepalive frames when `Accept: text/event-stream` is sent.
  - Supports `notifications/cancelled` to cancel blocking calls cleanly.
  - CORS `OPTIONS /mcp` returns `204` (`Authorization`, `X-Api-Key`, `Content-Type`, `Accept`, `Mcp-Session-Id`, `MCP-Protocol-Version`).

### 2.1 Claude Code CLI (1 Line)

```bash
claude mcp add --scope user --transport http qicheng https://app.getqicheng.com/mcp \
  --header "Authorization: Bearer $QIDI_API_KEY"
```

### 2.2 Grok (xAI Responses API `tools` Configuration)

```json
{
  "type": "mcp",
  "server_url": "https://app.getqicheng.com/mcp",
  "server_label": "qicheng",
  "authorization": "${QIDI_API_KEY}"
}
```

> **Critical xAI / Grok Warning:** xAI automatically prepends `Bearer ` to the `authorization` field. Pass **ONLY the raw API key** (`${QIDI_API_KEY}`) — do **not** include `Bearer `, otherwise the request arrives as `Authorization: Bearer Bearer ...` and fails with `401 duplicate_bearer_prefix`.

### 2.3 Quick Connectivity Check (`curl`)

```bash
curl -sS -X POST https://app.getqicheng.com/mcp \
  -H "Authorization: Bearer $QIDI_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"curl-check","version":"1.0"}}}'
```

---

## 3. Complete Reference of the 12 MCP Tools (8 Desktop `qidi_*` + 4 Open Hub `qidi_hub_*`)

> In addition to the 8 desktop control tools below, **4 Open Hub tools** (`qidi_hub_search`, `qidi_hub_get`, `qidi_hub_publish`, `qidi_hub_unlock`) are exposed on BOTH `https://app.getqicheng.com/mcp` (authenticated) and `https://getqicheng.com/mcp/hub` (zero-auth public reads for searching & fetching all 748+ audited open-source Skills & MCP Connectors).

Every message sent through MCP appears in your desktop chat stream clearly tagged with `[via <key_name>]`, and the person sitting at the computer can pause or stop execution at any time.

### 3.1 `qidi_run_task` *(Requires `can_operate`)*
Send a natural-language task to the Qicheng assistant on the user's computer.

- **Inputs:**
  - `task` (`string`, required): Natural-language instruction (non-empty, up to 64 KiB).
  - `device_id` (`string`, optional): Target computer ID. Omit to use the account's connected (or key-bound) computer.
  - `wait_seconds` (`integer`, optional, `0..=3600`, default `50`): How long this HTTP call may block waiting for completion.
- **Behavior:** If the task takes longer than `wait_seconds`, the assistant keeps working on the computer without time limit and returns `status: "running"` with a `message_id`. Follow up with `qidi_get_task`.
- **Output Fields (`structuredContent`):** `message_id`, `device_id`, `conversation_id`, `status` (`running` | `completed` | `failed`), `reply`, `replies` (ordered array), `error`.

### 3.2 `qidi_get_task` *(Authorized Key)*
Check or long-poll the status and full merged answer of an earlier `qidi_run_task`.

- **Inputs:**
  - `message_id` (`string`, required): The `message_id` returned by `qidi_run_task`.
  - `wait_seconds` (`integer`, optional, `0..=3600`, default `50`): Long-poll wait window; pass `0` for an immediate non-blocking check.
- **Output Fields:** Same `message_id`, `device_id`, `conversation_id`, `status`, `reply`, `replies`, `error` shape as `qidi_run_task`.

### 3.3 `qidi_status` *(Read-Only)*
Check whether the target computer is connected, paused, and what the assistant is currently doing.

- **Inputs:**
  - `device_id` (`string`, optional)
- **Output Fields:** `online` (`boolean`), `device_id`, `link_state`, `paused` (`boolean`), `conversation` (`object | null`).

### 3.4 `qidi_list_devices` *(Read-Only)*
List all computers registered to the account that this API key is permitted to access.

- **Inputs:** `{}` (none)
- **Output Fields:** `devices[]` containing `device_id`, `label`, `online`, `link_state`, `paused`, `platform`, `conversation_state`, `bound_to_key`.

### 3.5 `qidi_screenshot` *(Read-Only)*
Capture a read-only PNG screenshot of the connected computer screen.

- **Inputs:**
  - `device_id` (`string`, optional)
  - `max_width` (`integer`, optional, `320..=1920`, default `1280`): Maximum output width in pixels (aspect ratio preserved).
- **Output:** Standard MCP multimodal `image/png` content block plus lightweight metadata (`device_id`, `mime_type`, `width`, `height`, `original_width`, `original_height`, `bytes`, `captured_at_ms`, `frame_revision`).

### 3.6 `qidi_pause` *(Requires `can_operate`)*
Temporarily pause mouse and keyboard actions on the target computer without ending the active conversation.

- **Inputs:** `device_id` (`string`, optional)
- **Output Fields:** `accepted` (`boolean`), `device_id`, `reason`.

### 3.7 `qidi_resume` *(Requires `can_operate`)*
Lift a pause set through the API or app so the assistant can resume mouse and keyboard actions.

- **Inputs:** `device_id` (`string`, optional)
- **Safety Invariant:** A local hardware E-Stop triggered by the user at the computer (`Ctrl+Alt+Pause` / `Ctrl+Alt+End` on Windows; `Ctrl+Option+Escape` / Menu Bar Stop on macOS) **cannot** be lifted by `qidi_resume`.
- **Output Fields:** `accepted` (`boolean`), `device_id`, `reason`.

### 3.8 `qidi_stop_task` *(Requires `can_operate`)*
End the assistant's current conversation on the target computer and immediately pause mouse/keyboard actions.

- **Inputs:** `device_id` (`string`, optional)
- **Output Fields:** `state` (`"stopping"`), `paused` (`true`).

---

## 4. Built-In Zero-Node.js Desktop Connectors

Inside Qicheng Desktop, the agent includes **4 native Pure-Rust connectors** that run directly without Node.js or Python:

| Connector ID | Purpose |
| :--- | :--- |
| `builtin:filesystem` | Direct local file reading, writing, and directory inspection |
| `builtin:clipboard` | Direct OS clipboard read/write |
| `builtin:system` | System info, safe local commands, multi-monitor enumeration, and capture monitor switching |
| `builtin:market` | Discovery across the 18-item native plugin market and custom user-added MCP servers |

---

## 5. OpenAI-Compatible Chat Completions API

Any OpenAI-compatible SDK can drive Qicheng Desktop directly when the **OpenAI** interface is enabled in **Settings → Plugins → Connections**:

- **Base URL:** `https://app.getqicheng.com/v1`
- **Endpoints:**
  - `GET /v1/models` — returns model `qidi-desktop`
  - `POST /v1/chat/completions` — supports both non-streaming JSON and `stream: true` SSE chunks
- **Target Device Selection (when multiple computers are online):**
  - Pass header `X-Qidi-Device-Id: <device_id>`, **or**
  - Use model suffix `"model": "qidi-desktop:<device_id>"`.

```bash
curl -sS https://app.getqicheng.com/v1/chat/completions \
  -H "Authorization: Bearer $QIDI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qidi-desktop",
    "messages": [{"role": "user", "content": "Check my current desktop windows and summarize what is open."}]
  }'
```

---

## 6. REST / SSE API

When the **REST** interface is enabled in **Settings → Plugins → Connections**, standard HTTP automation endpoints are available under `https://app.getqicheng.com/v1/api/`:

| Method & Path | Description |
| :--- | :--- |
| `GET /v1/api/status` | Check computer connectivity, pause state, and active conversation (`?device_id=...` optional) |
| `POST /v1/api/messages` | Submit a task (`content`, optional `device_id`, `wait` default `true`, `wait_seconds`) |
| `GET /v1/api/messages/{id}` | Poll or long-poll (`?wait_seconds=...`) a submitted message |
| `GET /v1/api/events` | Server-Sent Events (SSE) live stream of conversation updates |
| `POST /v1/api/pause` | Pause mouse/keyboard actions (`?device_id=...` optional) |
| `POST /v1/api/resume` | Resume API/app-paused actions (`?device_id=...` optional; never unlocks local hardware E-Stop) |
| `POST /v1/api/stop` | Stop the active conversation and pause actions |
| `GET /v1/api/openapi.json` | Machine-readable OpenAPI specification |

---

## 7. Common Error Codes & Troubleshooting

| Error Code | Cause & Resolution |
| :--- | :--- |
| `duplicate_bearer_prefix` | Sent `Authorization: Bearer Bearer ...`. For Grok/xAI, put only the raw key (`${QIDI_API_KEY}`) in `authorization` without `Bearer `. |
| `invalid_api_key` | Missing, mistyped, or revoked key. Verify `QIDI_API_KEY` and header format (`Authorization: Bearer <key>` or `X-Api-Key: <key>`). |
| `interface_disabled` | Interface is switched off. Enable **MCP / OpenAI / REST** in **Settings → Plugins → Connections**. |
| `key_cannot_operate` | Key is read-only. Enable **Allow Qidi to operate computer** on the key in **Settings → Plugins → Connections**. |
| `device_offline` | Target computer is offline, asleep, or desktop app is closed. Launch Qicheng Desktop or call `qidi_list_devices`. |
| `device_not_allowed_for_this_key` | Key is bound to a different computer. Omit `device_id`, inspect `qidi_list_devices`, or update key binding in Settings. |
| `screenshot_unavailable` | Screen may be locked or capture channel is initializing. Unlock the desktop, confirm `qidi_status`, and retry. |
| `screenshot_too_large` | Encoded frame exceeded transport cap. Retry `qidi_screenshot` with a smaller `max_width` (e.g., `800` or `640`). |
| `rate_limited` | Per-key burst limit hit. Rely on `qidi_get_task`'s built-in 50s long-poll wait instead of tight polling loops. |
