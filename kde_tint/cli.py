"""CLI entry point for kde-tint."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import __version__
from .color import Color
from .config import (
    DEFAULT_CONFIG_DIR,
    DEFAULT_CONFIG_PATH,
    ConfigError,
    load_config,
)
from .engine import apply_templates
from .kde import read_kde_theme
from .palette import build_palette
from .watcher import watch

# Bundled templates directory (relative to package root when running from repo or installed)
_REPO_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _cmd_apply(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    accent = Color.from_hex(args.accent) if args.accent else None
    apply_templates(
        cfg,
        template_filter=args.template,
        accent_override=accent,
        mode_override=args.mode,
        dry_run=args.dry_run,
    )
    return 0


def _cmd_watch(args: argparse.Namespace) -> int:
    accent = Color.from_hex(args.accent) if args.accent else None
    try:
        watch(
            cfg_path=args.config,
            accent_override=accent,
            mode_override=args.mode,
        )
    except KeyboardInterrupt:
        print("\n[kde-tint] Stopped.")
    return 0


def _cmd_palette(args: argparse.Namespace) -> int:
    kdeglobals = None
    tint_strength = args.tint_strength
    if args.config and args.config.exists():
        cfg = load_config(args.config)
        kdeglobals = cfg.config.kdeglobals_path
        if tint_strength is None:
            tint_strength = cfg.config.tint_strength
    elif DEFAULT_CONFIG_PATH.exists() and args.config is None:
        try:
            cfg = load_config(DEFAULT_CONFIG_PATH)
            kdeglobals = cfg.config.kdeglobals_path
            if tint_strength is None:
                tint_strength = cfg.config.tint_strength
        except ConfigError:
            pass

    if tint_strength is None:
        tint_strength = 0.08

    kde = read_kde_theme(kdeglobals)
    accent = Color.from_hex(args.accent) if args.accent else None
    pal = build_palette(
        kde,
        mode=args.mode or "auto",
        tint_strength=tint_strength,
        accent_override=accent,
    )

    if args.json:
        out = {
            "mode": pal["mode"],
            "is_dark": pal["is_dark"],
            "tint_strength": pal["tint_strength"],
            "kde": pal["kde"],
            "colors": {k: v.hex for k, v in pal["colors"].items()},
        }
        print(json.dumps(out, indent=2))
        return 0

    print(f"KDE ColorScheme : {kde.color_scheme or '(unnamed)'}")
    print(f"Detected Mode   : {kde.detected_mode} (active: {pal['mode']})")
    print(f"KDE Accent      : {kde.accent.hex}")
    print(f"Tint Strength   : {pal['tint_strength']}")
    print("\nAvailable color tokens (use as {{colors.<name>.hex}}):")
    for name, color in pal["colors"].items():
        print(f"  colors.{name:<26} {color.hex:<10}  {color.rgb}")
    return 0


def _cmd_init(args: argparse.Namespace) -> int:
    target_dir = args.config.parent if args.config else DEFAULT_CONFIG_DIR
    target_cfg = args.config or DEFAULT_CONFIG_PATH
    templates_dir = target_dir / "templates"

    target_dir.mkdir(parents=True, exist_ok=True)
    templates_dir.mkdir(parents=True, exist_ok=True)

    if target_cfg.exists() and not args.force:
        print(f"[kde-tint] Config already exists at {target_cfg} (use --force to overwrite)")
    else:
        example_cfg = _REPO_TEMPLATES_DIR / "config.example.toml"
        if example_cfg.exists():
            shutil.copy2(example_cfg, target_cfg)
        else:
            target_cfg.write_text(
                '[config]\nmode = "auto"\ntint_strength = 0.08\n',
                encoding="utf-8",
            )
        print(f"[kde-tint] Created config -> {target_cfg}")

    if _REPO_TEMPLATES_DIR.exists():
        for tpl_file in _REPO_TEMPLATES_DIR.glob("*.tpl"):
            dest = templates_dir / tpl_file.name
            if dest.exists() and not args.force:
                print(f"[kde-tint] Template exists (skipping): {dest}")
            else:
                shutil.copy2(tpl_file, dest)
                print(f"[kde-tint] Installed template -> {dest}")

    print("\nNext steps:")
    print(f"  1. Edit {target_cfg} to enable/add your app templates")
    print("  2. Run 'kde-tint apply' to generate themes now")
    print("  3. Run 'kde-tint watch' to auto-update on KDE Plasma theme changes")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kde-tint",
        description="Matugen-inspired theme engine powered by KDE Plasma colors.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-c", "--config", type=Path, help="Path to config.toml")
    parser.add_argument("-a", "--accent", metavar="HEX", help="Override KDE accent color (e.g. #e06c75)")
    parser.add_argument("-m", "--mode", choices=["auto", "dark", "light"], help="Override dark/light mode")
    parser.add_argument("-t", "--template", help="Only render the named template")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files")
    parser.add_argument("--watch", action="store_true", help="Watch kdeglobals for changes (alias for 'watch')")

    sub = parser.add_subparsers(dest="command")

    p_apply = sub.add_parser("apply", help="Render all configured templates once")
    p_apply.add_argument("-c", "--config", type=Path, help="Path to config.toml")
    p_apply.add_argument("-a", "--accent", metavar="HEX", help="Override KDE accent color")
    p_apply.add_argument("-m", "--mode", choices=["auto", "dark", "light"], help="Override mode")
    p_apply.add_argument("-t", "--template", help="Only render the named template")
    p_apply.add_argument("--dry-run", action="store_true", help="Preview without writing files")

    p_watch = sub.add_parser("watch", help="Watch KDE Plasma colors and auto-update templates")
    p_watch.add_argument("-c", "--config", type=Path, help="Path to config.toml")
    p_watch.add_argument("-a", "--accent", metavar="HEX", help="Override KDE accent color")
    p_watch.add_argument("-m", "--mode", choices=["auto", "dark", "light"], help="Override mode")

    p_pal = sub.add_parser("palette", help="Show the generated color palette from KDE Plasma")
    p_pal.add_argument("-c", "--config", type=Path, help="Path to config.toml")
    p_pal.add_argument("-a", "--accent", metavar="HEX", help="Override KDE accent color")
    p_pal.add_argument("-m", "--mode", choices=["auto", "dark", "light"], help="Override mode")
    p_pal.add_argument("--tint-strength", type=float, help="Override tint strength (0.0..1.0)")
    p_pal.add_argument("--json", action="store_true", help="Output palette as JSON")

    p_init = sub.add_parser("init", help="Create default config.toml and example templates")
    p_init.add_argument("-c", "--config", type=Path, help="Target config.toml path")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing files")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "init":
            return _cmd_init(args)
        if args.command == "palette":
            return _cmd_palette(args)
        if args.command == "watch" or (args.command is None and args.watch):
            return _cmd_watch(args)
        return _cmd_apply(args)
    except (ConfigError, ValueError) as exc:
        print(f"[kde-tint] ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
