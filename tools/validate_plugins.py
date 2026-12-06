#!/usr/bin/env python3
"""Validator and Hard Source-Leak Firewall for the Qicheng Desktop Public Showcase Repo.

Python 3 stdlib-only. Verifies:
  1. Hard Source-Leak & PII Firewall across every git-tracked & working-tree file:
     - Zero symlinks
     - Zero forbidden source/binary/secret file extensions
     - Zero forbidden private directory paths
     - Zero legacy tunnel domains, private/PII fingerprints, or leaked credentials
  2. Zero-Duplication Guard:
     - Ensures duplicated `plugins/` and `registry/` directories stay absent (all
       installable extensions live solely in `jackjame2/open-desktop-skills`).
  3. Required Showcase Documentation & Assets Presence.
  4. v0.4.28 Verified SHA-256 Table Sanity & EN/ZH Parity (`README.md` vs `README_CN.md`).
  5. Canonical Ecosystem Links & Relative Markdown/Asset Link Integrity (zero broken
     or stale plugin-repo links).
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "README_CN.md",
    "llms.txt",
    "SECURITY.md",
    "LICENSE-MIT",
    "LICENSE-APACHE",
    "docs/mcp-api.md",
    "docs/PLUGIN_DEVELOPMENT.md",
    ".github/workflows/validate-plugins.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
]

REQUIRED_ASSETS = [
    "assets/og-card.jpg",
    "assets/og-card-en.jpg",
    "assets/shot-desktop-home.webp",
    "assets/shot-plugin-market.webp",
    "assets/shot-mobile-remote.webp",
    "assets/case-coding-starlab.webp",
    "assets/case-go-board.webp",
    "assets/case-douyin-creator.webp",
    "assets/case-xianyu-listings.webp",
]

CANONICAL_ECOSYSTEM_URLS = [
    "https://github.com/jackjame2/open-desktop-skills",
    "https://getqicheng.com/plugins.html",
    "https://getqicheng.com/studio.html",
]

DOCS_REQUIRING_ECOSYSTEM_URLS = [
    "README.md",
    "README_CN.md",
    "llms.txt",
    "docs/PLUGIN_DEVELOPMENT.md",
]

EXPECTED_RELEASE_ARTIFACTS = {
    "QidiUnifiedSetup-0.4.28-x64-candidate.exe",
    "QidiUnified-0.4.28-macos-universal2-candidate.dmg",
    "QidiUnifiedClient-0.4.28-x64-candidate.msi",
    "Qidi-0.4.28-windows-x86_64-candidate.zip",
    "QidiUnified-0.4.28-macos-universal2-candidate.app.zip",
}

FORBIDDEN_DUPLICATE_DIRS = {"plugins", "registry"}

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
    ".lnk",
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
PEM_BLOCK_RE = re.compile(r"-" * 5 + r"BEGIN\b")
GH_TOKEN_RE = re.compile(r"\bgh" + r"[pousr]_[A-Za-z0-9_]{10,}")
GH_PAT_RE = re.compile(r"\bgithub_" + r"pat_[A-Za-z0-9_]{12,}")
GENERIC_SK_RE = re.compile(r"\bsk-" + r"(?:proj-|ant-)?[A-Za-z0-9_-]{24,}")
XAI_KEY_RE = re.compile(r"\bxai-" + r"[A-Za-z0-9_-]{20,}")
AWS_KEY_RE = re.compile(r"\bAKIA" + r"[0-9A-Z]{16}\b")
CN_MOBILE_RE = re.compile(r"(?<![0-9A-Fa-f])1[3-9]\d{9}(?![0-9A-Fa-f])")
LEGACY_TUNNEL_RE = re.compile(r"sslip" + r"\.io", re.IGNORECASE)
INTERNAL_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:" + "|".join(sorted(FORBIDDEN_DIR_SEGMENTS)) + r")/"
)
INTERNAL_PATH_EXEMPT = {".gitignore", "tools/validate_plugins.py"}

STALE_DUPLICATE_LINK_PATTERNS = [
    ("stale-registry-plugins-json", re.compile(r"qicheng-desktop/(?:blob|raw)/main/registry/plugins\.json")),
    ("stale-plugins-dir-raw", re.compile(r"qicheng-desktop/(?:blob|raw|tree)/main/plugins/")),
    ("stale-submit-plugin-tpl", re.compile(r"submit_plugin\.yml")),
]

SHA256_ROW_RE = re.compile(
    r"\|\s*(?:\*\*)?\[[^|\]]+\]\((https://getqicheng\.com/downloads/0\.4\.28/candidate/([^)/]+))\)(?:\*\*)?\s*\|\s*`([0-9,]+)`\s*\|\s*`([0-9a-f]{64})`\s*\|"
)

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_SRC_RE = re.compile(r'\bsrc="([^"]+)"')
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)


def collect_repo_files(repo_root: Path) -> list[Path]:
    """Collect all git-tracked files plus non-.git working-tree files."""
    files: set[Path] = set()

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

    for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__"}]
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

        if path.is_symlink():
            errors.append(f"[firewall] Symlink forbidden: {rel_posix}")
            continue

        parts_lower = [part.lower() for part in path.relative_to(repo_root).parts[:-1]]
        for seg in parts_lower:
            if seg in FORBIDDEN_DIR_SEGMENTS:
                errors.append(f"[firewall] Forbidden directory '{seg}/' in path: {rel_posix}")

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

        if PEM_BLOCK_RE.search(text):
            errors.append(f"[firewall] PEM private key/block header detected in {rel_posix}")
        if GH_TOKEN_RE.search(text) or GH_PAT_RE.search(text):
            errors.append(f"[firewall] GitHub token prefix detected in {rel_posix}")
        if GENERIC_SK_RE.search(text):
            errors.append(f"[firewall] Secret API key pattern detected in {rel_posix}")
        if XAI_KEY_RE.search(text):
            errors.append(f"[firewall] xAI API key pattern detected in {rel_posix}")
        if AWS_KEY_RE.search(text):
            errors.append(f"[firewall] AWS access key pattern detected in {rel_posix}")
        if CN_MOBILE_RE.search(text):
            errors.append(f"[firewall] Possible 11-digit mobile number PII detected in {rel_posix}")
        if LEGACY_TUNNEL_RE.search(text):
            errors.append(f"[firewall] Legacy tunnel domain detected in {rel_posix}")

        if rel_posix not in INTERNAL_PATH_EXEMPT:
            m = INTERNAL_PATH_RE.search(text)
            if m:
                errors.append(
                    f"[firewall] Forbidden internal source path reference '{m.group(0)}' in {rel_posix}"
                )
            for tag, stale_re in STALE_DUPLICATE_LINK_PATTERNS:
                if stale_re.search(text):
                    errors.append(f"[dedup] Stale duplicate plugin reference ({tag}) in {rel_posix}")

    return len(repo_files)


def validate_no_duplicate_dirs(repo_root: Path, errors: list[str]) -> None:
    for dname in sorted(FORBIDDEN_DUPLICATE_DIRS):
        target = repo_root / dname
        if target.exists():
            errors.append(
                f"[dedup] '{dname}/' must NOT exist in qicheng-desktop; community extensions belong solely in open-desktop-skills"
            )


def validate_required_files(repo_root: Path, errors: list[str]) -> int:
    checked = 0
    for rel in REQUIRED_FILES + REQUIRED_ASSETS:
        p = repo_root / rel
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"[showcase] Missing or empty required file: {rel}")
        else:
            checked += 1
    return checked


def parse_sha256_table(path: Path, errors: list[str]) -> dict[str, tuple[str, str, str]]:
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8")
    found: dict[str, tuple[str, str, str]] = {}
    for match in SHA256_ROW_RE.finditer(text):
        url, filename, size_str, sha256 = match.groups()
        if filename in found:
            errors.append(f"[sha256] Duplicate artifact row '{filename}' in {path.name}")
        found[filename] = (url, size_str, sha256)

    missing = EXPECTED_RELEASE_ARTIFACTS - set(found.keys())
    if missing:
        errors.append(f"[sha256] {path.name} missing v0.4.28 artifact rows: {sorted(missing)}")
    extra = set(found.keys()) - EXPECTED_RELEASE_ARTIFACTS
    if extra:
        errors.append(f"[sha256] {path.name} has unexpected artifact rows: {sorted(extra)}")
    return found


def validate_sha256_tables(repo_root: Path, errors: list[str]) -> int:
    en_rows = parse_sha256_table(repo_root / "README.md", errors)
    zh_rows = parse_sha256_table(repo_root / "README_CN.md", errors)
    for artifact in sorted(EXPECTED_RELEASE_ARTIFACTS):
        if artifact in en_rows and artifact in zh_rows:
            if en_rows[artifact] != zh_rows[artifact]:
                errors.append(
                    f"[sha256] Mismatch between README.md and README_CN.md for '{artifact}'"
                )
    return len(en_rows)


def validate_links_and_references(repo_root: Path, errors: list[str]) -> int:
    checked_links = 0

    for rel in DOCS_REQUIRING_ECOSYSTEM_URLS:
        p = repo_root / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8")
        for url in CANONICAL_ECOSYSTEM_URLS:
            if url not in text:
                errors.append(f"[links] {rel} missing canonical ecosystem link: {url}")

    md_files = sorted(repo_root.rglob("*.md"))
    for md_path in md_files:
        if ".git" in md_path.parts:
            continue
        rel_md = md_path.relative_to(repo_root).as_posix()
        raw = md_path.read_text(encoding="utf-8")
        scrubbed = FENCED_CODE_RE.sub("", raw)

        candidates = list(MD_LINK_RE.findall(scrubbed)) + list(HTML_SRC_RE.findall(scrubbed))
        for target in candidates:
            target = target.strip()
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            path_part = target.split("#", 1)[0].split("?", 1)[0]
            if not path_part:
                continue
            checked_links += 1
            resolved = (md_path.parent / path_part).resolve()
            try:
                resolved.relative_to(repo_root.resolve())
            except ValueError:
                errors.append(f"[links] {rel_md}: relative link escapes repo root: {target}")
                continue
            if not resolved.exists():
                errors.append(f"[links] {rel_md}: broken local link '{target}'")

    return checked_links


def main() -> int:
    errors: list[str] = []

    scanned_files = scan_firewall(REPO_ROOT, errors)
    validate_no_duplicate_dirs(REPO_ROOT, errors)
    required_ok = validate_required_files(REPO_ROOT, errors)
    sha_count = validate_sha256_tables(REPO_ROOT, errors)
    link_count = validate_links_and_references(REPO_ROOT, errors)

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: Product showcase validated — {required_ok} required docs/assets present, "
        f"{sha_count} v0.4.28 SHA-256 entries verified (EN/ZH parity), "
        f"{link_count} local links resolved, zero duplicated plugins, "
        f"{scanned_files} repo file(s) passed Hard Source-Leak Firewall."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
