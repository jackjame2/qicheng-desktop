# Playwright 浏览器连接器 (`com.qicheng.connector-playwright`)

**Kind:** `connector` (`stdio`) · **Version:** `1.0.0` · **Min Host Protocol:** `5` (Qicheng Desktop `>= 0.4.7`)

Connects Qicheng Desktop to the official `@playwright/mcp` Model Context Protocol server over local `stdio` for structured DOM inspection, reliable web navigation, and automated browser verification.

## Prerequisites

- Local **Node.js** (`npx` available on `PATH`). *(Note: Qicheng Desktop itself requires zero Node.js; Node.js is only needed for external `npx`-based MCP servers.)*
- No API keys or secrets required (`secrets: []`).

## How to Install (安装方法)

1. Download or clone this repository and locate `plugins/com.qicheng.connector-playwright/`.
2. Open **Qicheng Desktop** → **设置 → 插件 → 安装** (**Settings → Plugins → Install**).
3. Select the `com.qicheng.connector-playwright` folder, then toggle **Playwright 浏览器连接器** on under **连接器**.
4. Inspect live tool counts and `stderr` diagnostics in **设置 → 插件 → 连接** if needed.
