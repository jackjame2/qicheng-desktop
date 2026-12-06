# 微信只读客户盘点 (`com.qicheng.wechat-readonly-audit`)

**Kind:** `menu` · **Version:** `1.0.0` · **Min Host Protocol:** `5` (Qicheng Desktop `>= 0.4.8`)

A strictly read-only customer audit and follow-up planner for teams using desktop WeChat alongside local spreadsheets (such as `客户登记表.csv`).

## Strict Read-Only Safety Invariants

Every task template in this plugin explicitly enforces:
- **全程只读 (Strictly Read-Only)** — Visual inspection only; never performs memory injection, protocol hooking, or client tampering.
- **零发送 (Zero Auto-Send)** — Never types into chat input boxes or clicks Send.
- **零加好友 (Zero Auto-Add)** — Never sends friend requests or group invites.
- **零改备注 (Zero Profile Mutation)** — Never edits contact remarks, tags, or group settings.
- **未读会话绝不编造 (Zero Fabrication of Unread Messages)** — Unopened/unread conversations are logged strictly as visible metadata and marked for human review.

## Included Menu Items

1. **微信只读盘点客户生成报告** — Audits visible recent customer threads read-only and saves a structured Markdown report locally.
2. **生成本周优先跟进清单** — Cross-references local CSV/spreadsheet records with visible context to prioritize P0/P1/P2 follow-ups and draft copy-pasteable messages locally.
3. **导出未读提醒不编造内容** — Lists unread sidebar items strictly from visible labels without opening or fabricating message contents.

## How to Install (安装方法)

1. Download or clone this repository and locate `plugins/com.qicheng.wechat-readonly-audit/`.
2. Open **Qicheng Desktop** → **设置 → 插件 → 安装** (**Settings → Plugins → Install**).
3. Select the `com.qicheng.wechat-readonly-audit` folder.
