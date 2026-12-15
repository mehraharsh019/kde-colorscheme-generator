"""TOML configuration loader for kde-tint."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CONFIG_DIR = Path.home() / ".config" / "kde-tint"
DEFAULT_CONFIG_PATH = DEFAULT_CONFIG_DIR / "config.toml"


class ConfigError(Exception):
    """Raised when config.toml is missing or invalid."""


def _expand_path(raw: str, base_dir: Path | None = None) -> Path:
    expanded = os.path.expandvars(raw)
    p = Path(expanded).expanduser()
    if not p.is_absolute() and base_dir is not None:
        p = (base_dir / p).resolve()
    return p


@dataclass
class TemplateConfig:
    name: str
    input_path: Path
    output_path: Path
    post_hook: str | None = None
    mode: str | None = None
    tint_strength: float | None = None


@dataclass
class GlobalConfig:
    mode: str = "auto"
    tint_strength: float = 0.08
    kdeglobals_path: Path = field(
        default_factory=lambda: Path.home() / ".config" / "kdeglobals"
    )
    debounce_ms: int = 250
    accent: str | None = None


@dataclass
class AppConfig:
    config: GlobalConfig = field(default_factory=GlobalConfig)
    templates: dict[str, TemplateConfig] = field(default_factory=dict)


def load_config(path: Path | None = None) -> AppConfig:
    """Load and validate TOML config from disk."""
    cfg_path = path or DEFAULT_CONFIG_PATH
    if not cfg_path.exists():
        raise ConfigError(
            f"Config file not found: {cfg_path}\n"
            f"Run 'kde-tint init' to create a default configuration."
        )

    try:
        raw = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {cfg_path}: {exc}") from exc

    base_dir = cfg_path.parent
    raw_global = raw.get("config", {})
    if not isinstance(raw_global, dict):
        raise ConfigError("[config] section must be a table")

    mode = str(raw_global.get("mode", "auto")).lower()
    if mode not in ("auto", "dark", "light"):
        raise ConfigError(f"Invalid config.mode: {mode!r} (expected auto, dark, or light)")

    tint_strength = float(raw_global.get("tint_strength", 0.08))
    kdeglobals_raw = raw_global.get("kdeglobals_path")
    kdeglobals_path = (
        _expand_path(str(kdeglobals_raw), base_dir)
        if kdeglobals_raw
        else Path.home() / ".config" / "kdeglobals"
    )

    global_cfg = GlobalConfig(
        mode=mode,
        tint_strength=tint_strength,
        kdeglobals_path=kdeglobals_path,
        debounce_ms=int(raw_global.get("debounce_ms", 250)),
        accent=raw_global.get("accent"),
    )

    raw_templates = raw.get("templates", {})
    if not isinstance(raw_templates, dict):
        raise ConfigError("[templates] section must be a table")

    templates: dict[str, TemplateConfig] = {}
    for name, entry in raw_templates.items():
        if not isinstance(entry, dict):
            raise ConfigError(f"[templates.{name}] must be a table")
        if "input_path" not in entry or "output_path" not in entry:
            raise ConfigError(
                f"[templates.{name}] must specify both 'input_path' and 'output_path'"
            )
        tpl_mode = entry.get("mode")
        if tpl_mode is not None:
            tpl_mode = str(tpl_mode).lower()
            if tpl_mode not in ("auto", "dark", "light"):
                raise ConfigError(
                    f"Invalid mode in [templates.{name}]: {tpl_mode!r}"
                )
        tpl_tint = entry.get("tint_strength")
        templates[name] = TemplateConfig(
            name=name,
            input_path=_expand_path(str(entry["input_path"]), base_dir),
            output_path=_expand_path(str(entry["output_path"]), base_dir),
            post_hook=entry.get("post_hook"),
            mode=tpl_mode,
            tint_strength=float(tpl_tint) if tpl_tint is not None else None,
        )

    return AppConfig(config=global_cfg, templates=templates)
