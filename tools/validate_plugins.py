#!/usr/bin/env python3
"""Validator and Hard Source-Leak Firewall for the Qicheng Desktop Plugin Marketplace.

Python 3 stdlib-only. Verifies:
  1. Hard Source-Leak Firewall across every tracked & working-tree file:
     - Zero symlinks
     - Zero forbidden source/binary/secret file extensions
     - Zero forbidden private directory paths
     - Zero private/PII fingerprints or leaked credentials
  2. Strict schema: 1 validation for every plugin under plugins/<id>/
  3. 100% parity between plugins/<id>/qidi-plugin.json and registry/plugins.json
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = REPO_ROOT / "plugins"
REGISTRY_PATH = REPO_ROOT / "registry" / "plugins.json"
EXPECTED_RAW_PREFIX = "https://raw.githubusercontent.com/jackjame2/qicheng-desktop/main/"

MAX_MANIFEST_BYTES = 64 * 1024
MAX_MENU_ITEMS = 12
MAX_CONNECTOR_ARGS = 64
MAX_CONNECTOR_SECRETS = 8

ALLOWED_COMMUNITY_KINDS = {"menu", "theme", "companion", "connector"}
ALLOWED_MANIFEST_KEYS = {
    "schema",
    "id",
    "name",
    "version",
    "author",
    "description",
    "kind",
    "companion",
    "theme",
    "connector",
    "menu",
}
ALLOWED_MENU_KEYS = {"items"}
ALLOWED_MENU_ITEM_KEYS = {"label", "task"}
ALLOWED_THEME_KEYS = {"base", "vars", "background", "tint", "blur"}
ALLOWED_COMPANION_KEYS = {"entry", "width", "height", "shape"}
ALLOWED_CONNECTOR_KEYS = {"transport", "url", "command", "args", "secrets"}
ALLOWED_SECRET_KEYS = {"name", "label", "header", "env", "prefix"}

THEME_VARIABLES = {
    "--bg",
    "--panel",
    "--panel-2",
    "--card",
    "--line",
    "--line-2",
    "--ink",
    "--ink-2",
    "--ink-3",
    "--violet",
    "--violet-bg",
    "--violet-hover",
    "--green",
    "--green-bg",
    "--blue",
    "--danger",
    "--btn-bg",
    "--btn-fg",
}

FORBIDDEN_HTTP_HEADERS = {
    "host",
    "content-length",
    "content-type",
    "accept",
    "mcp-session-id",
    "mcp-protocol-version",
}

REQUIRED_REGISTRY_KEYS = {
    "id",
    "name",
    "name_en",
    "version",
    "author",
    "kind",
    "category",
    "tags",
    "summary",
    "summary_en",
    "path",
    "manifest_url",
    "min_host_protocol",
    "safety_notes",
    "verified_official",
}

# Hard Source-Leak Firewall rules
FORBIDDEN_EXTENSIONS = {
    ".rs",
    ".toml",
    ".lock",
    ".ps1",
    ".sh",
    ".exe",
    ".msi",
    ".dmg",
    ".dll",
    ".pdb",
    ".env",
    ".key",
    ".pem",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".zip",
    ".mp4",
}

FORBIDDEN_DIR_SEGMENTS = {
    "crates",
    "deploy",
    "scripts",
    "ops-kit",
    "release",
    "target",
}

BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
}

# Salted SHA-256 fingerprints for private infrastructure/PII patterns so the
# public validator enforces them strictly without embedding sensitive literals.
FIREWALL_SALT = "qicheng-fw-v1:"
FORBIDDEN_FINGERPRINTS: list[tuple[int, str, str]] = [
    (8, "6d5e527c7ae3b16c3fcf25bbe0bae3a0a78d9e14f08c81c57a175e5280a6c965", "private_tunnel"),
    (15, "ce834e1c6d0c234712da73e23f3990f4058c3deb8a45be5b0766885513c1091d", "private_repo"),
    (8, "50c0aa414e7e122bdce64a3dcda391686184bd94bbebacc4492b50ddf7d5747b", "internal_key_prefix"),
    (17, "46f53f49486b790c3521cbd2cbdf4101c13eab782dfda51c6ada700fd8cfc7d3", "internal_daemon_token"),
    (11, "6e1c725cad15824d33ed77b1149b9e6b964bec1ab7dfd8da4021d1a0086b9c26", "blocked_phone_1"),
    (11, "d9eb512561838a5824633c12588140b7693658745730e8d3a7cfbad05a35cf92", "blocked_phone_2"),
    (10, "aa698e97fc79ca20a923f5e669ad6f5fea8edfac17cf40635b04e307717cba05", "blocked_handle"),
]
FINGERPRINT_LENGTHS = sorted({length for length, _, _ in FORBIDDEN_FINGERPRINTS})
FINGERPRINT_LOOKUP = {digest: label for _, digest, label in FORBIDDEN_FINGERPRINTS}

TOKEN_RE = re.compile(r"[a-z0-9_./-]{8,}")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9.-]{0,63}$")
VERSION_RE = re.compile(r"^[A-Za-z0-9.+-]{1,32}$")
COLOR_RE = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
SECRET_NAME_RE = re.compile(r"^[a-z0-9_]{1,32}$")
ENV_NAME_RE = re.compile(r"^[A-Z0-9_]{1,64}$")
HEADER_NAME_RE = re.compile(r"^[A-Za-z0-9-]{1,64}$")
EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)

# Generic credential / PII regexes constructed without self-matching literals
PEM_BLOCK_RE = re.compile(r"-" * 5 + r"BEGIN\b")
GH_TOKEN_RE = re.compile(r"\bgh" + r"[po]_[A-Za-z0-9_]*")
GH_PAT_RE = re.compile(r"\bgithub_" + r"pat_[A-Za-z0-9_]{12,}")
GENERIC_SK_RE = re.compile(r"\bsk-" + r"(?:proj-|ant-)?[A-Za-z0-9_-]{24,}")
CN_MOBILE_RE = re.compile(r"(?<![0-9A-Fa-f])1[3-9]\d{9}(?![0-9A-Fa-f])")
INTERNAL_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:" + "|".join(sorted(FORBIDDEN_DIR_SEGMENTS)) + r")/"
)
INTERNAL_PATH_EXEMPT = {".gitignore", "tools/validate_plugins.py"}


def is_exact_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def has_control_char(text: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in text)


def safe_relative_path(raw: str) -> Path | None:
    if not isinstance(raw, str) or not raw or len(raw.encode("utf-8")) > 200:
        return None
    if "\\" in raw or ":" in raw or raw.startswith("/") or "\x00" in raw:
        return None
    parts = raw.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    return Path(*parts)


def collect_repo_files(repo_root: Path) -> list[Path]:
    """Collect all git-tracked files plus non-.git working-tree files."""
    files: set[Path] = set()

    # 1. All git-tracked files (if inside a git repo)
    try:
        proc = subprocess.run(
            ["git", "--no-optional-locks", "ls-files", "-z"],
            cwd=str(repo_root),
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            for item in proc.stdout.split(b"\x00"):
                if item:
                    rel = item.decode("utf-8", errors="surrogateescape")
                    p = repo_root / rel
                    if p.exists() or p.is_symlink():
                        files.add(p)
    except OSError:
        pass

    # 2. All working-tree files (excluding .git and __pycache__)
    for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
        dirnames[:] = [
            d for d in dirnames if d not in {".git", "__pycache__"}
        ]
        base = Path(dirpath)
        for d in list(dirnames):
            candidate = base / d
            if candidate.is_symlink():
                files.add(candidate)
        for fname in filenames:
            files.add(base / fname)

    return sorted(files)


def scan_firewall(repo_root: Path, errors: list[str]) -> int:
    """Enforce the Hard Source-Leak Firewall on all tracked & working-tree files."""
    repo_files = collect_repo_files(repo_root)
    for path in repo_files:
        rel_posix = path.relative_to(repo_root).as_posix()

        # 1. Symlink prohibition
        if path.is_symlink():
            errors.append(f"[firewall] Symlink forbidden: {rel_posix}")
            continue

        # 2. Forbidden directory segments
        parts_lower = [part.lower() for part in path.relative_to(repo_root).parts[:-1]]
        for seg in parts_lower:
            if seg in FORBIDDEN_DIR_SEGMENTS:
                errors.append(f"[firewall] Forbidden directory '{seg}/' in path: {rel_posix}")

        # 3. Forbidden filenames & extensions
        name_lower = path.name.lower()
        suffix_lower = path.suffix.lower()
        if (
            suffix_lower in FORBIDDEN_EXTENSIONS
            or name_lower in {"cargo.toml", "cargo.lock", ".env"}
            or name_lower.startswith(".env.")
            or ".env." in name_lower
        ):
            errors.append(f"[firewall] Forbidden file type/name: {rel_posix}")
            continue

        if not path.is_file() or suffix_lower in BINARY_EXTENSIONS:
            continue

        # 4. Text content scan
        try:
            raw_bytes = path.read_bytes()
        except OSError as exc:
            errors.append(f"[firewall] Cannot read {rel_posix}: {exc}")
            continue

        if b"\x00" in raw_bytes:
            errors.append(f"[firewall] Unexpected binary/NUL bytes in text file: {rel_posix}")
            continue

        text = raw_bytes.decode("utf-8", errors="replace")
        text_lower = text.lower()

        # 4a. Salted SHA-256 fingerprint scan over candidate tokens
        seen_hits: set[str] = set()
        for match in TOKEN_RE.finditer(text_lower):
            token = match.group(0)
            tlen = len(token)
            for flen in FINGERPRINT_LENGTHS:
                if tlen < flen:
                    continue
                for idx in range(tlen - flen + 1):
                    window = token[idx : idx + flen]
                    digest = hashlib.sha256((FIREWALL_SALT + window).encode("utf-8")).hexdigest()
                    label = FINGERPRINT_LOOKUP.get(digest)
                    if label and label not in seen_hits:
                        seen_hits.add(label)
                        errors.append(
                            f"[firewall] Forbidden private/PII pattern ({label}) in {rel_posix}"
                        )

        # 4b. Generic secret / credential / mobile PII regexes
        if PEM_BLOCK_RE.search(text):
            errors.append(f"[firewall] PEM private key/block header detected in {rel_posix}")
        if GH_TOKEN_RE.search(text) or GH_PAT_RE.search(text):
            errors.append(f"[firewall] GitHub token prefix detected in {rel_posix}")
        if GENERIC_SK_RE.search(text):
            errors.append(f"[firewall] Secret API key pattern detected in {rel_posix}")
        if CN_MOBILE_RE.search(text):
            errors.append(f"[firewall] Possible 11-digit mobile number PII detected in {rel_posix}")

        # 4c. Internal private repository path references in public prose/plugins
        if rel_posix not in INTERNAL_PATH_EXEMPT:
            m = INTERNAL_PATH_RE.search(text)
            if m:
                errors.append(
                    f"[firewall] Forbidden internal source path reference '{m.group(0)}' in {rel_posix}"
                )

    return len(repo_files)


def validate_menu(plugin_id: str, menu: Any, errors: list[str]) -> None:
    if not isinstance(menu, dict):
        errors.append(f"[{plugin_id}] 'menu' must be an object")
        return
    unknown = set(menu.keys()) - ALLOWED_MENU_KEYS
    if unknown:
        errors.append(f"[{plugin_id}] unknown keys in 'menu': {sorted(unknown)}")
    items = menu.get("items")
    if not isinstance(items, list) or not (1 <= len(items) <= MAX_MENU_ITEMS):
        errors.append(f"[{plugin_id}] 'menu.items' must be an array of 1..{MAX_MENU_ITEMS} entries")
        return
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"[{plugin_id}] menu.items[{idx}] must be an object")
            continue
        if set(item.keys()) != ALLOWED_MENU_ITEM_KEYS:
            errors.append(
                f"[{plugin_id}] menu.items[{idx}] must contain ONLY 'label' and 'task', got {sorted(item.keys())}"
            )
            continue
        label = item.get("label")
        task = item.get("task")
        if (
            not isinstance(label, str)
            or not label.strip()
            or len(label) > 24
            or has_control_char(label)
        ):
            errors.append(
                f"[{plugin_id}] menu.items[{idx}].label invalid (non-empty, <=24 chars, no control chars)"
            )
        if not isinstance(task, str) or not task.strip() or len(task) > 2000 or "\x00" in task:
            errors.append(
                f"[{plugin_id}] menu.items[{idx}].task invalid (non-empty, <=2000 chars, no NUL)"
            )


def validate_theme(plugin_id: str, plugin_dir: Path, theme: Any, errors: list[str]) -> None:
    if not isinstance(theme, dict):
        errors.append(f"[{plugin_id}] 'theme' must be an object")
        return
    unknown = set(theme.keys()) - ALLOWED_THEME_KEYS
    if unknown:
        errors.append(f"[{plugin_id}] unknown keys in 'theme': {sorted(unknown)}")

    base = theme.get("base", "classic")
    if base not in {"classic", "claude"}:
        errors.append(f"[{plugin_id}] theme.base must be 'classic' or 'claude', got {base!r}")

    css_vars = theme.get("vars", {})
    if not isinstance(css_vars, dict):
        errors.append(f"[{plugin_id}] theme.vars must be an object")
    else:
        for var_name, var_val in css_vars.items():
            if var_name not in THEME_VARIABLES:
                errors.append(f"[{plugin_id}] theme.vars contains disallowed variable {var_name!r}")
            if not isinstance(var_val, str) or not COLOR_RE.match(var_val):
                errors.append(
                    f"[{plugin_id}] theme.vars[{var_name!r}] must be #rgb/#rrggbb/#rrggbbaa, got {var_val!r}"
                )

    bg = theme.get("background")
    if bg is not None:
        rel = safe_relative_path(bg)
        if rel is None:
            errors.append(f"[{plugin_id}] theme.background must be a safe relative path")
        else:
            bg_file = plugin_dir / rel
            if not bg_file.is_file() or bg_file.is_symlink():
                errors.append(f"[{plugin_id}] theme.background file missing or symlink: {bg}")

    tint = theme.get("tint")
    if tint is not None and (not is_exact_int(tint) or not (0 <= tint <= 100)):
        errors.append(f"[{plugin_id}] theme.tint must be integer 0..100")

    blur = theme.get("blur")
    if blur is not None and (not is_exact_int(blur) or not (0 <= blur <= 255)):
        errors.append(f"[{plugin_id}] theme.blur must be integer 0..255")


def validate_companion(plugin_id: str, plugin_dir: Path, comp: Any, errors: list[str]) -> None:
    if not isinstance(comp, dict):
        errors.append(f"[{plugin_id}] 'companion' must be an object")
        return
    unknown = set(comp.keys()) - ALLOWED_COMPANION_KEYS
    if unknown:
        errors.append(f"[{plugin_id}] unknown keys in 'companion': {sorted(unknown)}")
    missing = ALLOWED_COMPANION_KEYS - set(comp.keys())
    if missing:
        errors.append(f"[{plugin_id}] missing keys in 'companion': {sorted(missing)}")

    entry = comp.get("entry")
    rel = safe_relative_path(entry) if isinstance(entry, str) else None
    if rel is None:
        errors.append(f"[{plugin_id}] companion.entry must be a safe relative path")
    else:
        entry_file = plugin_dir / rel
        if not entry_file.is_file() or entry_file.is_symlink():
            errors.append(f"[{plugin_id}] companion.entry file missing or symlink: {entry}")
        else:
            html = entry_file.read_text(encoding="utf-8", errors="replace")
            if EXTERNAL_URL_RE.search(html):
                errors.append(
                    f"[{plugin_id}] companion entry must be 100% self-contained with zero external http(s) URLs"
                )
            if "window.chrome" not in html or "postMessage" not in html or "presentation" not in html:
                errors.append(
                    f"[{plugin_id}] companion entry should implement WebView presentation & postMessage bridge"
                )

    for dim in ("width", "height"):
        val = comp.get(dim)
        if not is_exact_int(val) or not (32 <= val <= 1024):
            errors.append(f"[{plugin_id}] companion.{dim} must be integer 32..1024")

    shape = comp.get("shape")
    if shape not in {"ellipse", "rect"}:
        errors.append(f"[{plugin_id}] companion.shape must be 'ellipse' or 'rect'")


def validate_connector(plugin_id: str, conn: Any, errors: list[str]) -> None:
    if not isinstance(conn, dict):
        errors.append(f"[{plugin_id}] 'connector' must be an object")
        return
    unknown = set(conn.keys()) - ALLOWED_CONNECTOR_KEYS
    if unknown:
        errors.append(f"[{plugin_id}] unknown keys in 'connector': {sorted(unknown)}")

    transport = conn.get("transport")
    url = conn.get("url")
    command = conn.get("command")
    args = conn.get("args", [])
    secrets = conn.get("secrets", [])

    def plain(text: Any, max_bytes: int) -> bool:
        return (
            isinstance(text, str)
            and bool(text)
            and len(text.encode("utf-8")) <= max_bytes
            and not has_control_char(text)
        )

    if not isinstance(args, list):
        errors.append(f"[{plugin_id}] connector.args must be an array")
        args = []

    if transport == "http":
        if (
            not isinstance(url, str)
            or not url.startswith("https://")
            or not plain(url, 2048)
            or any(ch.isspace() for ch in url)
            or command is not None
            or len(args) > 0
        ):
            errors.append(f"[{plugin_id}] invalid http connector configuration")
    elif transport == "stdio":
        if (
            not plain(command, 260)
            or url is not None
            or len(args) > MAX_CONNECTOR_ARGS
            or any(
                not isinstance(a, str)
                or len(a.encode("utf-8")) > 1024
                or has_control_char(a)
                for a in args
            )
        ):
            errors.append(f"[{plugin_id}] invalid stdio connector configuration")
    elif transport == "builtin":
        if (
            not plain(command, 260)
            or not command.startswith("builtin:")
            or len(command) <= len("builtin:")
            or any(ch.isspace() for ch in command)
            or url is not None
            or len(args) > MAX_CONNECTOR_ARGS
        ):
            errors.append(f"[{plugin_id}] invalid builtin connector configuration")
    else:
        errors.append(f"[{plugin_id}] connector.transport must be 'stdio', 'http', or 'builtin'")
        return

    if not isinstance(secrets, list) or len(secrets) > MAX_CONNECTOR_SECRETS:
        errors.append(f"[{plugin_id}] connector.secrets must be an array of at most {MAX_CONNECTOR_SECRETS} items")
        return

    for idx, secret in enumerate(secrets):
        if not isinstance(secret, dict):
            errors.append(f"[{plugin_id}] connector.secrets[{idx}] must be an object")
            continue
        sec_unknown = set(secret.keys()) - ALLOWED_SECRET_KEYS
        if sec_unknown:
            errors.append(
                f"[{plugin_id}] unknown keys in connector.secrets[{idx}]: {sorted(sec_unknown)}"
            )
        name = secret.get("name")
        label = secret.get("label", "")
        header = secret.get("header")
        env = secret.get("env")
        prefix = secret.get("prefix")

        if not isinstance(name, str) or not SECRET_NAME_RE.match(name):
            errors.append(
                f"[{plugin_id}] connector.secrets[{idx}].name must match ^[a-z0-9_]{{1,32}}$"
            )
        if not isinstance(label, str) or len(label) > 60 or "\x00" in label:
            errors.append(f"[{plugin_id}] connector.secrets[{idx}].label must be <= 60 chars")
        if prefix is not None and not plain(prefix, 32):
            errors.append(f"[{plugin_id}] connector.secrets[{idx}].prefix must be 1..32 plain bytes")

        if transport == "http":
            if (
                not isinstance(header, str)
                or env is not None
                or not HEADER_NAME_RE.match(header)
                or header.lower() in FORBIDDEN_HTTP_HEADERS
            ):
                errors.append(f"[{plugin_id}] http connector secret[{idx}] must set valid 'header' only")
        else:
            if not isinstance(env, str) or header is not None or not ENV_NAME_RE.match(env):
                errors.append(
                    f"[{plugin_id}] stdio/builtin connector secret[{idx}] must set valid uppercase 'env' only"
                )


def validate_plugins(errors: list[str]) -> dict[str, dict[str, Any]]:
    manifests: dict[str, dict[str, Any]] = {}
    if not PLUGINS_DIR.is_dir():
        errors.append("Missing plugins/ directory")
        return manifests

    plugin_dirs = sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir())
    if not plugin_dirs:
        errors.append("No plugin directories found under plugins/")
        return manifests

    for pdir in plugin_dirs:
        folder_id = pdir.name
        if pdir.is_symlink():
            errors.append(f"[{folder_id}] plugin directory must not be a symlink")
            continue

        # Ensure no symlinks anywhere inside plugin folder
        for child in pdir.rglob("*"):
            if child.is_symlink():
                errors.append(f"[{folder_id}] symlink forbidden inside plugin: {child.name}")

        manifest_path = pdir / "qidi-plugin.json"
        readme_path = pdir / "README.md"
        if not manifest_path.is_file():
            errors.append(f"[{folder_id}] missing qidi-plugin.json")
            continue
        if not readme_path.is_file():
            errors.append(f"[{folder_id}] missing README.md")

        raw = manifest_path.read_bytes()
        if len(raw) > MAX_MANIFEST_BYTES:
            errors.append(f"[{folder_id}] qidi-plugin.json exceeds {MAX_MANIFEST_BYTES} bytes")
            continue

        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"[{folder_id}] invalid JSON in qidi-plugin.json: {exc}")
            continue

        if not isinstance(data, dict):
            errors.append(f"[{folder_id}] manifest root must be a JSON object")
            continue

        unknown_top = set(data.keys()) - ALLOWED_MANIFEST_KEYS
        if unknown_top:
            errors.append(f"[{folder_id}] unknown top-level manifest keys: {sorted(unknown_top)}")

        if not is_exact_int(data.get("schema")) or data.get("schema") != 1:
            errors.append(f"[{folder_id}] manifest.schema must be integer 1")

        pid = data.get("id")
        if not isinstance(pid, str) or not ID_RE.match(pid) or ".." in pid:
            errors.append(f"[{folder_id}] invalid manifest.id: {pid!r}")
        elif pid != folder_id:
            errors.append(f"[{folder_id}] folder name must match manifest.id ({pid!r})")

        name = data.get("name")
        if not isinstance(name, str) or not name.strip() or len(name) > 60 or "\x00" in name:
            errors.append(f"[{folder_id}] manifest.name must be non-empty and <= 60 chars")

        version = data.get("version")
        if not isinstance(version, str) or not VERSION_RE.match(version):
            errors.append(f"[{folder_id}] manifest.version invalid: {version!r}")

        author = data.get("author", "")
        if not isinstance(author, str) or len(author) > 60 or "\x00" in author:
            errors.append(f"[{folder_id}] manifest.author must be <= 60 chars")

        description = data.get("description", "")
        if not isinstance(description, str) or len(description) > 300 or "\x00" in description:
            errors.append(f"[{folder_id}] manifest.description must be <= 300 chars")

        kind = data.get("kind")
        if kind not in ALLOWED_COMMUNITY_KINDS:
            errors.append(f"[{folder_id}] manifest.kind must be one of {sorted(ALLOWED_COMMUNITY_KINDS)}")
            continue

        kind_fields = {"menu", "theme", "companion", "connector"}
        for kf in kind_fields:
            if kf == kind:
                if data.get(kf) is None:
                    errors.append(f"[{folder_id}] missing '{kf}' section for kind='{kind}'")
            else:
                if data.get(kf) is not None:
                    errors.append(f"[{folder_id}] unexpected '{kf}' section for kind='{kind}'")

        if kind == "menu":
            validate_menu(folder_id, data.get("menu"), errors)
        elif kind == "theme":
            validate_theme(folder_id, pdir, data.get("theme"), errors)
        elif kind == "companion":
            validate_companion(folder_id, pdir, data.get("companion"), errors)
        elif kind == "connector":
            validate_connector(folder_id, data.get("connector"), errors)

        manifests[folder_id] = data

    return manifests


def validate_registry(manifests: dict[str, dict[str, Any]], errors: list[str]) -> int:
    if not REGISTRY_PATH.is_file():
        errors.append("Missing registry/plugins.json")
        return 0

    try:
        reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid registry/plugins.json: {exc}")
        return 0

    if not isinstance(reg, dict) or reg.get("schema") != 1:
        errors.append("registry/plugins.json must be an object with schema=1")
        return 0

    entries = reg.get("plugins")
    if not isinstance(entries, list) or not entries:
        errors.append("registry/plugins.json 'plugins' must be a non-empty array")
        return 0

    seen_ids: set[str] = set()
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"[registry] plugins[{idx}] must be an object")
            continue
        missing = REQUIRED_REGISTRY_KEYS - set(entry.keys())
        if missing:
            errors.append(f"[registry] plugins[{idx}] missing keys: {sorted(missing)}")
            continue

        pid = entry["id"]
        if pid in seen_ids:
            errors.append(f"[registry] duplicate plugin id: {pid}")
            continue
        seen_ids.add(pid)

        manifest = manifests.get(pid)
        if manifest is None:
            errors.append(f"[registry] plugin '{pid}' listed in registry but missing under plugins/")
            continue

        for field in ("name", "version", "author", "kind"):
            if entry.get(field) != manifest.get(field):
                errors.append(
                    f"[registry] '{pid}' mismatch for '{field}': registry={entry.get(field)!r} vs manifest={manifest.get(field)!r}"
                )

        expected_path = f"plugins/{pid}"
        if entry.get("path") != expected_path:
            errors.append(f"[registry] '{pid}' path must be {expected_path!r}")

        expected_url = f"{EXPECTED_RAW_PREFIX}{expected_path}/qidi-plugin.json"
        if entry.get("manifest_url") != expected_url:
            errors.append(f"[registry] '{pid}' manifest_url must be {expected_url!r}")

        if not is_exact_int(entry.get("min_host_protocol")) or entry["min_host_protocol"] < 5:
            errors.append(f"[registry] '{pid}' min_host_protocol must be integer >= 5")

        if not isinstance(entry.get("tags"), list) or not all(isinstance(t, str) and t for t in entry["tags"]):
            errors.append(f"[registry] '{pid}' tags must be a list of non-empty strings")

        if not isinstance(entry.get("verified_official"), bool):
            errors.append(f"[registry] '{pid}' verified_official must be boolean")

    for pid in sorted(set(manifests.keys()) - seen_ids):
        errors.append(f"[registry] plugin folder 'plugins/{pid}' is missing from registry/plugins.json")

    return len(entries)


def main() -> int:
    errors: list[str] = []

    scanned_files = scan_firewall(REPO_ROOT, errors)
    manifests = validate_plugins(errors)
    registry_count = validate_registry(manifests, errors)

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(manifests)} plugin(s) validated (schema: 1), "
        f"{registry_count} registry entry parity verified, "
        f"{scanned_files} repo file(s) passed Hard Source-Leak Firewall."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
