#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCAL_BIN="$HOME/.local/bin"
SHARE_DIR="$HOME/.local/share/kde-tint"
SERVICE_DIR="$HOME/.config/systemd/user"
AUTOSTART_DIR="$HOME/.config/autostart"

echo "==> Installing kde-tint"

# 1. Install package files and launcher script (no pip required)
mkdir -p "$LOCAL_BIN" "$SHARE_DIR"
rm -rf "$SHARE_DIR/kde_tint" "$SHARE_DIR/templates" "$SHARE_DIR/scripts"
cp -r "$SCRIPT_DIR/kde_tint" "$SHARE_DIR/kde_tint"
cp -r "$SCRIPT_DIR/templates" "$SHARE_DIR/templates"

cat > "$LOCAL_BIN/kde-tint" << 'EOF'
#!/usr/bin/env bash
export PYTHONPATH="$HOME/.local/share/kde-tint${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m kde_tint.cli "$@"
EOF
chmod +x "$LOCAL_BIN/kde-tint"
echo "    Launcher → $LOCAL_BIN/kde-tint"

# 2. Initialize default config & templates if not already present
"$LOCAL_BIN/kde-tint" init

# 2b. Set up local VS Code theme extension manifest
VSCODE_EXT_DIR="$HOME/.vscode/extensions/kde-tint-theme"
if [ -d "$HOME/.vscode" ] || command -v code > /dev/null 2>&1; then
    mkdir -p "$VSCODE_EXT_DIR/themes"
    if [ ! -f "$VSCODE_EXT_DIR/package.json" ]; then
        cat > "$VSCODE_EXT_DIR/package.json" << 'EOF'
{
  "name": "kde-tint-theme",
  "displayName": "KDE Tint",
  "publisher": "kde-tint",
  "version": "0.1.0",
  "engines": { "vscode": "^1.70.0" },
  "categories": ["Themes"],
  "contributes": {
    "themes": [
      {
        "label": "KDE Tint",
        "uiTheme": "vs-dark",
        "path": "./themes/kde-tint-color-theme.json"
      }
    ]
  }
}
EOF
        echo "    VS Code extension manifest → $VSCODE_EXT_DIR/package.json"
    fi
fi

# 3. Run once immediately to generate themes
echo "    Generating initial themes…"
"$LOCAL_BIN/kde-tint" apply

# 4a. If systemd --user is available, use it (preferred)
if systemctl --user status > /dev/null 2>&1; then
    mkdir -p "$SERVICE_DIR"
    cp "$SCRIPT_DIR/kde-tint.service" "$SERVICE_DIR/"
    systemctl --user daemon-reload
    systemctl --user enable --now kde-tint.service
    echo "    Systemd service enabled: kde-tint.service"
else
    # 4b. Fall back to KDE autostart
    mkdir -p "$AUTOSTART_DIR"
    cp "$SCRIPT_DIR/kde-tint-autostart.desktop" "$AUTOSTART_DIR/"
    echo "    KDE autostart entry installed → $AUTOSTART_DIR"
fi

echo ""
echo "Done!"
echo "  Config:    ~/.config/kde-tint/config.toml"
echo "  Templates: ~/.config/kde-tint/templates/"
echo "  Inspect palette: kde-tint palette"
