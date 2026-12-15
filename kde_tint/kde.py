"""Read and parse active KDE Plasma color settings from kdeglobals."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from .color import Color

DEFAULT_KDEGLOBALS = Path.home() / ".config" / "kdeglobals"
DEFAULT_ACCENT = Color.from_hex("#61afef")


def _parse_rgb_csv(value: str) -> Color | None:
    """Parse KDE's 'r,g,b' or 'r,g,b,a' integer string into a Color."""
    parts = [p.strip() for p in value.split(",")]
    if len(parts) not in (3, 4):
        return None
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return None
    if len(nums) == 3:
        return Color.from_rgb_255(nums[0], nums[1], nums[2])
    return Color.from_rgb_255(nums[0], nums[1], nums[2], nums[3])


@dataclass
class KdeSectionColors:
    background_normal: Color | None = None
    background_alternate: Color | None = None
    foreground_normal: Color | None = None
    foreground_inactive: Color | None = None
    foreground_active: Color | None = None
    foreground_link: Color | None = None
    foreground_visited: Color | None = None
    foreground_negative: Color | None = None
    foreground_neutral: Color | None = None
    foreground_positive: Color | None = None
    decoration_focus: Color | None = None
    decoration_hover: Color | None = None


_KEY_MAP = {
    "BackgroundNormal": "background_normal",
    "BackgroundAlternate": "background_alternate",
    "ForegroundNormal": "foreground_normal",
    "ForegroundInactive": "foreground_inactive",
    "ForegroundActive": "foreground_active",
    "ForegroundLink": "foreground_link",
    "ForegroundVisited": "foreground_visited",
    "ForegroundNegative": "foreground_negative",
    "ForegroundNeutral": "foreground_neutral",
    "ForegroundPositive": "foreground_positive",
    "DecorationFocus": "decoration_focus",
    "DecorationHover": "decoration_hover",
}


@dataclass
class KdeThemeData:
    """Parsed KDE Plasma color palette and metadata."""

    accent: Color = field(default_factory=lambda: DEFAULT_ACCENT)
    color_scheme: str = ""
    color_scheme_hash: str = ""
    sections: dict[str, KdeSectionColors] = field(default_factory=dict)
    fingerprint: str = ""

    @property
    def window(self) -> KdeSectionColors:
        return self.sections.get("Window", KdeSectionColors())

    @property
    def view(self) -> KdeSectionColors:
        return self.sections.get("View", self.window)

    @property
    def button(self) -> KdeSectionColors:
        return self.sections.get("Button", self.window)

    @property
    def header(self) -> KdeSectionColors:
        return self.sections.get("Header", self.window)

    @property
    def selection(self) -> KdeSectionColors:
        return self.sections.get("Selection", self.window)

    @property
    def tooltip(self) -> KdeSectionColors:
        return self.sections.get("Tooltip", self.window)

    @property
    def complementary(self) -> KdeSectionColors:
        return self.sections.get("Complementary", self.window)

    @property
    def detected_mode(self) -> str:
        """Return 'dark' or 'light' based on Window BackgroundNormal luminance."""
        bg = self.window.background_normal or self.view.background_normal
        if bg is None:
            return "dark"
        return "dark" if bg.is_dark() else "light"


def parse_kdeglobals_text(text: str) -> KdeThemeData:
    """Parse kdeglobals INI-like content into KdeThemeData."""
    data = KdeThemeData()
    current_section: str | None = None
    accent_from_general: Color | None = None
    relevant_lines: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("["):
            current_section = line
            continue
        if "=" not in line:
            continue

        key, val = (p.strip() for p in line.split("=", 1))

        if current_section == "[General]":
            if key == "AccentColor":
                accent_from_general = _parse_rgb_csv(val)
                relevant_lines.append(f"General.AccentColor={val}")
            elif key == "ColorScheme":
                data.color_scheme = val
                relevant_lines.append(f"General.ColorScheme={val}")
            elif key == "ColorSchemeHash":
                data.color_scheme_hash = val
                relevant_lines.append(f"General.ColorSchemeHash={val}")

        elif current_section and current_section.startswith("[Colors:") and current_section.endswith("]"):
            # Skip sub-sections like [Colors:Header][Inactive]
            sec_name = current_section[len("[Colors:") : -1]
            if "[" in sec_name:
                continue
            attr = _KEY_MAP.get(key)
            if attr:
                color = _parse_rgb_csv(val)
                if color is not None:
                    sec = data.sections.setdefault(sec_name, KdeSectionColors())
                    setattr(sec, attr, color)
                    relevant_lines.append(f"{sec_name}.{key}={val}")

    # Resolve accent color: [General] AccentColor -> [Colors:Button] DecorationFocus -> fallback
    if accent_from_general is not None:
        data.accent = accent_from_general
    elif data.button.decoration_focus is not None:
        data.accent = data.button.decoration_focus
    elif data.window.decoration_focus is not None:
        data.accent = data.window.decoration_focus
    else:
        data.accent = DEFAULT_ACCENT

    relevant_lines.sort()
    data.fingerprint = hashlib.sha256("\n".join(relevant_lines).encode()).hexdigest()
    return data


def read_kde_theme(path: Path | None = None) -> KdeThemeData:
    """Read and parse kdeglobals from disk (returns defaults if missing)."""
    target = path or DEFAULT_KDEGLOBALS
    if not target.exists():
        return KdeThemeData()
    return parse_kdeglobals_text(target.read_text(errors="replace"))
