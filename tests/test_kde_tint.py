"""Unit and integration tests for kde-tint."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from kde_tint.color import Color
from kde_tint.config import ConfigError, load_config
from kde_tint.engine import apply_templates
from kde_tint.kde import parse_kdeglobals_text
from kde_tint.palette import build_palette
from kde_tint.template import TemplateRenderError, render_template

SAMPLE_KDEGLOBALS_LIGHT = """
[General]
AccentColor=95,110,175
ColorScheme=BreezeLight
ColorSchemeHash=abc123

[Colors:Window]
BackgroundNormal=239,240,241
BackgroundAlternate=227,229,231
ForegroundNormal=35,38,41
ForegroundNegative=218,68,83
ForegroundNeutral=246,116,0
ForegroundPositive=39,174,96

[Colors:Button]
DecorationFocus=95,110,175
"""

SAMPLE_KDEGLOBALS_DARK = """
[General]
AccentColor=61,174,233
ColorScheme=BreezeDark

[Colors:Window]
BackgroundNormal=42,46,50
ForegroundNormal=252,252,252
"""


class TestColor(unittest.TestCase):
    def test_formats(self) -> None:
        c = Color.from_hex("#5f6eaf")
        self.assertEqual(c.hex, "#5f6eaf")
        self.assertEqual(c.default.hex, "#5f6eaf")
        self.assertEqual(c.hex_stripped, "5f6eaf")
        self.assertEqual(c.hex_alpha, "#5f6eafff")
        self.assertEqual(c.rgb, "rgb(95, 110, 175)")
        self.assertEqual(c.rgb_comma, "95, 110, 175")
        self.assertIn("hsl(", c.hsl)

    def test_mix_and_alpha(self) -> None:
        black = Color.from_hex("#000000")
        white = Color.from_hex("#ffffff")
        mid = black.mix(white, 0.5)
        self.assertAlmostEqual(mid.r, 0.5, places=2)
        alpha = black.with_alpha(0.5)
        self.assertEqual(alpha.hex, "#00000080")


class TestKdeParser(unittest.TestCase):
    def test_parse_light_and_dark(self) -> None:
        light = parse_kdeglobals_text(SAMPLE_KDEGLOBALS_LIGHT)
        self.assertEqual(light.accent.hex, "#5f6eaf")
        self.assertEqual(light.detected_mode, "light")
        self.assertEqual(light.color_scheme, "BreezeLight")
        self.assertEqual(light.window.foreground_negative.hex, "#da4453")

        dark = parse_kdeglobals_text(SAMPLE_KDEGLOBALS_DARK)
        self.assertEqual(dark.accent.hex, "#3daee9")
        self.assertEqual(dark.detected_mode, "dark")
        self.assertNotEqual(light.fingerprint, dark.fingerprint)

    def test_fallback_to_decoration_focus(self) -> None:
        text = """
[Colors:Button]
DecorationFocus=224,108,117
"""
        kde = parse_kdeglobals_text(text)
        self.assertEqual(kde.accent.hex, "#e06c75")


class TestTemplateEngine(unittest.TestCase):
    def test_render_and_filters(self) -> None:
        kde = parse_kdeglobals_text(SAMPLE_KDEGLOBALS_DARK)
        pal = build_palette(kde, mode="dark", tint_strength=0.10)

        tpl = (
            "primary={{colors.primary.default.hex}} "
            "stripped={{colors.primary.hex_stripped | upper}} "
            "alpha={{colors.primary | alpha: 0.5}} "
            "rgba={{colors.primary | rgba: 0.25}} "
            "lit={{colors.red | lighten: 0.1}} "
            "mixed={{colors.tinted_bg | mix: #ffffff, 0.1}} "
            "escaped=\\{{not_a_var}}"
        )
        out = render_template(tpl, pal)
        self.assertIn("primary=#3daee9", out)
        self.assertIn("stripped=3DAEE9", out)
        self.assertIn("alpha=#3daee980", out)
        self.assertIn("rgba=rgba(61, 174, 233, 0.25)", out)
        self.assertIn("escaped={{not_a_var}}", out)
        self.assertNotIn("{{colors", out)

    def test_unknown_variable_raises_with_line_number(self) -> None:
        kde = parse_kdeglobals_text(SAMPLE_KDEGLOBALS_DARK)
        pal = build_palette(kde)
        with self.assertRaises(TemplateRenderError) as ctx:
            render_template("line1\n{{colors.does_not_exist.hex}}", pal)
        self.assertIn("Line 2:", str(ctx.exception))


class TestEndToEndZedTemplate(unittest.TestCase):
    def test_config_and_zed_template_render(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        zed_tpl = repo_root / "templates" / "zed-kde-tint.json.tpl"
        self.assertTrue(zed_tpl.exists())

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            kdeglobals = tmp_path / "kdeglobals"
            kdeglobals.write_text(SAMPLE_KDEGLOBALS_DARK, encoding="utf-8")

            out_zed = tmp_path / "out" / "kde-tint.json"
            hook_marker = tmp_path / "hook_ran.txt"
            cfg_file = tmp_path / "config.toml"
            cfg_file.write_text(
                f"""
[config]
mode = "auto"
tint_strength = 0.08
kdeglobals_path = "{kdeglobals}"

[templates.zed]
input_path = "{zed_tpl}"
output_path = "{out_zed}"
post_hook = "echo ok > '{hook_marker}'"
""",
                encoding="utf-8",
            )

            cfg = load_config(cfg_file)
            updated = apply_templates(cfg, verbose=False)
            self.assertEqual(updated, ["zed"])
            self.assertTrue(out_zed.exists())
            self.assertTrue(hook_marker.exists())

            rendered_text = out_zed.read_text(encoding="utf-8")
            self.assertNotIn("{{", rendered_text)
            parsed = json.loads(rendered_text)
            self.assertEqual(parsed["themes"][0]["appearance"], "dark")
            self.assertEqual(parsed["themes"][0]["style"]["text.accent"], "#3daee9")

            # Re-running without changes should be a no-op
            updated_again = apply_templates(cfg, verbose=False)
            self.assertEqual(updated_again, [])

    def test_missing_config_raises(self) -> None:
        with self.assertRaises(ConfigError):
            load_config(Path("/nonexistent/kde-tint-config.toml"))


if __name__ == "__main__":
    unittest.main()
