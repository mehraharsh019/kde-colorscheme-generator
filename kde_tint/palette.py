"""Generate a unified color palette from KDE Plasma theme data."""

from __future__ import annotations

from typing import Any

from .color import Color
from .kde import KdeThemeData

# Neutral base ramps (Adwaita/libadwaita-inspired) for clean accent tinting
_DARK_NEUTRALS = {
    "bg": Color.from_hex("#242424"),
    "bg_alt": Color.from_hex("#2d2d2d"),
    "bg_elevated": Color.from_hex("#303030"),
    "surface": Color.from_hex("#383838"),
    "overlay": Color.from_hex("#404040"),
    "fg": Color.from_hex("#dedee3"),
    "fg_muted": Color.from_hex("#a9a9b0"),
    "fg_subtle": Color.from_hex("#68686f"),
    "comment": Color.from_hex("#85858c"),
}

_LIGHT_NEUTRALS = {
    "bg": Color.from_hex("#f2f2f5"),
    "bg_alt": Color.from_hex("#e8e8ed"),
    "bg_elevated": Color.from_hex("#dfdfe6"),
    "surface": Color.from_hex("#ffffff"),
    "overlay": Color.from_hex("#d5d5de"),
    "fg": Color.from_hex("#18181e"),
    "fg_muted": Color.from_hex("#464652"),
    "fg_subtle": Color.from_hex("#646472"),
    "comment": Color.from_hex("#646472"),
}

_DARK_SYNTAX = {
    "red": Color.from_hex("#ff7b7b"),
    "orange": Color.from_hex("#ffa348"),
    "yellow": Color.from_hex("#f6c86e"),
    "green": Color.from_hex("#b8d98a"),
    "cyan": Color.from_hex("#67d5d8"),
    "blue": Color.from_hex("#79c8f2"),
    "purple": Color.from_hex("#c58af9"),
}

_LIGHT_SYNTAX = {
    "red": Color.from_hex("#c92a2a"),
    "orange": Color.from_hex("#c25400"),
    "yellow": Color.from_hex("#9c6d00"),
    "green": Color.from_hex("#2f7d32"),
    "cyan": Color.from_hex("#007980"),
    "blue": Color.from_hex("#1565c0"),
    "purple": Color.from_hex("#7b2cbf"),
}


