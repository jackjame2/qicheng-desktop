# Security Policy — Qicheng Desktop (启程 Qicheng)

Security and human sovereignty are core design invariants of **Qicheng Desktop** (`https://getqicheng.com/`). Giving an AI agent eyes and hands on a real computer demands strict physical, cryptographic, and operational boundaries.

---

## 1. Safety & Security Architecture

### 1.1 Hardware Offline E-Stop (Human Always Wins)
- **Windows 10 / 11:** Press `Ctrl+Alt+Pause` or `Ctrl+Alt+End` to trigger an immediate local hardware E-Stop.
- **macOS 13+:** Press `Ctrl+Option+Escape` or click **Stop** in the macOS menu bar.
- **Mobile E2EE PWA:** Tap the prominent red **Emergency Stop** button while supervising remotely.
- **Non-Overridable Lock:** A local E-Stop triggered at the keyboard takes absolute priority over cloud instructions and external MCP calls. Calling `qidi_resume` via MCP or REST **cannot** unlock a local hardware E-Stop.

### 1.2 Visual Pre-Click Verification (`96×96` Pixel Check)
Before critical UI interactions, Qicheng performs a local `96×96` pixel verification check to prevent stale-frame mis-clicks across multi-monitor and mixed-DPI layouts.

### 1.3 Local-First Credentials & Data Protection
- Local credentials and sensitive client state are encrypted using OS-native protection mechanisms (such as **Windows DPAPI** on Windows and standard OS keychain/permission boundaries on macOS).
- Business documents, local CSV customer registries, and working spreadsheets remain on the user's own computer.
- Qicheng operates strictly through official OS graphics and accessibility APIs (`WGC`/`Win32` on Windows; `ScreenCaptureKit`/`CoreGraphics` on macOS). It never performs memory injection, protocol cracking, or third-party client tampering.

### 1.4 Zero Cloud Screenshot Retention & Mobile E2EE Blind Relay
- Desktop frames transmitted for real-time vision inference are **never archived** in cloud storage.
- Mobile remote supervision uses an ephemeral **60-second pairing QR code** plus a **6-digit anti-shoulder-surfing code** to establish an **end-to-end encrypted (E2EE)** channel. The relay server cannot inspect screen frames or dispatched commands.

### 1.5 Opt-In External MCP / OpenAI / REST Access Controls
- All external API interfaces are **disabled by default** until explicitly switched on in **Settings → Plugins → Connections**.
- API keys are displayed once on creation, stored hashed server-side, support **read-only vs. `can_operate`** scoping, optional **single-device binding**, per-key rate limiting, and **instant revocation** (which immediately halts in-flight tasks started by that key).
- Every externally submitted task is visibly tagged `[via <key_name>]` inside the desktop conversation stream.
- Audit logs record metadata only (timestamp, endpoint, key label, status code) — plaintext API keys and message bodies are never written to audit logs.

### 1.6 Open Plugin Sandbox & Public Repository Isolation
- **Strict 3-Repo Isolation:** `jackjame2/qicheng-desktop` is strictly a public product showcase, verified SHA-256 release portal, MCP reference, and issue tracker containing **zero private desktop engine source code** and zero duplicated community plugins. All installable community skills, connectors, themes, and companions are isolated in [`jackjame2/open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills) (powering [getqicheng.com/plugins.html](https://getqicheng.com/plugins.html) and [getqicheng.com/studio.html](https://getqicheng.com/studio.html)). Repository isolation is enforced mechanically via strict `.gitignore` rules and automated CI source-leak firewalls (`tools/validate_plugins.py` and `tools/validate_skills.py`) on every push and pull request.
- **Local Plugin Sandbox Guarantees:**
  - **Companions (`kind: "companion"`):** Run in an isolated origin (`https://qidi-plugins.local/`) with zero access to account tokens, chat history, clipboard, or screen captures, and only 4 allowlisted `postMessage` actions (`ready`, `show_chat`, `drag`, `menu`).
  - **Themes (`kind: "theme"`):** Pure declarative hex values restricted to 18 allowlisted CSS color variables plus an optional local background image — zero scripts.
  - **Menus (`kind: "menu"`):** Populate the desktop input box only and never auto-send tasks.
  - **Connectors (`kind: "connector"`):** Declare secret slots only (`env` or `header`) without embedding keys; actual tokens are sealed locally per user in `connector-secrets.bin` using OS-native encryption.
  - **Path Safety:** Symlinks, parent traversal (`..`), drive letters, and backslashes are rejected by both the desktop installer and CI validation.

---

## 2. Verifying Official Releases

Always download installers exclusively from **[https://getqicheng.com/](https://getqicheng.com/)** (or **[https://getqicheng.com/en.html](https://getqicheng.com/en.html)**) and verify the SHA-256 digest against the release notes in this repository and the versioned `public-download-manifest.json` before running an installer.

```powershell
# Windows PowerShell
Get-FileHash -Algorithm SHA256 .\QidiUnifiedSetup-<version>-x64-candidate.exe
```

```bash
# macOS Terminal
shasum -a 256 QidiUnified-<version>-macos-universal2-candidate.dmg
```

---

## 3. Supported Versions

Security updates and hotfixes are provided for the latest public release series published on [https://getqicheng.com/](https://getqicheng.com/) and tracked under [GitHub Releases](https://github.com/jackjame2/qicheng-desktop/releases).

| Version | Supported |
| :--- | :--- |
| `0.4.x` (latest release, currently `v0.4.28`) | Yes |
| `< 0.4.0` | No — please upgrade to the latest release |

---

## 4. Reporting a Vulnerability

**Please do NOT open a public GitHub issue for suspected security vulnerabilities.**

Instead, report security issues privately using GitHub's Private Vulnerability Reporting flow:

- **Private Advisory Form:** https://github.com/jackjame2/qicheng-desktop/security/advisories/new

### What to Include
- Affected surface (Windows client, macOS client, MCP endpoint, Mobile E2EE PWA, or download verification).
- App version and OS version.
- Minimal reproduction steps and impact assessment.
- Please **redact all API keys, personal tokens, and private desktop screenshots** before submitting.

We aim to acknowledge private vulnerability reports within **72 hours** and coordinate remediation before public disclosure.
