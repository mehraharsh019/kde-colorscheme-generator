# kde-tint

A **matugen-inspired theme engine** powered by **KDE Plasma's active color scheme & accent color**.

Whenever you change your wallpaper (with *Accent color from wallpaper*), pick a new accent color, or switch Plasma color schemes (e.g. Breeze Light ↔ Breeze Dark), `kde-tint` regenerates a full color palette and renders any number of application theme templates from a single `config.toml`.

Works with **any application** that supports a custom theme or config file (Zed, Kitty, Alacritty, Waybar, Neovim, Hyprland, Fuzzel, etc.).

---

## How it works

1. **KDE Plasma Reader (`kdeglobals`)** — Reads `[General] AccentColor`, `ColorScheme`, and all `[Colors:*]` sections (`Window`, `View`, `Button`, `Header`, `Selection`, `Tooltip`, `Complementary`).
2. **Palette Generator** — Builds a unified palette containing:
   - **Matugen / Material-style tokens**: `primary`, `on_primary`, `primary_container`, `secondary`, `tertiary`, `surface`, `surface_container_*`, `on_surface`, `outline`, `error`, `warning`, `success`, etc.
   - **Tinted-neutral & terminal/editor tokens**: `tinted_bg`, `tinted_bg_alt`, `tinted_bg_elevated`, `tinted_surface`, `tinted_overlay`, `fg`, `fg_muted`, `red`, `green`, `blue`, etc.
   - **Direct KDE Plasma tokens**: `kde_accent`, `kde_window_bg`, `kde_view_bg`, `kde_selection_bg`, `kde_positive`, `kde_negative`, etc.
3. **Template Engine** — Reads each template's `input_path`, substitutes `{{...}}` placeholders and filters, writes `output_path`, and optionally runs `post_hook`.
4. **Watcher Hook (`kde-tint watch`)** — Watches `~/.config/kdeglobals` via `inotifywait` (or 2s polling fallback) and automatically updates all configured themes whenever KDE Plasma colors change.

---

## Installation

### Option 1: Standalone installer (no pip needed, Python 3.11+)
```bash
chmod +x install.sh
./install.sh
```

### Option 2: Editable / pipx install
```bash
pip install -e .
kde-tint init
kde-tint apply
```

Optional for instant file watching (instead of 2s polling):
```bash
# Arch: sudo pacman -S inotify-tools
# Fedora: sudo dnf install inotify-tools
# Ubuntu/Debian: sudo apt install inotify-tools
```

---

## Configuration (`~/.config/kde-tint/config.toml`)

```toml
[config]
mode = "auto"         # "auto" (from KDE), "dark", or "light"
tint_strength = 0.08  # 0.0..1.0 accent mix into neutral surfaces
debounce_ms = 250

[templates.zed]
input_path = "~/.config/kde-tint/templates/zed-kde-tint.json.tpl"
output_path = "~/.config/zed/themes/kde-tint.json"

[templates.kitty]
input_path = "~/.config/kde-tint/templates/kitty.conf.tpl"
output_path = "~/.config/kitty/themes/kde-tint.conf"
post_hook = "pkill -SIGUSR1 kitty || true"
```

Per-template `mode` and `tint_strength` can override `[config]`.

---

## Template Syntax

### Variables & Formats
Every color supports matugen-style dot access:
- `{{colors.primary.hex}}` → `#5f6eaf` (also `{{colors.primary.default.hex}}`)
- `{{colors.primary.hex_stripped}}` → `5f6eaf`
- `{{colors.primary.hex_alpha}}` → `#5f6eafff`
- `{{colors.primary.rgb}}` → `rgb(95, 110, 175)`
- `{{colors.primary.rgba}}` → `rgba(95, 110, 175, 1)`
- `{{colors.primary.rgb_comma}}` → `95, 110, 175`
- `{{colors.primary.hsl}}` → `hsl(229, 33%, 53%)`

Shortcuts & metadata: `{{accent}}`, `{{bg}}`, `{{fg}}`, `{{mode}}`, `{{is_dark}}`.

### Filters
Chain filters with `|`:
- `{{colors.primary | alpha: 0.22}}` → `#5f6eaf38`
- `{{colors.primary | rgba: 0.5}}` → `rgba(95, 110, 175, 0.5)`
- `{{colors.red | lighten: 0.1}}`
- `{{colors.primary | darken: 0.15}}`
- `{{colors.tinted_bg | mix: #ffffff, 0.05}}`
- `{{colors.primary | strip_hash | upper}}`

---

## CLI Commands

```bash
kde-tint init                 # Create ~/.config/kde-tint/config.toml & templates
kde-tint palette              # Print all generated color tokens from KDE Plasma
kde-tint palette --json       # Output palette as JSON
kde-tint apply                # Render all configured templates once
kde-tint apply --dry-run      # Preview without writing files
kde-tint apply --accent "#e06c75" --mode dark
kde-tint watch                # Watch kdeglobals and auto-update on changes
```
