# 黑曜星芒极简伙伴 (`com.qicheng.companion-minimal-star`)

**Kind:** `companion` · **Window:** `176×176` (`rect`) · **Version:** `1.0.0` · **Min Host Protocol:** `5`

A 100% self-contained obsidian & champagne 4-point star SVG desktop companion with zero external CDNs, fonts, or network requests.

## Supported Presentation States

Listens on `window.chrome.webview.addEventListener('message', ...)` for `{ "type": "presentation", "state", "label", "connected" }`:

- `offline` — Dimmed static obsidian emblem
- `idle` — Gentle breathing glow and subtle float
- `thinking` — Smooth champagne orbital ring spin + soft pulse
- `executing` — Crisp energetic orbit sweep + active star pulse
- `message` — Warm champagne-rose status dot + ring highlight
- `completed` — Calm emerald-gold confirmation ring
- `paused` — Muted pause freeze indicator
- `error` — Coral alert ring + status indicator

## Interactions (Host Protocol)

- **Double-click** (or `Enter` / `Space`): sends `{"type": "show_chat"}`
- **Drag** (`> 5px` pointer movement): sends `{"type": "drag"}`
- **Right-click**: sends `{"type": "menu"}`
- **On load**: sends `{"type": "ready"}`

## How to Install (安装方法)

1. Download or clone this repository and locate `plugins/com.qicheng.companion-minimal-star/`.
2. Open **Qicheng Desktop** → **设置 → 插件 → 安装** (**Settings → Plugins → Install**).
3. Select the `com.qicheng.companion-minimal-star` folder, then choose **黑曜星芒极简伙伴** in the **伙伴精灵** card.
