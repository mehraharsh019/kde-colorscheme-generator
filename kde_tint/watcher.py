"""Watch kdeglobals for KDE Plasma theme/accent changes and re-apply templates."""

from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from .color import Color
from .config import AppConfig, load_config
from .engine import apply_templates
from .kde import read_kde_theme


def _watch_inotify(
    kdeglobals: Path,
    cfg_path: Path | None,
    accent_override: Color | None,
    mode_override: str | None,
    debounce_s: float,
) -> None:
    cfg = load_config(cfg_path)
    last_fp: str | None = None

    # Watch the parent directory too because KDE Plasma often writes kdeglobals atomically
    # (write temp file + rename), which replaces the inode!
    watch_dir = kdeglobals.parent
    target_name = kdeglobals.name

    kde = read_kde_theme(kdeglobals)
    last_fp = kde.fingerprint
    apply_templates(
        cfg,
        kde=kde,
        accent_override=accent_override,
        mode_override=mode_override,
    )

    proc = subprocess.Popen(
        [
            "inotifywait",
            "-m",
            "-q",
            "-e",
            "close_write,moved_to,create",
            str(watch_dir),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            # Output format: "<dir> <EVENT> <filename>"
            parts = line.strip().split()
            if len(parts) >= 3 and parts[-1] != target_name:
                continue

            # Debounce rapid KDE writes
            if debounce_s > 0:
                time.sleep(debounce_s)

            kde = read_kde_theme(kdeglobals)
            if kde.fingerprint != last_fp:
                last_fp = kde.fingerprint
                # Reload config on change so users can edit config.toml without restarting
                try:
                    cfg = load_config(cfg_path)
                except Exception as exc:
                    print(f"[kde-tint] WARNING: Failed to reload config: {exc}")
                apply_templates(
                    cfg,
                    kde=kde,
                    accent_override=accent_override,
                    mode_override=mode_override,
                )
    finally:
        proc.terminate()
        proc.wait()


def _watch_poll(
    kdeglobals: Path,
    cfg_path: Path | None,
    accent_override: Color | None,
    mode_override: str | None,
    interval_s: float = 2.0,
) -> None:
    cfg = load_config(cfg_path)
    last_mtime: float | None = None
    last_fp: str | None = None

    while True:
        try:
            mtime = kdeglobals.stat().st_mtime
        except FileNotFoundError:
            time.sleep(interval_s)
            continue

        if mtime != last_mtime:
            last_mtime = mtime
            kde = read_kde_theme(kdeglobals)
            if kde.fingerprint != last_fp:
                last_fp = kde.fingerprint
                try:
                    cfg = load_config(cfg_path)
                except Exception as exc:
                    print(f"[kde-tint] WARNING: Failed to reload config: {exc}")
                apply_templates(
                    cfg,
                    kde=kde,
                    accent_override=accent_override,
                    mode_override=mode_override,
                )
        time.sleep(interval_s)


def watch(
    cfg_path: Path | None = None,
    accent_override: Color | None = None,
    mode_override: str | None = None,
) -> None:
    """Start the KDE Plasma theme watcher loop."""
    cfg = load_config(cfg_path)
    kdeglobals = cfg.config.kdeglobals_path
    debounce_s = max(0.0, cfg.config.debounce_ms / 1000.0)

    print(f"[kde-tint] Watching {kdeglobals} for KDE Plasma color changes...")

    if shutil.which("inotifywait"):
        _watch_inotify(kdeglobals, cfg_path, accent_override, mode_override, debounce_s)
    else:
        print("[kde-tint] inotifywait not found — falling back to polling every 2s")
        _watch_poll(kdeglobals, cfg_path, accent_override, mode_override)
