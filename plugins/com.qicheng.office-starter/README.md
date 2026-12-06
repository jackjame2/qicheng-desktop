# 日常办公效率套件 (`com.qicheng.office-starter`)

**Kind:** `menu` · **Version:** `1.0.0` · **Min Host Protocol:** `5` (Qicheng Desktop `>= 0.4.8`)

Adds 5 practical everyday zero-code office shortcuts to your Qicheng Desktop companion right-click menu and system tray menu:

1. **整理桌面文件** — Scans desktop files, proposes category folders, asks for confirmation before moving (never deletes files or shortcuts).
2. **长网页提炼摘要** — Summarizes the active browser page into key takeaways, facts, and action items without hallucinating.
3. **剪贴板文字润色** — Reads your clipboard and returns polished formal and casual rewrites for review (never auto-sends).
4. **整理会议纪要** — Converts raw notes into structured Markdown meeting minutes with an owner/deadline action table.
5. **按规则批量重命名** — Previews a full before/after rename table and waits for explicit confirmation before renaming files.

## Safety Behavior

Menu plugins **never send messages automatically**. Clicking any menu item only fills the Qicheng chat input box (and will not overwrite existing text), leaving you in full control to review, edit, or press Enter.

## How to Install (安装方法)

1. Download or clone this repository and locate the folder `plugins/com.qicheng.office-starter/`.
2. Open **Qicheng Desktop** → **设置 → 插件 → 安装** (**Settings → Plugins → Install**).
3. Select the `com.qicheng.office-starter` folder. The 5 items appear immediately in the companion right-click menu.