def build_palette(
    kde: KdeThemeData,
    mode: str = "auto",
    tint_strength: float = 0.08,
    accent_override: Color | None = None,
) -> dict[str, Any]:
    """
    Build the full template context from parsed KDE Plasma theme data.

    Args:
        kde: Parsed KdeThemeData from kdeglobals.
        mode: "auto", "dark", or "light".
        tint_strength: 0.0..1.0 mix ratio of accent into neutral surfaces.
        accent_override: Optional manual accent Color overriding kde.accent.
    """
    resolved_mode = kde.detected_mode if mode == "auto" else mode
    if resolved_mode not in ("dark", "light"):
        resolved_mode = "dark"
    is_dark = resolved_mode == "dark"

    accent = accent_override or kde.accent
    neutrals = _DARK_NEUTRALS if is_dark else _LIGHT_NEUTRALS
    syntax = _DARK_SYNTAX if is_dark else _LIGHT_SYNTAX

    # Tinted neutral surfaces (preserves kde-zed-tint signature look)
    tinted_bg = neutrals["bg"].mix(accent, tint_strength)
    tinted_bg_alt = neutrals["bg_alt"].mix(accent, tint_strength)
    tinted_bg_elevated = neutrals["bg_elevated"].mix(accent, tint_strength)
    tinted_surface = neutrals["surface"].mix(accent, tint_strength)
    tinted_overlay = neutrals["overlay"].mix(accent, tint_strength)

    # Derived Material/Matugen-style semantic tokens
    primary = accent
    secondary = accent.shift_hue(30).with_saturation(
        max(0.2, accent.to_hsl()[1] * 0.65)
    )
    tertiary = accent.shift_hue(-45)

    if is_dark:
        primary_container = tinted_bg_elevated.mix(primary, 0.30)
        secondary_container = tinted_bg_elevated.mix(secondary, 0.25)
        tertiary_container = tinted_bg_elevated.mix(tertiary, 0.25)
        surface_dim = tinted_bg.darken(0.03)
        surface_bright = tinted_overlay.lighten(0.05)
        surface_container_lowest = tinted_bg.darken(0.04)
        surface_container_low = tinted_bg
        surface_container = tinted_bg_alt
        surface_container_high = tinted_bg_elevated
        surface_container_highest = tinted_surface
        inverse_surface = Color.from_hex("#e4e4ea")
        inverse_on_surface = Color.from_hex("#1c1c21")
        outline = tinted_overlay.lighten(0.14)
        outline_variant = tinted_overlay
    else:
        primary_container = tinted_surface.mix(primary, 0.22)
        secondary_container = tinted_surface.mix(secondary, 0.18)
        tertiary_container = tinted_surface.mix(tertiary, 0.18)
        surface_dim = tinted_bg_elevated
        surface_bright = tinted_surface
        surface_container_lowest = tinted_surface
        surface_container_low = tinted_bg
        surface_container = tinted_bg_alt
        surface_container_high = tinted_bg_elevated
        surface_container_highest = tinted_overlay
        inverse_surface = Color.from_hex("#2b2b31")
        inverse_on_surface = Color.from_hex("#f2f2f6")
        outline = tinted_overlay.darken(0.22)
        outline_variant = tinted_overlay.darken(0.08)

    # Semantic status colors (prefer KDE's if present, else syntax defaults)
    error = kde.window.foreground_negative or syntax["red"]
    warning = kde.window.foreground_neutral or syntax["yellow"]
    success = kde.window.foreground_positive or syntax["green"]
    info = kde.window.foreground_link or syntax["blue"]

    # Direct KDE colors (with safe fallbacks)
    win_bg = kde.window.background_normal or tinted_bg
    win_bg_alt = kde.window.background_alternate or tinted_bg_alt
    win_fg = kde.window.foreground_normal or neutrals["fg"]
    view_bg = kde.view.background_normal or tinted_bg
    view_bg_alt = kde.view.background_alternate or tinted_bg_alt
    view_fg = kde.view.foreground_normal or neutrals["fg"]
    btn_bg = kde.button.background_normal or tinted_bg_elevated
    btn_fg = kde.button.foreground_normal or neutrals["fg"]
    hdr_bg = kde.header.background_normal or tinted_bg_elevated
    hdr_fg = kde.header.foreground_normal or neutrals["fg"]
    sel_bg = kde.selection.background_normal or primary.with_alpha(0.25)
    sel_fg = kde.selection.foreground_normal or primary.on_color()
    tip_bg = kde.tooltip.background_normal or tinted_surface
    tip_fg = kde.tooltip.foreground_normal or neutrals["fg"]
    comp_bg = kde.complementary.background_normal or tinted_bg_alt
    comp_fg = kde.complementary.foreground_normal or neutrals["fg"]

    colors: dict[str, Color] = {
        # Material / Matugen semantic tokens
        "primary": primary,
        "on_primary": primary.on_color(),
        "primary_container": primary_container,
        "on_primary_container": primary_container.on_color(
            neutrals["fg"] if not is_dark else None,
            neutrals["fg"] if is_dark else None,
        ),
        "secondary": secondary,
        "on_secondary": secondary.on_color(),
        "secondary_container": secondary_container,
        "on_secondary_container": secondary_container.on_color(),
        "tertiary": tertiary,
        "on_tertiary": tertiary.on_color(),
        "tertiary_container": tertiary_container,
        "on_tertiary_container": tertiary_container.on_color(),
        "background": tinted_bg,
        "on_background": neutrals["fg"],
        "surface": tinted_bg,
        "surface_dim": surface_dim,
        "surface_bright": surface_bright,
        "surface_container_lowest": surface_container_lowest,
        "surface_container_low": surface_container_low,
        "surface_container": surface_container,
        "surface_container_high": surface_container_high,
        "surface_container_highest": surface_container_highest,
        "on_surface": neutrals["fg"],
        "on_surface_variant": neutrals["fg_muted"],
        "on_surface_subtle": neutrals["fg_subtle"],
        "outline": outline,
        "outline_variant": outline_variant,
        "inverse_surface": inverse_surface,
        "inverse_on_surface": inverse_on_surface,
        "inverse_primary": primary.lighten(0.2) if is_dark else primary.darken(0.2),
        "error": error,
        "on_error": error.on_color(),
        "warning": warning,
        "on_warning": warning.on_color(),
        "success": success,
        "on_success": success.on_color(),
        "info": info,
        "on_info": info.on_color(),
        "shadow": Color.from_hex("#000000"),
        "scrim": Color.from_hex("#000000"),
        # Tinted neutrals & editor/terminal tokens
        "tinted_bg": tinted_bg,
        "tinted_bg_alt": tinted_bg_alt,
        "tinted_bg_elevated": tinted_bg_elevated,
        "tinted_surface": tinted_surface,
        "tinted_overlay": tinted_overlay,
        "ansi_black": tinted_surface if is_dark else Color.from_hex("#1c1c22"),
        "ansi_bright_black": Color.from_hex("#787885") if is_dark else Color.from_hex("#555562"),
        "ansi_white": neutrals["fg"] if is_dark else Color.from_hex("#2e2e36"),
        "ansi_bright_white": Color.from_hex("#ffffff") if is_dark else Color.from_hex("#141418"),
        "fg": neutrals["fg"],
        "fg_muted": neutrals["fg_muted"],
        "fg_subtle": neutrals["fg_subtle"],
        "comment": neutrals["comment"],
        "selection": primary.with_alpha(0.22),
        "line_highlight": primary.with_alpha(0.06),
        "cursor": primary,
        "border_focused": primary.with_alpha(0.50),
        "red": syntax["red"],
        "orange": syntax["orange"],
        "yellow": syntax["yellow"],
        "green": syntax["green"],
        "cyan": syntax["cyan"],
        "blue": syntax["blue"],
        "purple": syntax["purple"],
        "magenta": syntax["purple"],
        # Direct KDE Plasma tokens
        "kde_accent": kde.accent,
        "kde_window_bg": win_bg,
        "kde_window_bg_alt": win_bg_alt,
        "kde_window_fg": win_fg,
        "kde_view_bg": view_bg,
        "kde_view_bg_alt": view_bg_alt,
        "kde_view_fg": view_fg,
        "kde_button_bg": btn_bg,
        "kde_button_fg": btn_fg,
        "kde_header_bg": hdr_bg,
        "kde_header_fg": hdr_fg,
        "kde_selection_bg": sel_bg,
        "kde_selection_fg": sel_fg,
        "kde_tooltip_bg": tip_bg,
        "kde_tooltip_fg": tip_fg,
        "kde_complementary_bg": comp_bg,
        "kde_complementary_fg": comp_fg,
        "kde_focus": kde.window.decoration_focus or primary,
        "kde_hover": kde.window.decoration_hover or primary,
        "kde_positive": kde.window.foreground_positive or syntax["green"],
        "kde_negative": kde.window.foreground_negative or syntax["red"],
        "kde_neutral": kde.window.foreground_neutral or syntax["yellow"],
        "kde_link": kde.window.foreground_link or syntax["blue"],
        "kde_visited": kde.window.foreground_visited or syntax["purple"],
        "kde_inactive_fg": kde.window.foreground_inactive or neutrals["fg_muted"],
    }

    return {
        "mode": resolved_mode,
        "is_dark": is_dark,
        "tint_strength": tint_strength,
        "kde": {
            "color_scheme": kde.color_scheme,
            "color_scheme_hash": kde.color_scheme_hash,
        },
        "colors": colors,
        # Top-level shortcuts
        "accent": primary,
        "bg": tinted_bg,
        "fg": neutrals["fg"],
    }
