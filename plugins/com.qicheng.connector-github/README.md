# GitHub MCP 连接器 (`com.qicheng.connector-github`)

**Kind:** `connector` (`stdio`) · **Version:** `1.0.0` · **Min Host Protocol:** `5` (Qicheng Desktop `>= 0.4.7`)

Connects Qicheng Desktop to `@modelcontextprotocol/server-github` over local `stdio` for repository browsing, issue triage, pull-request reviews, and release workflows.

## Secret Handling (Zero Plaintext in Manifest)

This plugin declares **one secret slot** (`GITHUB_PERSONAL_ACCESS_TOKEN`) and **never embeds any token** in `qidi-plugin.json`:

- After installing, enter your fine-grained GitHub Personal Access Token inside **Qicheng Desktop → 设置 → 插件 → 连接器**.
- Qicheng seals connector tokens locally using OS-native encryption (`connector-secrets.bin`, Windows DPAPI / macOS user protection) and injects `GITHUB_PERSONAL_ACCESS_TOKEN` only when spawning the local `stdio` process.

## Prerequisites

- Local **Node.js** (`npx` available on `PATH`).
- A scoped GitHub Personal Access Token with only the repository permissions you intend to grant.

## How to Install (安装方法)

1. Download or clone this repository and locate `plugins/com.qicheng.connector-github/`.
2. Open **Qicheng Desktop** → **设置 → 插件 → 安装** (**Settings → Plugins → Install**).
3. Select the `com.qicheng.connector-github` folder, enter your `GitHub Personal Access Token` in the connector card, and toggle it on.
