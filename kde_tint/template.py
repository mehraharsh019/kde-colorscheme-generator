"""Matugen-inspired template renderer with dot-access and color filters."""

from __future__ import annotations

import re
from typing import Any

from .color import Color

_EXPR_RE = re.compile(r"\{\{\s*(.*?)\s*\}\}")


class TemplateRenderError(Exception):
    """Raised when a template contains an unknown variable or invalid filter."""


def _resolve_path(context: dict[str, Any], path: str) -> Any:
    """Resolve a dotted path like 'colors.primary.default.hex' against context."""
    parts = [p.strip() for p in path.split(".") if p.strip()]
    if not parts:
        raise TemplateRenderError("Empty template expression")

    cur: Any = context
    for i, part in enumerate(parts):
        if isinstance(cur, dict):
            if part not in cur:
                traversed = ".".join(parts[: i + 1])
                raise TemplateRenderError(f"Unknown template variable: '{traversed}'")
            cur = cur[part]
        elif hasattr(cur, part):
            cur = getattr(cur, part)
        else:
            traversed = ".".join(parts[: i + 1])
            raise TemplateRenderError(f"Unknown attribute '{part}' in '{traversed}'")
    return cur


def _to_color(val: Any, context: dict[str, Any]) -> Color:
    if isinstance(val, Color):
        return val
    if isinstance(val, str):
        if val.startswith("#") or re.fullmatch(r"[0-9a-fA-F]{6,8}", val):
            return Color.from_hex(val)
        # Allow referencing another color token inside a filter, e.g. mix: colors.bg, 0.1
        resolved = _resolve_path(context, val)
        if isinstance(resolved, Color):
            return resolved
    raise TemplateRenderError(f"Expected a color value, got {val!r}")


def _apply_filter(val: Any, filter_expr: str, context: dict[str, Any]) -> Any:
    """Apply a single filter like 'alpha: 0.22' or 'hex_stripped' to val."""
    if ":" in filter_expr:
        name, raw_args = filter_expr.split(":", 1)
        name = name.strip().lower()
        args = [a.strip() for a in raw_args.split(",")]
    else:
        name = filter_expr.strip().lower()
        args = []

    # Format-only property filters on Color
    if name in (
        "hex",
        "hex_rgb",
        "hex_alpha",
        "hex_stripped",
        "rgb",
        "rgba",
        "rgb_comma",
        "rgb_csv",
        "hsl",
    ):
        if name == "rgba" and len(args) == 1:
            color = _to_color(val, context).with_alpha(float(args[0]))
            return color.rgba
        color = _to_color(val, context)
        return getattr(color, name)

    if name in ("alpha", "with_alpha"):
        if len(args) != 1:
            raise TemplateRenderError(f"Filter '{name}' requires 1 argument (0.0..1.0)")
        return _to_color(val, context).with_alpha(float(args[0]))

    if name == "lighten":
        if len(args) != 1:
            raise TemplateRenderError("Filter 'lighten' requires 1 argument (0.0..1.0)")
        return _to_color(val, context).lighten(float(args[0]))

    if name == "darken":
        if len(args) != 1:
            raise TemplateRenderError("Filter 'darken' requires 1 argument (0.0..1.0)")
        return _to_color(val, context).darken(float(args[0]))

    if name == "mix":
        if len(args) != 2:
            raise TemplateRenderError("Filter 'mix' requires 2 arguments: color, amount")
        other = _to_color(args[0], context)
        amount = float(args[1])
        return _to_color(val, context).mix(other, amount)

    if name == "strip_hash":
        return str(val).lstrip("#")

    if name == "upper":
        return str(val).upper()

    if name == "lower":
        return str(val).lower()

    raise TemplateRenderError(f"Unknown template filter: '{name}'")


def render_template(template_text: str, context: dict[str, Any]) -> str:
    """Render template_text by substituting {{ ... }} expressions from context."""
    # Temporarily protect escaped \{{
    sentinel = "\x00ESCAPED_OPEN_BRACE\x00"
    text = template_text.replace(r"\{{", sentinel)

    def _replace(match: re.Match[str]) -> str:
        expr = match.group(1)
        line_no = text[: match.start()].count("\n") + 1
        parts = [p.strip() for p in expr.split("|")]
        try:
            val = _resolve_path(context, parts[0])
            for flt in parts[1:]:
                if flt:
                    val = _apply_filter(val, flt, context)
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        except TemplateRenderError as exc:
            raise TemplateRenderError(f"Line {line_no}: {exc}") from exc
        except ValueError as exc:
            raise TemplateRenderError(f"Line {line_no}: Invalid value in '{expr}': {exc}") from exc

    rendered = _EXPR_RE.sub(_replace, text)
    return rendered.replace(sentinel, "{{")
