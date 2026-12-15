"""Color representation, conversion, and manipulation utilities."""

from __future__ import annotations

import colorsys
from dataclasses import dataclass


def _clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, val))


@dataclass(frozen=True)
class Color:
    """Immutable sRGB color with optional alpha (0.0..1.0 per channel)."""

    r: float
    g: float
    b: float
    a: float = 1.0

    @classmethod
    def from_hex(cls, hex_str: str) -> Color:
        """Parse #RGB, #RRGGBB, #RRGGBBAA, or without leading '#'."""
        s = hex_str.strip().lstrip("#")
        if len(s) == 3:
            s = "".join(c * 2 for c in s)
        if len(s) == 6:
            r, g, b = (int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
            return cls(r, g, b, 1.0)
        if len(s) == 8:
            r, g, b, a = (int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4, 6))
            return cls(r, g, b, a)
        raise ValueError(f"Invalid hex color: {hex_str!r}")

    @classmethod
    def from_rgb_255(cls, r: int, g: int, b: int, a: int = 255) -> Color:
        """Create Color from 0..255 integer channels."""
        return cls(
            _clamp(r / 255.0),
            _clamp(g / 255.0),
            _clamp(b / 255.0),
            _clamp(a / 255.0),
        )

    @classmethod
    def from_hsl(cls, h: float, s: float, l: float, a: float = 1.0) -> Color:
        """Create Color from HSL where h, s, l are in 0.0..1.0."""
        # colorsys.hls_to_rgb takes (h, l, s)
        r, g, b = colorsys.hls_to_rgb(h % 1.0, _clamp(l), _clamp(s))
        return cls(_clamp(r), _clamp(g), _clamp(b), _clamp(a))

    def to_rgb_255(self) -> tuple[int, int, int]:
        return (
            round(_clamp(self.r) * 255),
            round(_clamp(self.g) * 255),
            round(_clamp(self.b) * 255),
        )

    def to_rgba_255(self) -> tuple[int, int, int, int]:
        r, g, b = self.to_rgb_255()
        return (r, g, b, round(_clamp(self.a) * 255))

    def to_hsl(self) -> tuple[float, float, float]:
        """Return (h, s, l) in 0.0..1.0."""
        h, l, s = colorsys.rgb_to_hls(_clamp(self.r), _clamp(self.g), _clamp(self.b))
        return (h, s, l)

    # ── Template format properties (matugen-compatible) ───────────────────────

    @property
    def default(self) -> Color:
        """Alias for matugen compatibility: {{colors.primary.default.hex}}."""
        return self

    @property
    def hex(self) -> str:
        r, g, b = self.to_rgb_255()
        if self.a < 1.0:
            a = round(_clamp(self.a) * 255)
            return f"#{r:02x}{g:02x}{b:02x}{a:02x}"
        return f"#{r:02x}{g:02x}{b:02x}"

    @property
    def hex_rgb(self) -> str:
        """Always 6-digit #rrggbb without alpha."""
        r, g, b = self.to_rgb_255()
        return f"#{r:02x}{g:02x}{b:02x}"

    @property
    def hex_alpha(self) -> str:
        """Always 8-digit #rrggbbaa."""
        r, g, b, a = self.to_rgba_255()
        return f"#{r:02x}{g:02x}{b:02x}{a:02x}"

    @property
    def hex_stripped(self) -> str:
        return self.hex.lstrip("#")

    @property
    def rgb(self) -> str:
        r, g, b = self.to_rgb_255()
        return f"rgb({r}, {g}, {b})"

    @property
    def rgba(self) -> str:
        r, g, b = self.to_rgb_255()
        return f"rgba({r}, {g}, {b}, {self.a:.3g})"

    @property
    def rgb_comma(self) -> str:
        r, g, b = self.to_rgb_255()
        return f"{r}, {g}, {b}"

    @property
    def rgb_csv(self) -> str:
        r, g, b = self.to_rgb_255()
        return f"{r},{g},{b}"

    @property
    def hsl(self) -> str:
        h, s, l = self.to_hsl()
        return f"hsl({round(h * 360)}, {round(s * 100)}%, {round(l * 100)}%)"

    def __str__(self) -> str:
        return self.hex

    # ── Operations ────────────────────────────────────────────────────────────

    def mix(self, other: Color, amount: float) -> Color:
        """Linear RGB interpolation: self * (1 - amount) + other * amount."""
        t = _clamp(amount)
        return Color(
            self.r + (other.r - self.r) * t,
            self.g + (other.g - self.g) * t,
            self.b + (other.b - self.b) * t,
            self.a + (other.a - self.a) * t,
        )

    def lighten(self, amount: float) -> Color:
        """Increase HSL lightness by `amount` (0.0..1.0)."""
        h, s, l = self.to_hsl()
        return Color.from_hsl(h, s, _clamp(l + amount), self.a)

    def darken(self, amount: float) -> Color:
        """Decrease HSL lightness by `amount` (0.0..1.0)."""
        h, s, l = self.to_hsl()
        return Color.from_hsl(h, s, _clamp(l - amount), self.a)

    def with_lightness(self, lightness: float) -> Color:
        """Return color with the same hue & saturation and target HSL lightness."""
        h, s, _ = self.to_hsl()
        return Color.from_hsl(h, s, _clamp(lightness), self.a)

    def with_saturation(self, saturation: float) -> Color:
        """Return color with the same hue & lightness and target HSL saturation."""
        h, _, l = self.to_hsl()
        return Color.from_hsl(h, _clamp(saturation), l, self.a)

    def shift_hue(self, degrees: float) -> Color:
        """Rotate hue by `degrees` (-360..360)."""
        h, s, l = self.to_hsl()
        return Color.from_hsl((h + degrees / 360.0) % 1.0, s, l, self.a)

    def with_alpha(self, alpha: float) -> Color:
        return Color(self.r, self.g, self.b, _clamp(alpha))

    def luminance(self) -> float:
        """WCAG 2.x relative luminance (0.0 = black, 1.0 = white)."""
        def _lin(c: float) -> float:
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

        return 0.2126 * _lin(self.r) + 0.7152 * _lin(self.g) + 0.0722 * _lin(self.b)

    def is_dark(self) -> bool:
        return self.luminance() < 0.179

    def contrast_ratio(self, other: Color) -> float:
        l1 = self.luminance()
        l2 = other.luminance()
        hi, lo = max(l1, l2), min(l1, l2)
        return (hi + 0.05) / (lo + 0.05)

    def on_color(
        self,
        dark_fg: Color | None = None,
        light_fg: Color | None = None,
    ) -> Color:
        """Pick readable foreground color against self."""
        dark = dark_fg or Color.from_hex("#111116")
        light = light_fg or Color.from_hex("#f4f4f8")
        return light if self.contrast_ratio(light) >= self.contrast_ratio(dark) else dark
