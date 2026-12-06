<div align="center">

<img src="assets/og-card.jpg" alt="启程 Qicheng — 纯 Rust 原生桌面 AI 助手与双向 MCP 枢纽" width="100%" />

# 启程 Qicheng（Qicheng Desktop）

**100% 纯 Rust 原生桌面 Computer Use 引擎与双向 MCP 枢纽（支持 Windows 与 macOS）。**  
**一句话直接驱动真实电脑干活，1 行命令把 Claude Code 或 Grok 接到你的真实桌面。**

[![官网首页](https://img.shields.io/badge/官网-getqicheng.com-0c0b0a?style=flat-square)](https://getqicheng.com/)
[![English](https://img.shields.io/badge/English-getqicheng.com%2Fen.html-1f2937?style=flat-square)](https://getqicheng.com/en.html)
[![版本发布](https://img.shields.io/badge/Release-v0.4.28-2563eb?style=flat-square)](https://github.com/jackjame2/qicheng-desktop/releases/tag/v0.4.28)
[![MCP 文档](https://img.shields.io/badge/MCP-Streamable%20HTTP-059669?style=flat-square)](docs/mcp-api.md)
[![开放插件商城](https://img.shields.io/badge/开放插件商城-9%20款官方起步包-d97706?style=flat-square)](#开放插件商城)
[![CI 校验](https://github.com/jackjame2/qicheng-desktop/actions/workflows/validate-plugins.yml/badge.svg)](https://github.com/jackjame2/qicheng-desktop/actions/workflows/validate-plugins.yml)
[![文档协议](https://img.shields.io/badge/Docs%20License-MIT%20%2F%20Apache--2.0-6b7280?style=flat-square)](LICENSE-MIT)

[简体中文](README_CN.md) · [English](README.md) · [开放插件商城](#开放插件商城) · [插件开发指南](docs/PLUGIN_DEVELOPMENT.md) · [MCP / API 接入指南](docs/mcp-api.md) · [安全说明](SECURITY.md) · [官方网站](https://getqicheng.com/)

</div>

---

> **仓库说明：** 本仓库为 **启程 Qicheng（Qicheng Desktop）** 的官方公开文档、**开放社区插件商城（`qidi-plugin.json` `schema: 1`）**、版本 SHA-256 校验发布页、双向 MCP 接入指南与公开问题反馈区。客户端安装包通过官网 [https://getqicheng.com/](https://getqicheng.com/) 提供公开 SHA-256 校验下载，桌面核心引擎闭源并在物理隔离的私有仓库独立维护。

---

## 核心定位与四大场景

启程 Qicheng 采用 **100% 纯 Rust 原生架构**（Windows WGC/Win32 与 macOS ScreenCaptureKit/CoreGraphics），不依赖 Electron、Node.js、Python 或 Docker 虚拟机，装在现有办公电脑上即开即用：

| 使用场景 | 解决什么问题 | 官网专题入口 |
| :--- | :--- | :--- |
| **日常零代码 AI 自动办公** | 整理桌面文件、汇总长网页、写表格、写代码并在本机浏览器跑起来；右下角悬浮伙伴支持全自动、确认后执行与常驻语音 | [AI 自动办公](https://getqicheng.com/ai-automation.html) |
| **手机扫码免装 App 远程控机** | 电脑生成 60 秒一次性配对码与 6 位防窥码，微信或浏览器扫码打开端到端加密（E2EE）实时 `1280×800` 画面监工、派活、一键红键急停，休眠唤醒自动重连 | [手机远程控机](https://getqicheng.com/remote-control.html) |
| **中小企业零硬件轻量替代 RPA** | 直接装在公司现有电脑，零额外硬件、零外挂破解；支持只读客户盘点（零发送、零加好友、零改备注）、结合本地表格与 `客户登记表.csv` 做可控短批处理 | [企业轻量办公自动化](https://getqicheng.com/enterprise-rpa.html) |
| **开发者 Computer Use & 双向 MCP** | 1 行命令赋能 Claude Code / Grok / Cursor 操控真实多屏独立 DPI 桌面，并内置 4 个零 Node.js 本地连接器与 18 项原生插件 | [Computer Use 与 MCP](https://getqicheng.com/computer-use.html) |

- **免费下载体验**：直接从官网 [https://getqicheng.com/](https://getqicheng.com/) 下载安装，无需在网页提前付费，新设备登录后即赠免费体验额度，无强制月费、不自动扣费。

---

## 开发者 1 分钟接入双向 MCP

### 1. 在桌面端按需开启 MCP（默认关闭）

1. 下载并登录启程桌面客户端（Windows x64 或 macOS Universal2）。
2. 打开 **设置 → 插件 → 连接**，开启 **MCP 服务**。
3. 新建 API Key（如需外部 AI 操作键鼠，请勾选 **允许让启程操作电脑**；不勾选则为只读状态与截图密钥）。
4. 将密钥写入环境变量 `QIDI_API_KEY`（请勿将明文密钥提交到代码仓库）。

### 2. Claude Code CLI（1 行命令）

```bash
claude mcp add --scope user --transport http qicheng https://app.getqicheng.com/mcp \
  --header "Authorization: Bearer $QIDI_API_KEY"
```

### 3. Grok（xAI Responses API `tools` JSON）

```json
{
  "type": "mcp",
  "server_url": "https://app.getqicheng.com/mcp",
  "server_label": "qicheng",
  "authorization": "${QIDI_API_KEY}"
}
```

> **重要防坑提示（Grok / xAI）：** xAI 会自动在 `authorization` 字段前补全 `Bearer ` 前缀，因此该字段**只能填裸密钥（`${QIDI_API_KEY}`）**，切勿手动加 `Bearer `，否则会发送重复前缀触发 `401 duplicate_bearer_prefix`。

完整协议细节（含 OpenAI 兼容模型 `qidi-desktop` 与 REST/SSE 接口）请查阅 [`docs/mcp-api.md`](docs/mcp-api.md)。

---

## 8 个标准 Streamable HTTP MCP 工具（`qidi_*`）

| 工具名 | 权限要求 | 核心能力 |
| :--- | :--- | :--- |
| `qidi_run_task` | 需 `can_operate` | 向指定或当前在线电脑委派自然语言桌面任务（`wait_seconds` 默认 50s，最高 3600s；超时后后台继续运行并返回 `message_id`）。 |
| `qidi_get_task` | 已授权 Key | 按 `message_id` 长轮询（默认 50s，传 `0` 立即返回）并按序合并阶段性回复。 |
| `qidi_status` | 只读 | 查询目标电脑连线状态（`link_state`）、暂停状态与当前对话进展。 |
| `qidi_list_devices` | 只读 | 列出当前密钥可访问的全部在线/离线设备（`device_id`、名称、平台、暂停状态等）。 |
| `qidi_pause` | 需 `can_operate` | 暂停电脑端键鼠动作，同时保留当前对话上下文。 |
| `qidi_resume` | 需 `can_operate` | 恢复由外部接口或应用触发的暂停；**绝无法**解除用户在本机触发的物理急停锁。 |
| `qidi_screenshot` | 只读 | 只读截取目标桌面 PNG 画面（`max_width` 320–1920，默认 1280），以标准 MCP 多模态图片块与元数据返回。 |
| `qidi_stop_task` | 需 `can_operate` | 中止当前对话，并立即向设备下发暂停指令停止在途键鼠动作。 |

### 4 个零 Node.js 纯 Rust 内置连接器

- `builtin:filesystem`：本地文件读写、目录列表与结构化文件处理
- `builtin:clipboard`：Windows / macOS 原生剪贴板读写
- `builtin:system`：系统信息、安全命令、多显示器枚举与采集屏幕动态切换
- `builtin:market`：18 项原生插件市场与自定义 MCP 服务器（Playwright、Chrome DevTools、GitHub、Memory 等）扩展

---

## 开放插件商城

启程 Qicheng 采用类似 **Obsidian / Raycast 的开放本机插件体系**（`qidi-plugin.json`，`schema: 1`），支持右键快捷任务菜单（`menu`）、声明式配色主题（`theme`）、零外链隔离桌面伙伴（`companion`）与外部 MCP 连接器（`connector`），全部插件透明可审计、保存在本机、无需上传云端。

- **社区静态索引（机器可读）：** [`registry/plugins.json`](registry/plugins.json)
- **中英文插件开发与上架指南：** [`docs/PLUGIN_DEVELOPMENT.md`](docs/PLUGIN_DEVELOPMENT.md)
- **自动校验与源码防泄漏防火墙：** [`tools/validate_plugins.py`](tools/validate_plugins.py)（GitHub Actions 每次推送与 PR 自动执行）

### 官方起步插件目录（9 款开箱即装）

| 插件名称 | 插件编号与目录 | 类型 | 简介 |
| :--- | :--- | :--- | :--- |
| **日常办公效率套件** | [`com.qicheng.office-starter`](plugins/com.qicheng.office-starter/) | `menu` | 5 项零代码办公快捷任务：整理桌面文件、长网页提炼摘要、剪贴板文字润色、整理会议纪要、先预览后确认批量重命名 |
| **微信只读客户盘点** | [`com.qicheng.wechat-readonly-audit`](plugins/com.qicheng.wechat-readonly-audit/) | `menu` | 3 项严格只读客户盘点任务：全程只读、零发送、零加好友、零改备注、未读会话绝不编造内容 |
| **创作者多平台运营助手** | [`com.qicheng.creator-ops`](plugins/com.qicheng.creator-ops/) | `menu` | 4 项创作者快捷任务：抖音创作者中心写图文、闲鱼服务文案与主图整理、双周运营执行日历、短视频分镜脚本 |
| **开发者构建与联调套件** | [`com.qicheng.dev-builder`](plugins/com.qicheng.dev-builder/) | `menu` | 4 项工程师快捷任务：写互动网页并浏览器打开验证、Python 建模输出 Excel 表、检查本地项目目录结构、MCP 联调清单 |
| **暖黑曜香槟金主题** | [`com.qicheng.theme-obsidian-gold`](plugins/com.qicheng.theme-obsidian-gold/) | `theme` | 基于 Claude 排版的暖黑曜石深色 + 香槟金强调色配色，严格遵循 18 个白名单 CSS 颜色变量 |
| **暖象牙纸墨日间主题** | [`com.qicheng.theme-ivory-paper`](plugins/com.qicheng.theme-ivory-paper/) | `theme` | 面向白天长时间阅读与写作的暖象牙纸张低刺眼配色，温润棕铜与炭墨高对比排版 |
| **黑曜星芒极简伙伴** | [`com.qicheng.companion-minimal-star`](plugins/com.qicheng.companion-minimal-star/) | `companion` | 100% 本地自包含、零外部 CDN 的黑曜石四角星芒 SVG 桌面伙伴，平滑响应全部运行状态 |
| **Playwright 浏览器连接器** | [`com.qicheng.connector-playwright`](plugins/com.qicheng.connector-playwright/) | `connector` | 通过本机 `stdio` 接入 `@playwright/mcp@latest`，赋予启程结构化 DOM 浏览与页面验证能力 |
| **GitHub MCP 连接器** | [`com.qicheng.connector-github`](plugins/com.qicheng.connector-github/) | `connector` | 通过本机 `stdio` 接入 `@modelcontextprotocol/server-github`，仅声明 `GITHUB_PERSONAL_ACCESS_TOKEN` 槽位，绝不内置密钥 |

### 3 步本地安装插件

1. 下载或克隆本仓库，找到 `plugins/<插件编号>/` 文件夹。
2. 打开启程桌面客户端 → **设置 → 插件 → 安装**。
3. 选中该插件文件夹即可校验并复制到本机插件目录（Windows：`%LOCALAPPDATA%\Qidi2\plugins\<插件编号>\`；macOS：`~/Library/Application Support/Qidi2/plugins/<插件编号>\`）。

欢迎开发者与创作者提交自己的右键任务包、配色主题、桌面伙伴或 MCP 连接器！请查阅 [`docs/PLUGIN_DEVELOPMENT.md`](docs/PLUGIN_DEVELOPMENT.md) 或发起 [插件上架申请](https://github.com/jackjame2/qicheng-desktop/issues/new?template=submit_plugin.yml)。

---

## 硬件物理急停与安全红线

| 端侧 | 急停操作 | 安全机制 |
| :--- | :--- | :--- |
| **Windows 10 / 11** | `Ctrl+Alt+Pause` 或 `Ctrl+Alt+End` | 离线本机物理急停，优先级永远高于云端与 MCP |
| **macOS 13+** | `Ctrl+Option+Escape` 或 **菜单栏一键急停** | 原生快捷键或顶部菜单栏随时叫停 |
| **手机 E2EE 远程端** | 红色 **急停按钮** | 端到端加密通道一键暂停本机操作 |

- **本机急停不可被远程解锁**：外部 `qidi_resume` 绝无法解除用户在本机触发的物理急停锁定。
- **像素复核与透明审计**：关键操作前执行 `96×96` 像素局部复核；所有外部 MCP/API 指令在桌面聊天区均清晰标注 `[via 密钥名称]`。
- **云端零截图落盘与数据留在本机**：桌面帧仅用于实时推理或 E2EE 远程监工，云端不持久化留存用户截图；本机凭据由 Windows DPAPI 等系统级机制保护，业务表格留在本机，绝不对第三方软件做内存注入或协议破解。

详见 [`SECURITY.md`](SECURITY.md)。

---

## 真实场景脱敏实录

<table>
  <tr>
    <td width="50%">
      <img src="assets/shot-desktop-home.webp" alt="启程桌面端主界面" width="100%" />
      <p align="center"><strong>纯 Rust 原生桌面端</strong> — 自然语言下达任务，随时切换全自动、确认后执行与常驻语音。</p>
    </td>
    <td width="50%">
      <img src="assets/shot-plugin-market.webp" alt="启程 18 项插件市场与双向 MCP" width="100%" />
      <p align="center"><strong>18 项插件市场与双向 MCP</strong> — 4 个零 Node.js 内置连接器 + 1 行开放外部 MCP。</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/case-coding-starlab.webp" alt="自动写代码并在本机浏览器跑出交互网页" width="100%" />
      <p align="center"><strong>写代码并自动跑出交互网页</strong> — 生成完整前端代码并在本机浏览器实时验证。</p>
    </td>
    <td width="50%">
      <img src="assets/case-go-board.webp" alt="识别 19 路围棋棋盘并完成真实落子对局" width="100%" />
      <p align="center"><strong>真实对弈 19 路围棋</strong> — 复杂桌面视觉定位与连续多步策略精准执行。</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/case-douyin-creator.webp" alt="操作抖音创作者中心撰写排版图文" width="100%" />
      <p align="center"><strong>操作抖音创作者中心写图文</strong> — 自动撰写文案、排版并预览内容。</p>
    </td>
    <td width="50%">
      <img src="assets/case-xianyu-listings.webp" alt="闲鱼自动写文案配图并批量上架" width="100%" />
      <p align="center"><strong>闲鱼批量上架流程</strong> — 自动整理服务文案、主图配图与清单核对。</p>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <p align="center">
        <img src="assets/shot-mobile-remote.webp" alt="60 秒二维码 E2EE 手机远程监工画面" width="60%" />
      </p>
      <p align="center"><strong>手机 60 秒扫码 E2EE 实时监工</strong> — 微信/浏览器免装 App 实时看 <code>1280×800</code> 画面、派活与红键急停。</p>
    </td>
  </tr>
</table>

---

## v0.4.28 官方下载与 SHA-256 校验表

请通过官网 **[https://getqicheng.com/](https://getqicheng.com/)** 下载，或使用下方官方直链并在安装前核对 SHA-256：

- **公开发布清单：** [`public-download-manifest.json`](https://getqicheng.com/downloads/0.4.28/candidate/public-download-manifest.json)

| 平台与安装包 | 字节数 | 官方 SHA-256 校验值 |
| :--- | ---: | :--- |
| **[Windows 64 位安装程序 `.exe`（推荐）](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnifiedSetup-0.4.28-x64-candidate.exe)** | `138,257,408` | `ac92fbf625abe67b2252a10bf08399c6b59a73922b63f6f9492a58e27f1d2b50` |
| **[macOS Universal2 `.dmg`（推荐 · Apple Silicon & Intel）](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnified-0.4.28-macos-universal2-candidate.dmg)** | `165,450,665` | `46ae319bc22ad849e0d5fe6d4ac11022155bf8fa0fe463070b5e52c77591081a` |
| [Windows 64 位 `.msi` 安装包](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnifiedClient-0.4.28-x64-candidate.msi) | `136,372,224` | `7ec68c192ab83a742ca3b9993a2d13f236515e2b226b0d21d2a1ab895e8f793a` |
| [Windows 64 位便携 `.zip` 包](https://getqicheng.com/downloads/0.4.28/candidate/Qidi-0.4.28-windows-x86_64-candidate.zip) | `138,710,413` | `b4b29d001bc2126fa6b84ff149336a610ef779d8291d5f9798efa00ccb1dc33d` |
| [macOS Universal2 `.app.zip` 应用包](https://getqicheng.com/downloads/0.4.28/candidate/QidiUnified-0.4.28-macos-universal2-candidate.app.zip) | `159,127,491` | `f6630dc47091065c1e6b4cd86fa25f498f0f51661687292d1aa8fac753f0a70c` |

### 本地核验命令

```powershell
# Windows PowerShell
Get-FileHash -Algorithm SHA256 .\QidiUnifiedSetup-0.4.28-x64-candidate.exe
```

```bash
# macOS 终端
shasum -a 256 QidiUnified-0.4.28-macos-universal2-candidate.dmg
```

> **首次安装安全提示说明：** 快速迭代期间暂未采购 EV 代码签名与苹果公证。请先核对上方 SHA-256，确认一致后：Windows SmartScreen 点击 **更多信息 → 仍要运行**；macOS 前往 **系统设置 → 隐私与安全性 → 仍要打开**，并按提示开启「辅助功能」与「屏幕录制」权限。

---

## 官方入口与反馈

- **官网首页：** https://getqicheng.com/
- **英文介绍页：** https://getqicheng.com/en.html
- **AI 自动办公：** https://getqicheng.com/ai-automation.html
- **手机扫码远程控机：** https://getqicheng.com/remote-control.html
- **企业轻量办公自动化：** https://getqicheng.com/enterprise-rpa.html
- **开发者 Computer Use & MCP 专题：** https://getqicheng.com/computer-use.html
- **问题反馈与需求建议：** [GitHub Issues](https://github.com/jackjame2/qicheng-desktop/issues)
- **安全漏洞私密上报：** [GitHub Security Advisories](https://github.com/jackjame2/qicheng-desktop/security/advisories/new)
- **文档协议：** 双协议开源 [MIT](LICENSE-MIT) / [Apache-2.0](LICENSE-APACHE)
