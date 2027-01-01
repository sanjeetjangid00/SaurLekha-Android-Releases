#!/usr/bin/env python3
"""
Standalone, zero-dependency validator for SaurLekha remote announcements.

Checks JSON syntax, schema compatibility, duplicate IDs, revisions, ISO-8601
offset timestamps, date ranges, timezones, required fields, image formats/magic
bytes/dimensions/sizes, relative paths, missing mandatory images, button actions
and targets, priorities, frequencies, colors, and version ranges.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path
from typing import Any, Optional, Tuple
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SUPPORTED_SCHEMA_VERSION = 1
MAX_CONFIG_BYTES = 256 * 1024
MAX_ANNOUNCEMENTS = 50
MAX_IMAGE_BYTES = 1024 * 1024  # 1 MiB
MAX_IMAGE_DIMENSION = 4096
MAX_IMAGE_PIXELS = 4_000_000

ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")
SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")
IMAGE_PATH_PATTERN = re.compile(
    r"^assets/announcements/[a-z0-9-]+/[a-z0-9._-]+\.(webp|png|jpg|jpeg)$"
)
ISO_OFFSET_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d{1,9})?)?(Z|[+-]\d{2}:\d{2})$"
)

ALLOWED_TYPES = {"festival", "promotion", "feature", "notice", "maintenance", "general"}
ALLOWED_LAYOUTS = {
    "celebration",
    "standard",
    "image_banner",
    "important_notice",
    "feature_highlight",
    "minimal",
    "promotional",
}
ALLOWED_FREQUENCIES = {"once", "once_per_day", "once_per_session", "every_launch"}
ALLOWED_ANIMATIONS = {"none", "fade", "scale", "slide_up", "confetti"}
ALLOWED_ACTIONS = {"dismiss", "open_url", "navigate_to_screen"}
ALLOWED_ROUTES = {
    "home",
    "projects",
    "quotations",
    "stock",
    "customers",
    "suppliers",
    "accounts",
    "reports",
    "site_surveys",
    "purchase_orders",
    "discom_tracker",
    "service_warranty",
    "notifications",
    "release_notes",
    "app_settings",
    "about",
    "data_backup",
}
ALLOWED_IMAGE_EXTENSIONS = {".webp", ".png", ".jpg", ".jpeg"}


def is_exact_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_allowed_open_url(raw_url: str) -> bool:
    try:
        parsed = urlparse(raw_url)
    except Exception:
        return False
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.fragment:
        return False
    if parsed.port not in (None, 443):
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    path = parsed.path or ""
    if ".." in path or "\\" in path or "%2e" in raw_url.lower() or "%2f" in raw_url.lower():
        return False
    if host == "github.com":
        return path == "/sanjeetjangid00/SaurLekha-Android-Releases" or path.startswith(
            "/sanjeetjangid00/SaurLekha-Android-Releases/"
        )
    if host == "raw.githubusercontent.com":
        return path.startswith("/sanjeetjangid00/SaurLekha-Android-Releases/")
    if host == "play.google.com":
        return path == "/store/apps/details" and parsed.query == "id=com.saurlekha.businessmanager"
    return False


def parse_timezone(name: str) -> Optional[str]:
    if not isinstance(name, str) or not name.strip() or len(name) > 64:
        return "must be a non-empty IANA timezone name (e.g. Asia/Kolkata)"
    # Accept Asia/Kolkata and common IANA names even on slim Windows Python builds without tzdata
    try:
        ZoneInfo(name)
        return None
    except ZoneInfoNotFoundError:
        if re.fullmatch(r"[A-Za-z_]+(?:/[A-Za-z0-9_+-]+){0,2}", name) and name in {
            "UTC",
            "Asia/Kolkata",
            "Asia/Calcutta",
            "Etc/UTC",
        }:
            return None
        return f"unknown timezone '{name}'"


def parse_iso_offset(value: Any) -> Optional[dt.datetime]:
    if not isinstance(value, str) or not ISO_OFFSET_PATTERN.match(value):
        return None
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = dt.datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed


def inspect_image(path: Path) -> Tuple[Optional[str], Optional[Tuple[int, int]], Optional[str]]:
    """Inspect magic bytes and dimensions for PNG, JPEG, and WebP without external packages."""
    size = path.stat().st_size
    if size <= 0:
        return None, None, "image file is empty"
    if size > MAX_IMAGE_BYTES:
        return None, None, f"image file size {size} bytes exceeds maximum {MAX_IMAGE_BYTES} bytes (1 MB)"

    data = path.read_bytes()

    # PNG
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        if data[12:16] != b"IHDR":
            return "png", None, "PNG missing IHDR header"
        width, height = struct.unpack(">II", data[16:24])
        return "png", (width, height), None

    # JPEG
    if data.startswith(b"\xff\xd8\xff"):
        idx = 2
        n = len(data)
        while idx < n:
            if data[idx] != 0xFF:
                idx += 1
                continue
            while idx < n and data[idx] == 0xFF:
                idx += 1
            if idx >= n:
                break
            marker = data[idx]
            idx += 1
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7) or marker == 0x01:
                continue
            if idx + 2 > n:
                break
            seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
            if seg_len < 2 or idx + seg_len > n:
                break
            if marker in (
                0xC0,
                0xC1,
                0xC2,
                0xC3,
                0xC5,
                0xC6,
                0xC7,
                0xC9,
                0xCA,
                0xCB,
                0xCD,
                0xCE,
                0xCF,
            ):
                if seg_len < 7:
                    return "jpeg", None, "JPEG SOF segment truncated"
                height, width = struct.unpack(">HH", data[idx + 3 : idx + 7])
                return "jpeg", (width, height), None
            idx += seg_len
        return "jpeg", None, "could not read JPEG image dimensions"

    # WebP (RIFF....WEBP)
    if len(data) >= 30 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X" and len(data) >= 30:
            width = 1 + int.from_bytes(data[24:27], "little")
            height = 1 + int.from_bytes(data[27:30], "little")
            return "webp", (width, height), None
        if chunk == b"VP8L" and len(data) >= 25 and data[20] == 0x2F:
            bits = int.from_bytes(data[21:25], "little")
            width = (bits & 0x3FFF) + 1
            height = ((bits >> 14) & 0x3FFF) + 1
            return "webp", (width, height), None
        if chunk == b"VP8 " and len(data) >= 30 and data[23:26] == b"\x9d\x01\x2a":
            width = struct.unpack("<H", data[26:28])[0] & 0x3FFF
            height = struct.unpack("<H", data[28:30])[0] & 0x3FFF
            return "webp", (width, height), None
        return "webp", None, "unsupported or corrupted WebP header"

    return None, None, "file content is not a valid WebP, PNG, or JPEG image"


class ValidationReport:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, file_name: str, ann_id: str, field: str, message: str) -> None:
        self.errors.append(f"ERROR [{file_name}] (id={ann_id}) field='{field}': {message}")

    def warn(self, file_name: str, ann_id: str, field: str, message: str) -> None:
        self.warnings.append(f"WARN  [{file_name}] (id={ann_id}) field='{field}': {message}")


def validate_button(
    button: Any,
    file_name: str,
    ann_id: str,
    field: str,
    required: bool,
    report: ValidationReport,
) -> None:
    if button is None:
        if required:
            report.error(file_name, ann_id, field, "is required")
        return
    if not isinstance(button, dict):
        report.error(file_name, ann_id, field, "must be an object or null")
        return

    text = button.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 40:
        report.error(file_name, ann_id, f"{field}.text", "must be a non-empty string (1..40 chars)")

    action = button.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        report.error(
            file_name,
            ann_id,
            f"{field}.action",
            f"must be one of {sorted(ALLOWED_ACTIONS)}",
        )
        return

    target = button.get("target")
    if action == "dismiss":
        if target is not None and (not isinstance(target, str) or target.strip() != ""):
            report.error(file_name, ann_id, f"{field}.target", "must be null when action is 'dismiss'")
    elif action == "open_url":
        if not isinstance(target, str) or not target.strip() or len(target) > 300:
            report.error(file_name, ann_id, f"{field}.target", "must be an approved HTTPS URL (<= 300 chars)")
        elif not is_allowed_open_url(target):
            report.error(
                file_name,
                ann_id,
                f"{field}.target",
                f"unapproved or unsafe URL '{target}'",
            )
    elif action == "navigate_to_screen":
        if not isinstance(target, str) or target not in ALLOWED_ROUTES:
            report.error(
                file_name,
                ann_id,
                f"{field}.target",
                f"must be one of approved routes {sorted(ALLOWED_ROUTES)}",
            )


def validate_image_file(
    repo_root: Path,
    rel_path: str,
    file_name: str,
    ann_id: str,
    image_required: bool,
    expected_sha256: Optional[str],
    report: ValidationReport,
) -> None:
    if ".." in rel_path or "\\" in rel_path or rel_path.startswith("/") or "//" in rel_path:
        report.error(file_name, ann_id, "imagePath", "path traversal or invalid separator detected")
        return
    if not IMAGE_PATH_PATTERN.match(rel_path):
        report.error(
            file_name,
            ann_id,
            "imagePath",
            "must match assets/announcements/<folder>/<file>.(webp|png|jpg|jpeg) using lowercase ASCII",
        )
        return

    full_path = (repo_root / rel_path).resolve()
    assets_root = (repo_root / "assets" / "announcements").resolve()
    try:
        full_path.relative_to(assets_root)
    except ValueError:
        report.error(file_name, ann_id, "imagePath", "resolved path escapes assets/announcements/")
        return

    if not full_path.exists():
        if image_required:
            report.error(file_name, ann_id, "imagePath", f"mandatory image file is missing: {rel_path}")
        else:
            report.warn(file_name, ann_id, "imagePath", f"optional image not uploaded yet: {rel_path}")
        return

    if not full_path.is_file():
        report.error(file_name, ann_id, "imagePath", f"path is not a regular file: {rel_path}")
        return

    detected_fmt, dims, err = inspect_image(full_path)
    if err is not None:
        report.error(file_name, ann_id, "imagePath", f"{rel_path}: {err}")
        return

    ext = full_path.suffix.lower().lstrip(".")
    normalized_ext = "jpeg" if ext == "jpg" else ext
    if detected_fmt != normalized_ext:
        report.error(
            file_name,
            ann_id,
            "imagePath",
            f"{rel_path}: file extension '.{ext}' does not match actual content format '{detected_fmt}'",
        )
        return

    if dims is None:
        report.error(file_name, ann_id, "imagePath", f"{rel_path}: unable to verify dimensions")
        return

    width, height = dims
    if width <= 0 or height <= 0 or width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
        report.error(
            file_name,
            ann_id,
            "imagePath",
            f"{rel_path}: dimensions {width}x{height} exceed safe limit (1..{MAX_IMAGE_DIMENSION} per side)",
        )
        return
    if width * height > MAX_IMAGE_PIXELS:
        report.error(
            file_name,
            ann_id,
            "imagePath",
            f"{rel_path}: pixel count {width * height} exceeds max {MAX_IMAGE_PIXELS}",
        )
        return

    if expected_sha256:
        actual = hashlib.sha256(full_path.read_bytes()).hexdigest()
        if actual != expected_sha256:
            report.error(
                file_name,
                ann_id,
                "imageSha256",
                f"{rel_path}: SHA-256 mismatch (expected {expected_sha256}, actual {actual})",
            )


def validate_config_file(
    config_path: Path,
    repo_root: Path,
    report: ValidationReport,
    require_images: bool = True,
) -> None:
    file_name = str(config_path.relative_to(repo_root)) if config_path.is_relative_to(repo_root) else config_path.name
    try:
        raw_bytes = config_path.read_bytes()
    except OSError as exc:
        report.error(file_name, "-", "file", f"could not read file: {exc}")
        return

    if len(raw_bytes) > MAX_CONFIG_BYTES:
        report.error(file_name, "-", "file", f"size {len(raw_bytes)} exceeds limit {MAX_CONFIG_BYTES} bytes")
        return

    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        report.error(file_name, "-", "json", f"invalid JSON: {exc}")
        return

    if not isinstance(data, dict):
        report.error(file_name, "-", "root", "JSON root must be an object")
        return

    for req in ("schemaVersion", "enabled", "defaultTimeZone", "announcements"):
        if req not in data:
            report.error(file_name, "-", req, "missing required root field")

    schema_version = data.get("schemaVersion")
    if not is_exact_int(schema_version) or schema_version != SUPPORTED_SCHEMA_VERSION:
        report.error(
            file_name,
            "-",
            "schemaVersion",
            f"unsupported schemaVersion '{schema_version}'; expected {SUPPORTED_SCHEMA_VERSION}",
        )

    if "enabled" in data and not isinstance(data.get("enabled"), bool):
        report.error(file_name, "-", "enabled", "must be a boolean")

    tz = data.get("defaultTimeZone")
    if "defaultTimeZone" in data:
        tz_err = parse_timezone(tz) if isinstance(tz, str) else "must be a string"
        if tz_err:
            report.error(file_name, "-", "defaultTimeZone", tz_err)

    items = data.get("announcements")
    if "announcements" in data and not isinstance(items, list):
        report.error(file_name, "-", "announcements", "must be an array")
        return
    if not isinstance(items, list):
        return

    if len(items) > MAX_ANNOUNCEMENTS:
        report.error(
            file_name,
            "-",
            "announcements",
            f"count {len(items)} exceeds maximum {MAX_ANNOUNCEMENTS}",
        )

    seen_ids: set[str] = set()
    for index, entry in enumerate(items):
        fallback_id = f"index:{index}"
        if not isinstance(entry, dict):
            report.error(file_name, fallback_id, "announcements", "entry must be an object")
            continue

        ann_id_raw = entry.get("id")
        ann_id = ann_id_raw if isinstance(ann_id_raw, str) and ann_id_raw else fallback_id
        if not isinstance(ann_id_raw, str) or not ID_PATTERN.match(ann_id_raw):
            report.error(
                file_name,
                ann_id,
                "id",
                "must match ^[a-z0-9][a-z0-9_-]{0,63}$",
            )
        elif ann_id_raw in seen_ids:
            report.error(file_name, ann_id, "id", f"duplicate announcement id '{ann_id_raw}'")
        else:
            seen_ids.add(ann_id_raw)

        for req in (
            "id",
            "revision",
            "enabled",
            "type",
            "priority",
            "title",
            "description",
            "layout",
            "accentColor",
            "startAt",
            "endAt",
            "frequency",
            "primaryButton",
            "animation",
        ):
            if req not in entry:
                report.error(file_name, ann_id, req, "missing required field")

        rev = entry.get("revision")
        if "revision" in entry and (not is_exact_int(rev) or rev < 1 or rev > 1_000_000):
            report.error(file_name, ann_id, "revision", "must be an integer between 1 and 1000000")

        if "enabled" in entry and not isinstance(entry.get("enabled"), bool):
            report.error(file_name, ann_id, "enabled", "must be a boolean")

        ann_type = entry.get("type")
        if "type" in entry and (not isinstance(ann_type, str) or ann_type not in ALLOWED_TYPES):
            report.error(file_name, ann_id, "type", f"must be one of {sorted(ALLOWED_TYPES)}")

        priority = entry.get("priority")
        if "priority" in entry and (not is_exact_int(priority) or priority < 0 or priority > 10_000):
            report.error(file_name, ann_id, "priority", "must be an integer between 0 and 10000")

        title = entry.get("title")
        if "title" in entry and (not isinstance(title, str) or not title.strip() or len(title) > 120):
            report.error(file_name, ann_id, "title", "must be a non-empty string (1..120 chars)")

        desc = entry.get("description")
        if "description" in entry and (not isinstance(desc, str) or len(desc) > 800):
            report.error(file_name, ann_id, "description", "must be a string (0..800 chars)")

        layout = entry.get("layout")
        if "layout" in entry and (not isinstance(layout, str) or layout not in ALLOWED_LAYOUTS):
            report.error(file_name, ann_id, "layout", f"must be one of {sorted(ALLOWED_LAYOUTS)}")

        accent = entry.get("accentColor")
        if "accentColor" in entry and (not isinstance(accent, str) or not HEX_COLOR_PATTERN.match(accent)):
            report.error(file_name, ann_id, "accentColor", "must be a valid hex color like #F59E0B")

        entry_tz = entry.get("timeZone")
        if entry_tz is not None:
            tz_err = parse_timezone(entry_tz) if isinstance(entry_tz, str) else "must be a string or null"
            if tz_err:
                report.error(file_name, ann_id, "timeZone", tz_err)

        start_dt = parse_iso_offset(entry.get("startAt"))
        end_dt = parse_iso_offset(entry.get("endAt"))
        if "startAt" in entry and start_dt is None:
            report.error(
                file_name,
                ann_id,
                "startAt",
                "must be an ISO-8601 timestamp with explicit offset (e.g. 2027-01-01T00:00:00+05:30)",
            )
        if "endAt" in entry and end_dt is None:
            report.error(
                file_name,
                ann_id,
                "endAt",
                "must be an ISO-8601 timestamp with explicit offset (e.g. 2027-01-02T00:00:00+05:30)",
            )
        if start_dt is not None and end_dt is not None and end_dt <= start_dt:
            report.error(file_name, ann_id, "endAt", "endAt must be strictly after startAt")

        freq = entry.get("frequency")
        if "frequency" in entry and (not isinstance(freq, str) or freq not in ALLOWED_FREQUENCIES):
            report.error(file_name, ann_id, "frequency", f"must be one of {sorted(ALLOWED_FREQUENCIES)}")

        anim = entry.get("animation")
        if "animation" in entry and (not isinstance(anim, str) or anim not in ALLOWED_ANIMATIONS):
            report.error(file_name, ann_id, "animation", f"must be one of {sorted(ALLOWED_ANIMATIONS)}")

        if "dismissible" in entry and not isinstance(entry.get("dismissible"), bool):
            report.error(file_name, ann_id, "dismissible", "must be a boolean")
        if "showCloseButton" in entry and not isinstance(entry.get("showCloseButton"), bool):
            report.error(file_name, ann_id, "showCloseButton", "must be a boolean")

        if entry.get("dateConfirmationRequired") is True and entry.get("enabled") is True:
            report.warn(
                file_name,
                ann_id,
                "dateConfirmationRequired",
                "announcement is enabled while dateConfirmationRequired is true; verify festival date!",
            )

        a11y_desc = entry.get("accessibilityDescription")
        if a11y_desc is not None and (not isinstance(a11y_desc, str) or len(a11y_desc) > 240):
            report.error(file_name, ann_id, "accessibilityDescription", "must be a string (<= 240 chars) or null")

        if isinstance(desc, str) and not desc.strip() and not entry.get("imagePath"):
            report.error(file_name, ann_id, "description", "description cannot be empty for text-only announcements")
        if isinstance(desc, str) and not desc.strip() and entry.get("imagePath") and not (isinstance(a11y_desc, str) and a11y_desc.strip()):
            report.warn(file_name, ann_id, "accessibilityDescription", "image-only announcements should include accessibilityDescription")

        img_version = entry.get("imageVersion")
        if img_version is not None and (not isinstance(img_version, str) or len(img_version) > 64):
            report.error(file_name, ann_id, "imageVersion", "must be a string (<= 64 chars) or null")

        img_sha = entry.get("imageSha256")
        if img_sha is not None and (not isinstance(img_sha, str) or not SHA256_PATTERN.match(img_sha)):
            report.error(file_name, ann_id, "imageSha256", "must be 64 lowercase hex characters or null")

        image_required = entry.get("imageRequired", False)
        if not isinstance(image_required, bool):
            report.error(file_name, ann_id, "imageRequired", "must be a boolean")
            image_required = False

        image_path = entry.get("imagePath")
        if image_path is not None:
            if not isinstance(image_path, str):
                report.error(file_name, ann_id, "imagePath", "must be a relative path string or null")
            else:
                effective_required = image_required and require_images
                validate_image_file(
                    repo_root,
                    image_path,
                    file_name,
                    ann_id,
                    effective_required,
                    img_sha if isinstance(img_sha, str) else None,
                    report,
                )
        elif image_required:
            report.error(file_name, ann_id, "imagePath", "is required when imageRequired is true")

        if "primaryButton" in entry:
            validate_button(entry.get("primaryButton"), file_name, ann_id, "primaryButton", True, report)
        if "secondaryButton" in entry:
            validate_button(entry.get("secondaryButton"), file_name, ann_id, "secondaryButton", False, report)

        min_vc = entry.get("minVersionCode")
        max_vc = entry.get("maxVersionCode")
        if min_vc is not None and (not is_exact_int(min_vc) or min_vc < 1 or min_vc > 1_000_000):
            report.error(file_name, ann_id, "minVersionCode", "must be a positive integer or null")
        if max_vc is not None and (not is_exact_int(max_vc) or max_vc < 1 or max_vc > 1_000_000):
            report.error(file_name, ann_id, "maxVersionCode", "must be a positive integer or null")
        if (
            is_exact_int(min_vc)
            and is_exact_int(max_vc)
            and min_vc > max_vc
        ):
            report.error(file_name, ann_id, "maxVersionCode", "must be >= minVersionCode")


def validate_orphan_images(repo_root: Path, report: ValidationReport) -> None:
    assets_root = repo_root / "assets" / "announcements"
    if not assets_root.exists():
        return
    for root, _, files in os.walk(assets_root):
        for fname in files:
            if fname == ".gitkeep":
                continue
            fpath = Path(root) / fname
            rel = str(fpath.relative_to(repo_root)).replace("\\", "/")
            if fpath.suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
                report.error(rel, "-", "image", f"unsupported file extension '{fpath.suffix}'; allowed: webp, png, jpg, jpeg")
                continue
            if not IMAGE_PATH_PATTERN.match(rel):
                report.error(rel, "-", "image", "image filename/path must use lowercase letters, numbers, dots, underscores, or hyphens")
                continue
            detected_fmt, dims, err = inspect_image(fpath)
            if err is not None:
                report.error(rel, "-", "image", err)
                continue
            ext = fpath.suffix.lower().lstrip(".")
            if detected_fmt != ("jpeg" if ext == "jpg" else ext):
                report.error(rel, "-", "image", f"extension '.{ext}' mismatches content format '{detected_fmt}'")
                continue
            if dims is not None:
                w, h = dims
                if w <= 0 or h <= 0 or w > MAX_IMAGE_DIMENSION or h > MAX_IMAGE_DIMENSION or w * h > MAX_IMAGE_PIXELS:
                    report.error(rel, "-", "image", f"dimensions {w}x{h} exceed safe limits")


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate SaurLekha remote announcements.")
    parser.add_argument("--repo-root", default=".", help="Path to SaurLekha-Android-Releases root")
    parser.add_argument("--include-templates", action="store_true", help="Also validate announcement-templates/*.json")
    parser.add_argument("--include-examples", action="store_true", help="Also validate announcement-examples/*.json")
    parser.add_argument("--file", default=None, help="Validate a single JSON file instead of default announcements.json")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).resolve()
    report = ValidationReport()

    if args.file:
        validate_config_file(Path(args.file).resolve(), repo_root, report, require_images=True)
    else:
        main_cfg = repo_root / "announcements.json"
        if not main_cfg.is_file():
            report.error("announcements.json", "-", "file", "announcements.json not found")
        else:
            validate_config_file(main_cfg, repo_root, report, require_images=True)

        if args.include_templates:
            tpl_dir = repo_root / "announcement-templates"
            for tpl in sorted(tpl_dir.glob("*.json")):
                validate_config_file(tpl, repo_root, report, require_images=False)

        if args.include_examples:
            ex_dir = repo_root / "announcement-examples"
            for ex in sorted(ex_dir.glob("*.json")):
                validate_config_file(ex, repo_root, report, require_images=False)

        validate_orphan_images(repo_root, report)

    for warning in report.warnings:
        print(warning)
    for err in report.errors:
        print(err, file=sys.stderr)

    if report.errors:
        print(f"\nValidation FAILED with {len(report.errors)} error(s) and {len(report.warnings)} warning(s).", file=sys.stderr)
        return 1

    print(f"Validation PASSED with 0 error(s) and {len(report.warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
