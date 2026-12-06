<div align="center">

<img src="assets/og-card-en.jpg" alt="Qicheng Desktop — Pure-Rust Native Computer Use & Bi-Directional MCP Hub" width="100%" />

# Qicheng Desktop (启程 Qicheng)

**Pure-Rust native Computer Use desktop AI & bi-directional MCP hub for Windows & macOS.**  
**Connect Claude Code or Grok to your real desktop in 1 line — zero Node.js, zero Python, zero Electron.**

[![Website (EN)](https://img.shields.io/badge/Website-getqicheng.com%2Fen.html-0c0b0a?style=flat-square)](https://getqicheng.com/en.html)
[![官网 (中文)](https://img.shields.io/badge/官网-getqicheng.com-1f2937?style=flat-square)](https://getqicheng.com/)
[![Release](https://img.shields.io/badge/Release-v0.4.28-2563eb?style=flat-square)](https://github.com/jackjame2/qicheng-desktop/releases/tag/v0.4.28)
[![MCP Endpoint](https://img.shields.io/badge/MCP-Streamable%20HTTP-059669?style=flat-square)](docs/mcp-api.md)
[![Open Ecosystem](https://img.shields.io/badge/Open%20Ecosystem-open--desktop--skills-d97706?style=flat-square)](https://github.com/jackjame2/open-desktop-skills)
[![Showcase CI](https://github.com/jackjame2/qicheng-desktop/actions/workflows/validate-plugins.yml/badge.svg)](https://github.com/jackjame2/qicheng-desktop/actions/workflows/validate-plugins.yml)
[![License](https://img.shields.io/badge/Docs%20License-MIT%20%2F%20Apache--2.0-6b7280?style=flat-square)](LICENSE-MIT)

[English](README.md) · [简体中文](README_CN.md) · [Open Ecosystem Repo](https://github.com/jackjame2/open-desktop-skills) · [Skills Workbench](https://getqicheng.com/plugins.html) · [Visual Plugin Studio](https://getqicheng.com/studio.html) · [MCP & API Guide](docs/mcp-api.md) · [Plugin SDK](docs/PLUGIN_DEVELOPMENT.md) · [Security Policy](SECURITY.md)

</div>

---

> **Repository Scope (Clean 3-Repo Isolation):**
> - **This repo (`jackjame2/qicheng-desktop`):** Official **Qicheng Desktop** product showcase, verifiable `v0.4.28` SHA-256 release manifests, Streamable HTTP MCP reference, security policy, and public issue tracker.
> - **Unified Open Ecosystem (`[jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)`):** Single zero-duplication repository for **220 MIT-licensed, 8/8 audited extensions** (`175` dual-format `SKILL.md` skills, `37` MCP connectors, `5` themes, `3` SVG companions) powering the live bilingual **[Open Skill & MCP Hub (748+ live items including synced Official MCP Registry)](https://getqicheng.com/plugins.html?lang=en)**, **[File-First Code & Package Studio](https://getqicheng.com/studio.html?lang=en)**, and zero-auth **`https://getqicheng.com/mcp/hub`**.
> - **Private Core Engine:** The proprietary Pure-Rust desktop engine source code is maintained privately in a physically isolated repository.

---

## Why Qicheng Desktop?

Most Computer Use prototypes run inside disposable Linux Docker containers, heavy Electron wrappers, or fragile Python scripts that break on real multi-monitor, mixed-DPI Windows and macOS workstations.

**Qicheng Desktop** is engineered natively in **100% Pure Rust** on top of official OS capture and input frameworks:

- **OS-Native Capture & Input**: Windows Graphics Capture (`WGC`) + Win32 on Windows 10/11 x64; `ScreenCaptureKit` + `CoreGraphics` on macOS 13+ Universal2 (Apple Silicon & Intel).
- **Multi-Monitor & Mixed-DPI Precision**: Handles negative virtual coordinates (e.g., secondary monitor to the left of primary), per-display DPI scaling (e.g., 150% + 100%), `NativeImageV1` 1:1 lossless visual capture, and `96×96` pixel pre-click verification.
- **Bi-Directional Streamable HTTP MCP**: Exposes **12 Streamable HTTP MCP tools** (`8` desktop `qidi_*` + `4` Open Hub `qidi_hub_*`) at `https://app.getqicheng.com/mcp` plus a **zero-auth Open Hub MCP endpoint** at `https://getqicheng.com/mcp/hub` for Claude Code, Grok (xAI), Cursor, and OpenAI/REST clients — while giving the desktop agent **4 zero-Node.js pure-Rust built-in connectors** plus an open `schema: 1` plugin system.
- **60-Second QR E2EE Mobile Supervision**: Scan an ephemeral 60-second QR code (with 6-digit anti-shoulder-surfing PIN) in WeChat or any mobile browser to open an end-to-end encrypted PWA with live `1280×800` desktop viewing, task dispatch, and a red emergency stop button — zero mobile app installation.
- **Hardware Offline E-Stop**: Local kill switch always overrides cloud and MCP commands.
- **Free to Start**: Free download directly from [getqicheng.com](https://getqicheng.com/en.html), free starter quota on new devices, zero upfront web payment, and zero forced monthly subscription.

---

## Open Ecosystem & Two Live Interactive Workbenches

All community skills, themes, companions, and external MCP connectors live exclusively in our unified open ecosystem repository **[jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)** (MIT-licensed, zero duplication) and connect directly to two live browser workbenches:

| Ecosystem Surface | Direct Link | Highlights |
| :--- | :--- | :--- |
| **Unified Open Ecosystem Repo** | **[github.com/jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)** | Single MIT source of truth for **220 audited extensions** (`175` skills, `37` MCP connectors, `5` themes, `3` companions), unified `registry/catalog.json`, and automated CI firewall. |
| **Open Skill & MCP Hub (ZH & EN)** | **[https://getqicheng.com/plugins.html](https://getqicheng.com/plugins.html)** | **748+ live audited Skills & MCP Connectors** (220 MIT + Official MCP Registry), zero-login interactive parameter/env customizer, 8-client export, `.zip` download, 0% creator commission, and `¥36–¥3,600` open-source milestone rewards. |
| **File-First Code & Package Studio** | **[https://getqicheng.com/studio.html](https://getqicheng.com/studio.html)** | Multi-file package IDE (`SKILL.md` + `qidi-plugin.json` + up to 32 `extra_files`), folder / `.zip` / GitHub 1-click import, live 8/8 security firewall, CLI / MCP `qidi_hub_publish`, and 0% commission direct publishing. |

See [`docs/PLUGIN_DEVELOPMENT.md`](docs/PLUGIN_DEVELOPMENT.md) for the complete Qicheng Desktop `schema: 1` plugin architecture, sandbox guarantees, and submission links.

---

## 1-Line MCP Quick Start

### 1. Enable Opt-In MCP in Qicheng Desktop

External interfaces are **disabled by default** for minimal attack surface.

1. Download and sign in to Qicheng Desktop from [https://getqicheng.com/en.html](https://getqicheng.com/en.html).
2. Open **Settings → Plugins → Connections** and toggle **MCP Service** on.
3. Create a scoped API key (check **Allow Qicheng to operate computer** if you want write/action tools; leave unchecked for read-only status & screenshot access).
4. Export the key as an environment variable:
   ```bash
   export QIDI_API_KEY="your-scoped-api-key"
   ```

### 2. Connect Claude Code CLI (1 Line)

```bash
claude mcp add --scope user --transport http qicheng https://app.getqicheng.com/mcp   --header "Authorization: Bearer $QIDI_API_KEY"
```

### 3. Connect Grok (xAI Responses API `tools` JSON)

```json
{
  "type": "mcp",
  "server_url": "https://app.getqicheng.com/mcp",
  "server_label": "qicheng",
  "authorization": "${QIDI_API_KEY}"
}
```

> **Important xAI / Grok Note:** xAI automatically prepends `Bearer ` to the `authorization` field. Pass **ONLY the raw API key** (`${QIDI_API_KEY}`) — do **not** write `Bearer ...` inside xAI's `authorization` value, or the request sends a duplicate `Bearer Bearer ...` header (`401 duplicate_bearer_prefix`).

### 4. Cursor / Generic Streamable HTTP MCP Clients

- **Endpoint:** `https://app.getqicheng.com/mcp`
- **Transport:** Streamable HTTP (`2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05`)
- **Auth Header:** `Authorization: Bearer <your-api-key>` (or `X-Api-Key: <your-api-key>`)
- **Discovery Card:** `https://getqicheng.com/.well-known/mcp/server-card.json`

See [`docs/mcp-api.md`](docs/mcp-api.md) for the full MCP, OpenAI (`qidi-desktop`), and REST/SSE reference.

---

## 12 Streamable HTTP MCP Tools (8 Desktop `qidi_*` + 4 Open Hub `qidi_hub_*`)

> **Zero-Auth Open Hub MCP:** Connect any MCP client to `https://getqicheng.com/mcp/hub` (no API key needed for reads) to search and fetch all 748+ audited Skills & MCP Connectors via `qidi_hub_search`, `qidi_hub_get`, `qidi_hub_publish`, and `qidi_hub_unlock`. All 4 Hub tools are also exposed alongside the 8 desktop tools on `https://app.getqicheng.com/mcp`.

### Desktop Computer Use Tools (`qidi_*`)

| Tool | Permission | Behavior |
| :--- | :--- | :--- |
| `qidi_run_task` | `can_operate` | Delegate a natural-language desktop task (`task`, optional `device_id`, `wait_seconds` 0–3600, default 50s). Task continues running if still active and returns `message_id`. |
| `qidi_get_task` | Authorized Key | Fetch or long-poll a task's status and merged replies by `message_id` (`wait_seconds` 0–3600, default 50s; pass `0` for an instant non-blocking check). |
| `qidi_status` | Read-only | Inspect whether the target computer is online (`link_state`), paused, and its current conversation state. |
| `qidi_list_devices` | Read-only | List all computers accessible to the current API key (`device_id`, `label`, `online`, `paused`, `platform`, `bound_to_key`). |
| `qidi_pause` | `can_operate` | Pause desktop mouse/keyboard execution while keeping the active conversation open. |
| `qidi_resume` | `can_operate` | Lift a pause triggered via API/app. **Cannot** override a local hardware E-Stop triggered on the computer. |
| `qidi_screenshot` | Read-only | Capture a read-only PNG desktop snapshot (`max_width` 320–1920, default 1280) returned as an MCP image content block plus resolution metadata. |
| `qidi_stop_task` | `can_operate` | End the active conversation and immediately send a pause command to halt pending mouse/keyboard input. |

---

## 4 Zero-Node.js Built-In Pure-Rust Connectors

Actions that can execute natively never fall back to slow pixel clicking:

| Built-In Connector | Capabilities |
| :--- | :--- |
| `builtin:filesystem` | Fast local file read, write, edit, search, and structured directory operations (UTF-8, 2 MiB cap) |
| `builtin:clipboard` | Native Windows & macOS system clipboard read/write (2 MiB cap) |
| `builtin:system` | System inspection, direct timeout-bounded commands without shell injection, multi-monitor enumeration, and capture display switching |
| `builtin:market` | Read-only curated plugin catalog discovery & recommendations, paired with external MCP connectors in [open-desktop-skills](https://github.com/jackjame2/open-desktop-skills) |

---

## Hardware E-Stop & Security Guardrails

Human override is enforced at the OS layer, never left to an LLM loop:

| Platform / Surface | Emergency Stop Control | Behavior |
| :--- | :--- | :--- |
| **Windows 10 / 11** | `Ctrl+Alt+Pause` or `Ctrl+Alt+End` | Immediate offline local hardware E-Stop; overrides cloud & MCP |
| **macOS 13+** | `Ctrl+Option+Escape` or **Menu Bar Stop** | Immediate local E-Stop via macOS hotkey or menu-bar control |
| **Mobile E2EE PWA** | Red **Emergency Stop** button | Instant encrypted stop command over live `1280×800` view |

- **Local E-Stop Lock Cannot Be Remotely Unlocked**: `qidi_resume` only lifts API/app pauses — it never unlocks a hardware E-Stop triggered at the keyboard.
- **Visual & Action Safeguards**: `96×96` pixel verification before critical clicks; every external MCP/API message is visibly tagged `[via <key_name>]` in desktop chat.
- **Zero Cloud Screenshot Retention**: Frames are streamed strictly for real-time inference or E2EE mobile viewing and are never archived in the cloud.
- **Local-First Data & Clean OS Boundaries**: Local credentials are protected with Windows DPAPI / OS-native security; zero memory injection, protocol cracking, or third-party client tampering.

Read full details in [`SECURITY.md`](SECURITY.md).

---

## Real-World Visual Showcase

All screenshots below are sanitized captures from real desktop runs:

<table>
  <tr>
    <td width="50%">
      <img src="assets/shot-desktop-home.webp" alt="Qicheng Desktop Home Workspace" width="100%" />
      <p align="center"><strong>Native Rust Desktop Workspace</strong> — Natural-language intent execution with full-auto, confirm-before-act, and persistent voice modes.</p>
    </td>
    <td width="50%">
      <img src="assets/shot-plugin-market.webp" alt="Qicheng 18-Item Native Plugin Market and Bi-Directional MCP" width="100%" />
      <p align="center"><strong>Plugin Market &amp; Bi-Directional MCP</strong> — 4 zero-Node.js built-in connectors + 1-line Claude Code / Grok endpoint.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/case-coding-starlab.webp" alt="Coding and launching an interactive Star Lab web app" width="100%" />
      <p align="center"><strong>Coding &amp; Live Browser Verification</strong> — Writes complete front-end code and verifies the running app directly in the local browser.</p>
    </td>
    <td width="50%">
      <img src="assets/case-go-board.webp" alt="Real 19x19 Go board visual recognition and gameplay" width="100%" />
      <p align="center"><strong>19×19 Go Visual Strategy</strong> — Recognizes desktop board state and executes multi-turn spatial moves with sub-pixel calibration.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/case-douyin-creator.webp" alt="Operating Douyin Creator Center for copywriting and layout" width="100%" />
      <p align="center"><strong>Cross-Platform Content Ops</strong> — Drafts, lays out, and previews real posts inside Douyin Creator Center.</p>
    </td>
    <td width="50%">
      <img src="assets/case-xianyu-listings.webp" alt="Batch listing workflows on Xianyu e-commerce platform" width="100%" />
      <p align="center"><strong>Batch E-Commerce Workflows</strong> — Prepares copy, product images, and pricing checks across multi-step listing screens.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <p align="center">
        <img src="assets/shot-mobile-remote.webp" alt="60-second QR E2EE mobile remote supervision PWA" width="60%" />
      </p>
      <p align="center"><strong>60-Second QR E2EE Mobile Remote Supervision</strong> — Live <code>1280×800</code> encrypted view, task dispatch, sleep/wake auto-reconnect, and red emergency stop in any mobile browser or WeChat (no mobile app install).</p>
    </td>
  </tr>
</table>

---

## Honest Comparison & Boundaries

| Dimension | Qicheng Desktop (Pure Rust) | Python / Electron GUI Agents | Traditional Enterprise RPA |
| :--- | :--- | :--- | :--- |
| **Runtime** | 100% Pure Rust native binary (WGC/Win32 & ScreenCaptureKit) | Docker VM, Python venv, or Chromium/Electron shell | Heavy Windows-only designer + orchestrator servers |
| **Multi-Monitor & DPI** | Native negative coordinates & per-screen DPI calibration | Frequent coordinate drift on mixed-DPI displays | Brittle UI selectors break on software updates |
| **External AI (MCP)** | 8-tool Streamable HTTP MCP + OpenAI + REST + 4 native connectors | Usually single-direction UI or local stdio scripts | Proprietary closed workflow formats |
| **Safety Kill Switch** | Offline hardware E-Stop (`Ctrl+Alt+Pause` / `Ctrl+Option+Esc`) | Software stop buttons can block inside action loops | Delayed queue stop from central console |
| **Getting Started** | Free download, free starter quota, zero forced monthly fee | High fixed seat fee or DIY cloud/tunnel plumbing | Multi-week procurement and setup cycles |

**Who Qicheng is NOT for:**
- Unattended headless Linux server farms or Docker-only CI containers (Qicheng targets real interactive Windows and macOS desktops).
- High-risk unattended bulk messaging, anti-bot bypassing, or third-party client cracking (strictly unsupported by design).
- Teams that require fully open-source, self-compiled desktop client binaries today (this repository hosts public docs, MCP schemas, release verification, and issue tracking).

---

## Official v0.4.28 Downloads & Verified SHA-256 Checksums

Download directly from the official portal **[https://getqicheng.com/en.html](https://getqicheng.com/en.html)** (or **[https://getqicheng.com/](https://getqicheng.com/)**). Installer binaries are never committed to Git; verify every download against the checksums below or the signed release manifest:

- **Public Release Manifest:** [`public-download-manifest.json`](https://getqicheng.com/downloads/0.4.28/candidate/public-download-manifest.json)

| Platform & Artifact | Size (Bytes) | Verified SHA-256 |
| :--- | ---: | :--- |
| **[Windows x64 Installer `.exe` (Recommended)](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnifiedSetup-0.4.28-x64-candidate.exe)** | `138,257,408` | `ac92fbf625abe67b2252a10bf08399c6b59a73922b63f6f9492a58e27f1d2b50` |
| **[macOS Universal2 `.dmg` (Recommended · Apple Silicon & Intel)](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnified-0.4.28-macos-universal2-candidate.dmg)** | `165,450,665` | `46ae319bc22ad849e0d5fe6d4ac11022155bf8fa0fe463070b5e52c77591081a` |
| [Windows x64 `.msi` Installer](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnifiedClient-0.4.28-x64-candidate.msi) | `136,372,224` | `7ec68c192ab83a742ca3b9993a2d13f236515e2b226b0d21d2a1ab895e8f793a` |
| [Windows x64 Portable `.zip`](https://getqicheng.com/downloads/0.4.28/candidate/Qidi-0.4.28-windows-x86_64-candidate.zip) | `138,710,413` | `b4b29d001bc2126fa6b84ff149336a610ef779d8291d5f9798efa00ccb1dc33d` |
| [macOS Universal2 `.app.zip`](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnified-0.4.28-macos-universal2-candidate.app.zip) | `159,127,491` | `f6630dc47091065c1e6b4cd86fa25f498f0f51661687292d1aa8fac753f0a70c` |

### Local Checksum Verification

```powershell
# Windows PowerShell
Get-FileHash -Algorithm SHA256 .\QidiUnifiedSetup-0.4.28-x64-candidate.exe
```

```bash
# macOS Terminal
shasum -a 256 QidiUnified-0.4.28-macos-universal2-candidate.dmg
```

> **First-Run Security Prompts (Windows SmartScreen / macOS Gatekeeper):** During rapid release iteration, builds are temporarily published without EV code signing or Apple notarization. Always verify the SHA-256 digest above before clicking **More info → Run anyway** (Windows) or **System Settings → Privacy & Security → Open Anyway** (macOS, then grant Accessibility & Screen Recording permissions when prompted).

---

## Official Pages & Ecosystem Resources

- **English Overview & Direct Downloads:** https://getqicheng.com/en.html
- **Chinese Homepage (官网首页):** https://getqicheng.com/
- **Interactive Skills & Capabilities Workbench (技能与实战工作台):** https://getqicheng.com/plugins.html
- **Visual Plugin & Skill Studio (可视化制作工坊):** https://getqicheng.com/studio.html
- **Unified Open Ecosystem Repository:** https://github.com/jackjame2/open-desktop-skills
- **Everyday Office AI Automation (个人零代码办公):** https://getqicheng.com/ai-automation.html
- **Mobile QR E2EE Remote Control (手机扫码控机):** https://getqicheng.com/remote-control.html
- **SMB Lightweight RPA (企业轻量办公自动化):** https://getqicheng.com/enterprise-rpa.html
- **Developer Computer Use & MCP Guide (开发者专题):** https://getqicheng.com/computer-use.html
- **MCP Discovery Server Card:** https://getqicheng.com/.well-known/mcp/server-card.json
- **LLM Documentation Index:** [`llms.txt`](llms.txt) · https://getqicheng.com/llms.txt

---

## Feedback & License

- **Product Bug Reports & Feature Requests:** [GitHub Issues](https://github.com/jackjame2/qicheng-desktop/issues)
- **Skills, Themes, Companions & Connectors:** Submit via [`jackjame2/open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills) or build visually in [Qicheng Studio](https://getqicheng.com/studio.html)
- **Security Vulnerabilities:** Please report privately via [GitHub Security Advisories](https://github.com/jackjame2/qicheng-desktop/security/advisories/new) (see [`SECURITY.md`](SECURITY.md))
- **Documentation License:** Dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE) at your option.
