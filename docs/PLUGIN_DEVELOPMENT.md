# Qicheng Desktop Plugin Architecture & Runtime Reference (`schema: 1`)
# 启程 Qicheng 插件架构规范与开发指南 (`schema: 1`)

[English](#english-guide) · [简体中文](#简体中文指南) · [Unified Open Ecosystem (`open-desktop-skills`)](https://github.com/jackjame2/open-desktop-skills) · [Interactive Skills Workbench](https://getqicheng.com/plugins.html) · [Visual Plugin Studio](https://getqicheng.com/studio.html)

---

> **Where Do Community Plugins & Skills Live?**  
> All installable community extensions (**8 dual-format skills**, **2 stdio MCP connectors**, **2 declarative themes**, and **1 self-contained SVG companion**) are hosted exclusively in **[jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)** (indexed in [`registry/catalog.json`](https://github.com/jackjame2/open-desktop-skills/blob/main/registry/catalog.json)) to eliminate duplication.  
> You can also design, live-preview, validate, and export ready-to-install `.zip` plugin packages visually in your browser with **[Qicheng Visual Plugin Studio](https://getqicheng.com/studio.html)** — zero local setup required!

---

<a id="english-guide"></a>
## English Guide

Qicheng Desktop uses an **Obsidian/Raycast-style local-first plugin model**. Everything outside the core Computer Use engine — right-click task menus, chat appearance themes, floating desktop companions, and external MCP connectors — is packaged as a plain local folder with a single `qidi-plugin.json` manifest (`schema: 1`).

- **Unified Community Repository:** [https://github.com/jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)
- **Unified Machine-Readable Catalog:** [`registry/catalog.json`](https://github.com/jackjame2/open-desktop-skills/blob/main/registry/catalog.json)
- **Interactive Skills & Capabilities Workbench:** [https://getqicheng.com/plugins.html](https://getqicheng.com/plugins.html)
- **Visual Plugin & Skill Studio (No-Code Builder + Validator + `.zip` Export):** [https://getqicheng.com/studio.html](https://getqicheng.com/studio.html)
- **Minimum Client Compatibility:** Host protocol `>= 5` (`connector` requires `>= 0.4.7`; `menu` requires `>= 0.4.8`)
- **Local Install Folder:**
  - **Windows:** `%LOCALAPPDATA%\Qidi2\plugins\<plugin-id>\`
  - **macOS:** `~/Library/Application Support/Qidi2/plugins/<plugin-id>/`
- **How Users Install a Plugin:** Open Qicheng Desktop → **Settings → Plugins → Install** (**设置 → 插件 → 安装**) → select the plugin folder (`<id>/`, e.g., extracted from [Studio](https://getqicheng.com/studio.html) or cloned from [`open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills)). Qicheng validates the manifest, copies only regular files (rejecting all symlinks), and never auto-enables themes, companions, or connectors without your selection.

---

### 1. Manifest Structure (`qidi-plugin.json`, `schema: 1`)

Every plugin folder **must** be named identically to its `id` and contain a valid `qidi-plugin.json` (max `64 KiB`, strict schema — **unknown fields are rejected**):

| Field | Requirement |
| :--- | :--- |
| `schema` | Integer `1` |
| `id` | `1–64` chars matching `^[a-z0-9][a-z0-9.-]{0,63}$`, no `..`, **must equal folder name** (e.g. `com.yourname.my-plugin`) |
| `name` | Non-empty string, `<= 60` Unicode characters |
| `version` | `1–32` ASCII characters from `[A-Za-z0-9.+-]` (e.g. `1.0.0`) |
| `author` | Optional string, `<= 60` Unicode characters |
| `description` | Optional string, `<= 300` Unicode characters |
| `kind` | One of `"menu"`, `"theme"`, `"companion"`, `"connector"` |
| Relative Paths | Relative inside plugin folder only — no `..`, drive letters (`:`), leading `/`, or backslashes (`\`) |
| Symlinks | **Strictly forbidden** anywhere inside the plugin folder |

---

### 2. Supported Community Plugin Kinds

#### 2.1 Menu Plugin (`kind: "menu"`)

Adds right-click shortcuts to the desktop companion and tray menu. Selecting an item opens the main chat panel and fills `task` into the input box **without auto-sending** (and never overwrites text already typed by the user). For cross-platform portability with Claude Code, Cursor, Codex, and Antigravity, pair `qidi-plugin.json` with `SKILL.md` per [`STANDARD.md`](https://github.com/jackjame2/open-desktop-skills/blob/main/STANDARD.md).

```json
{
  "schema": 1,
  "id": "com.example.office-helper",
  "name": "Office Quick Tasks",
  "version": "1.0.0",
  "author": "Your Name",
  "description": "Quick daily workflow prompts for Qicheng Desktop.",
  "kind": "menu",
  "menu": {
    "items": [
      {
        "label": "Summarize Active Page",
        "task": "Read the active browser tab and write a concise 5-bullet summary with key facts."
      }
    ]
  }
}
```

- **Strict limits:** `1–12` items per plugin; `label` trimmed non-empty `<= 24` chars (no control chars); `task` trimmed non-empty `<= 2000` chars (no NUL); each item may contain **only** `label` and `task`.

#### 2.2 Theme Plugin (`kind: "theme"`)

Pure declarative color palette (and optional local background image) for the chat window — zero scripts, zero arbitrary CSS injection. Try customizing live in **[Theme Studio](https://getqicheng.com/studio.html?tool=theme)**.

```json
{
  "schema": 1,
  "id": "com.example.slate-night",
  "name": "Slate Night",
  "version": "1.0.0",
  "author": "Your Name",
  "description": "Clean slate dark palette.",
  "kind": "theme",
  "theme": {
    "base": "claude",
    "vars": {
      "--bg": "#111317",
      "--panel": "#181b21",
      "--ink": "#eef1f6",
      "--violet": "#7aa2f7"
    },
    "tint": 70,
    "blur": 6
  }
}
```

- **`base`:** `"classic"` or `"claude"`
- **`vars`:** Only the **18 allowlisted CSS color variables**, each formatted as `#rgb`, `#rrggbb`, or `#rrggbbaa`:
  - Surfaces & borders: `--bg`, `--panel`, `--panel-2`, `--card`, `--line`, `--line-2`
  - Typography: `--ink`, `--ink-2`, `--ink-3`
  - Accents & status: `--violet`, `--violet-bg`, `--violet-hover`, `--green`, `--green-bg`, `--blue`, `--danger`
  - Primary buttons: `--btn-bg`, `--btn-fg`
- **`background` (optional):** Relative image filename inside the plugin folder.
- **`tint` (optional):** `0–100` percent backdrop tint.
- **`blur` (optional):** `0–255` pixel background blur.

#### 2.3 Companion Plugin (`kind: "companion"`)

A floating desktop companion rendered in a sandboxed WebView inside its own isolated origin (`https://qidi-plugins.local/<id>/<entry>` on Windows; `qidi-plugins://local/<id>/<entry>` on macOS). Test all 9 states interactively in **[Companion Sandbox](https://getqicheng.com/studio.html?tool=companion)**.

```json
{
  "schema": 1,
  "id": "com.example.star-orb",
  "name": "Star Orb Companion",
  "version": "1.0.0",
  "author": "Your Name",
  "description": "Minimal self-contained SVG desktop companion.",
  "kind": "companion",
  "companion": {
    "entry": "index.html",
    "width": 176,
    "height": 176,
    "shape": "rect"
  }
}
```

- **Window bounds:** `width` and `height` in `32–1024` DIP; `shape` is `"ellipse"` or `"rect"`.
- **Self-contained assets only:** Community companions must **not** reference external CDNs, remote fonts, or remote scripts (`http://` / `https://`).
- **Inbound host messages (`window.chrome.webview.addEventListener('message', ...)`):**
  - Receives `{"type": "presentation", "state": "<state>", "label": "<text>", "connected": true|false}`.
  - States: `offline`, `idle`, `thinking`, `executing`, `message`, `completed`, `paused`, `error`, `thread_ended` (plus optional voice states `listening`, `speaking`, `observing`).
- **Outbound host messages (`window.chrome.webview.postMessage(...)`):**
  - Only 4 commands are accepted by the host (all others are ignored):
    - `{"type": "ready"}` — companion page initialized
    - `{"type": "show_chat"}` — open the main Qicheng workspace
    - `{"type": "drag"}` — initiate native OS window drag
    - `{"type": "menu"}` — open the native companion right-click menu

#### 2.4 Connector Plugin (`kind: "connector"`)

Registers an external MCP server (`stdio` local command or `http` Streamable HTTP over `https://`) for the desktop agent. Generate multi-client configs safely in **[Connector Wizard](https://getqicheng.com/studio.html?tool=connector)**.

```json
{
  "schema": 1,
  "id": "com.example.github-mcp",
  "name": "GitHub MCP Connector",
  "version": "1.0.0",
  "author": "Your Name",
  "description": "Connects Qicheng to @modelcontextprotocol/server-github over stdio.",
  "kind": "connector",
  "connector": {
    "transport": "stdio",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-github"],
    "secrets": [
      {
        "name": "github_token",
        "label": "GitHub Personal Access Token",
        "env": "GITHUB_PERSONAL_ACCESS_TOKEN"
      }
    ]
  }
}
```

- **`transport: "stdio"`:** requires `command` (`<= 260` bytes), optional `args` (`<= 64` items, each `<= 1024` bytes), no `url`. Secrets use `"env"` (`^[A-Z0-9_]{1,64}$`).
- **`transport: "http"`:** requires `url` starting with `https://` (`<= 2048` bytes, no whitespace), no `command`, empty `args`. Secrets use `"header"` (`^[A-Za-z0-9-]{1,64}$`, excluding reserved HTTP/MCP headers) and optional `"prefix"` (e.g. `"Bearer "`).
- **`secrets` slot rules:** Max `8` slots; `name` must match `^[a-z0-9_]{1,32}$`; `label` `<= 60` chars. **Never embed real API keys or tokens in `qidi-plugin.json`.** Qicheng seals user-entered tokens locally via OS encryption (`connector-secrets.bin`, Windows DPAPI / macOS user protection).

---

### 3. Security Sandbox Guarantees

1. **Zero Account/Screen Leakage:** Companion pages run in an isolated origin (`https://qidi-plugins.local/`) and cannot read your account, session cookies, chat transcripts, clipboard, or screen frames, nor navigate to external websites.
2. **Declarative Themes:** Theme plugins can only set hex colors from the 18 allowlisted CSS variables plus an optional local background image.
3. **Human-in-the-Loop Menus:** Menu plugins only populate the chat input box; they cannot auto-submit tasks or bypass confirmation prompts.
4. **OS-Sealed Connector Secrets:** Connector manifests declare secret slots only; actual tokens are stored encrypted per user on the local machine (`connector-secrets.bin`).
5. **No Symlinks / Path Traversal:** Both Qicheng's installer and the `open-desktop-skills` CI validator reject symlinks, `..`, backslashes, absolute paths, binaries, and leaked secrets.

---

### 4. Submit Your Extension in 3 Steps (via `open-desktop-skills`)

1. **Build visually or locally:** Create your folder in **[Qicheng Visual Plugin Studio](https://getqicheng.com/studio.html)** or clone **[jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)** and place your package under `skills/<id>/`, `connectors/<id>/`, `themes/<id>/`, or `companions/<id>/`.
2. **Register it in `registry/catalog.json`** (and `registry/skills.json` for dual-format skills) inside `open-desktop-skills`.
3. **Validate locally & open a Pull Request against `jackjame2/open-desktop-skills`:**
   ```bash
   python tools/validate_skills.py
   ```
   Ensure the validator exits with `0`, then open a PR on [`jackjame2/open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills/pulls).

---

<a id="简体中文指南"></a>
## 简体中文指南

启程 Qicheng 采用类似 **Obsidian / Raycast 的本地开放插件架构**。桌面核心引擎之外的可扩展能力——右键快捷菜单（`menu`）、外观配色主题（`theme`）、悬浮桌面伙伴（`companion`）与外部 MCP 连接器（`connector`）——全部以纯静态插件文件夹 + `qidi-plugin.json`（`schema: 1`）清单形式分发，完全透明、可审计、保存在用户本机。

- **统一开放生态仓库：** [https://github.com/jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)（全部 13 款扩展唯一托管地）
- **统一机器可读索引：** [`registry/catalog.json`](https://github.com/jackjame2/open-desktop-skills/blob/main/registry/catalog.json)
- **开放技能与实战工作台：** [https://getqicheng.com/plugins.html](https://getqicheng.com/plugins.html)
- **可视化插件制作工坊 Studio（零代码捏造 + 实时校验 + `.zip` 导出）：** [https://getqicheng.com/studio.html](https://getqicheng.com/studio.html)
- **客户端版本要求：** 宿主协议 `>= 5`（`connector` 需 `>= 0.4.7`，`menu` 需 `>= 0.4.8`）
- **本机插件目录：**
  - **Windows：** `%LOCALAPPDATA%\Qidi2\plugins\<插件编号>\`
  - **macOS：** `~/Library/Application Support/Qidi2/plugins/<插件编号>/`
- **用户安装方式：** 在 [可视化制作工坊 Studio](https://getqicheng.com/studio.html) 导出 `.zip` 并解压，或从 [`open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills) 获取插件目录 → 打开启程桌面端 **设置 → 插件 → 安装** → 选中与插件 `id` 同名的文件夹即可零改名导入。

---

### 1. 清单规范（`qidi-plugin.json`，`schema: 1`）

每个插件必须放在与 `id` **完全同名**的文件夹内，根目录包含不超过 `64 KiB` 的 `qidi-plugin.json`（严格模式，**禁止未声明字段**）：

| 字段 | 校验要求 |
| :--- | :--- |
| `schema` | 固定整数 `1` |
| `id` | `1–64` 位，仅允许小写字母、数字、`.`、`-`，必须以字母或数字开头，不含 `..`，且**必须与文件夹名完全一致** |
| `name` | 非空字符串，最多 `60` 个字符 |
| `version` | `1–32` 位 ASCII，仅允许字母、数字、`.`、`-`、`+`（如 `1.0.0`） |
| `author` | 可选，最多 `60` 个字符 |
| `description` | 可选，最多 `300` 个字符 |
| `kind` | 支持 `"menu"`（菜单）、`"theme"`（主题）、`"companion"`（伙伴）、`"connector"`（连接器） |
| 相对路径 | 仅限插件文件夹内相对路径，严禁 `..`、盘符（`:`）、绝对路径与反斜杠（`\`） |
| 快捷方式/链接 | 插件文件夹内**禁止包含任何软链接或快捷方式** |

---

### 2. 四类社区插件说明

1. **菜单插件 / 双格式技能（`kind: "menu"`）：**
   - 往桌面伙伴和托盘右键菜单追加最多 `12` 个任务项；每项仅允许 `label`（`<= 24` 字，无控制字符）和 `task`（`<= 2000` 字，无空字符）两个字段。
   - 点击菜单项只会把 `task` 填入主页面输入框（输入框已有内容时不覆盖），**插件绝不自动发送**，始终由用户确认。
2. **主题插件（`kind: "theme"`）：**
   - 基于 `base: "classic"` 或 `"claude"`，在 `vars` 中覆盖最多 `18` 个白名单 CSS 颜色变量（`--bg`、`--panel`、`--panel-2`、`--card`、`--line`、`--line-2`、`--ink`、`--ink-2`、`--ink-3`、`--violet`、`--violet-bg`、`--violet-hover`、`--green`、`--green-bg`、`--blue`、`--danger`、`--btn-bg`、`--btn-fg`），颜色值必须为 `#rgb`、`#rrggbb` 或 `#rrggbbaa`。
   - 可选配置本地背景图 `background`、`tint`（`0–100`）与 `blur`（`0–255`）。
3. **伙伴插件（`kind: "companion"`）：**
   - 配置 `entry`、`width`（`32–1024`）、`height`（`32–1024`）与 `shape`（`"ellipse"` 或 `"rect"`）。
   - 页面运行在独立隔离源（`https://qidi-plugins.local/<id>/<entry>`），**禁止引入外部 CDN、远程脚本或外链字体**。
   - 通过 `window.chrome.webview.addEventListener('message', ...)` 接收 `{type: "presentation", state, label, connected}`（响应 `offline / idle / thinking / executing / message / completed / paused / error / thread_ended`），通过 `window.chrome.webview.postMessage(...)` 仅可发送 `ready`、`show_chat`、`drag`、`menu` 四条指令。
4. **连接器插件（`kind: "connector"`）：**
   - 支持 `stdio`（本机命令，如 `npx -y @playwright/mcp@latest`）或 `http`（`https://` Streamable HTTP MCP）。
   - 如需令牌，仅在 `secrets` 中声明槽位（`name` 仅限小写字母/数字/下划线 `<= 32` 位，`stdio` 用大写 `env`，`http` 用 `header` + 可选 `prefix`），**严禁把任何真实 API Key 或 Token 写进清单**；客户端会用本机系统级加密（如 Windows DPAPI）单独保存为 `connector-secrets.bin`。

---

### 3. 三步提交你的社区扩展（提交至 `open-desktop-skills`）

1. **可视化制作或新建目录：** 直接在 **[可视化制作工坊 Studio](https://getqicheng.com/studio.html)** 生成并导出插件包，或克隆 **[jackjame2/open-desktop-skills](https://github.com/jackjame2/open-desktop-skills)** 并在对应分类目录（`skills/`、`connectors/`、`themes/`、`companions/`）下放入插件文件夹。
2. **登记统一索引：** 在 `open-desktop-skills` 的 `registry/catalog.json`（双格式技能同时更新 `registry/skills.json`）补充条目。
3. **本地校验并提交 PR：**
   ```bash
   python tools/validate_skills.py
   ```
   确认全部校验 100% 通过后向 [`jackjame2/open-desktop-skills`](https://github.com/jackjame2/open-desktop-skills/pulls) 发起 Pull Request，GitHub Actions 将自动复核。
