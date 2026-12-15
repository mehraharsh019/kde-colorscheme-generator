"""Core apply engine: reads KDE colors, renders templates, runs post-hooks."""

from __future__ import annotations

import subprocess
from typing import Any

from .color import Color
from .config import AppConfig
from .kde import KdeThemeData, read_kde_theme
from .palette import build_palette
from .template import TemplateRenderError, render_template


def apply_templates(
    cfg: AppConfig,
    kde: KdeThemeData | None = None,
    template_filter: str | None = None,
    accent_override: Color | None = None,
    mode_override: str | None = None,
    dry_run: bool = False,
    verbose: bool = True,
) -> list[str]:
    """
    Render all configured templates (or a single filtered one) and write outputs.

    Returns the list of template names that were updated.
    """
    kde_data = kde or read_kde_theme(cfg.config.kdeglobals_path)

    effective_accent = accent_override
    if effective_accent is None and cfg.config.accent:
        effective_accent = Color.from_hex(cfg.config.accent)

    templates = cfg.templates
    if template_filter:
        if template_filter not in templates:
            available = ", ".join(sorted(templates)) or "(none)"
            raise ValueError(
                f"Template {template_filter!r} not found in config. Available: {available}"
            )
        templates = {template_filter: templates[template_filter]}

    if not templates:
        if verbose:
            print("[kde-tint] No templates configured.")
        return []

    palette_cache: dict[tuple[str, float], dict[str, Any]] = {}
    updated: list[str] = []

    for name, tpl in templates.items():
        if not tpl.input_path.exists():
            print(f"[kde-tint] WARNING: Input template missing for '{name}': {tpl.input_path}")
            continue

        tpl_mode = mode_override or tpl.mode or cfg.config.mode
        tpl_tint = (
            tpl.tint_strength
            if tpl.tint_strength is not None
            else cfg.config.tint_strength
        )
        cache_key = (tpl_mode, tpl_tint)
        if cache_key not in palette_cache:
            palette_cache[cache_key] = build_palette(
                kde_data,
                mode=tpl_mode,
                tint_strength=tpl_tint,
                accent_override=effective_accent,
            )
        context = palette_cache[cache_key]

        raw_tpl = tpl.input_path.read_text(encoding="utf-8")
        try:
            rendered = render_template(raw_tpl, context)
        except TemplateRenderError as exc:
            print(f"[kde-tint] ERROR rendering '{name}' ({tpl.input_path}): {exc}")
            continue

        if dry_run:
            if verbose:
                print(
                    f"[kde-tint] [dry-run] Would write '{name}' "
                    f"(accent={context['accent'].hex}, mode={context['mode']}) -> {tpl.output_path}"
                )
            updated.append(name)
            continue

        existing = (
            tpl.output_path.read_text(encoding="utf-8")
            if tpl.output_path.exists()
            else None
        )
        if existing == rendered:
            if verbose:
                print(f"[kde-tint] '{name}' unchanged ({tpl.output_path})")
            continue

        tpl.output_path.parent.mkdir(parents=True, exist_ok=True)
        tpl.output_path.write_text(rendered, encoding="utf-8")
        updated.append(name)

        if verbose:
            print(
                f"[kde-tint] Updated '{name}' "
                f"(accent={context['accent'].hex}, mode={context['mode']}) -> {tpl.output_path}"
            )

        if tpl.post_hook:
            res = subprocess.run(tpl.post_hook, shell=True, check=False)
            if res.returncode != 0:
                print(
                    f"[kde-tint] WARNING: post_hook for '{name}' "
                    f"exited with code {res.returncode}"
                )

    return updated
