{
  "name": "KDE Tint",
  "type": "{{mode}}",
  "semanticHighlighting": true,
  "colors": {
    "focusBorder": "{{colors.border_focused.hex}}",
    "foreground": "{{colors.fg.hex}}",
    "disabledForeground": "{{colors.fg_muted | alpha: 0.55}}",
    "descriptionForeground": "{{colors.fg_muted.hex}}",
    "errorForeground": "{{colors.red.hex}}",
    "icon.foreground": "{{colors.fg_muted.hex}}",
    "selection.background": "{{colors.primary | alpha: 0.25}}",

    "textLink.foreground": "{{colors.primary.hex}}",
    "textLink.activeForeground": "{{colors.primary | lighten: 0.1}}",

    "button.background": "{{colors.primary.hex}}",
    "button.foreground": "{{colors.on_primary.hex}}",
    "button.hoverBackground": "{{colors.primary | lighten: 0.08}}",
    "button.secondaryBackground": "{{colors.tinted_overlay.hex}}",
    "button.secondaryForeground": "{{colors.fg.hex}}",

    "input.background": "{{colors.tinted_surface.hex}}",
    "input.foreground": "{{colors.fg.hex}}",
    "input.border": "{{colors.outline_variant.hex}}",
    "input.placeholderForeground": "{{colors.fg_subtle.hex}}",

    "dropdown.background": "{{colors.tinted_surface.hex}}",
    "dropdown.foreground": "{{colors.fg.hex}}",
    "dropdown.border": "{{colors.outline_variant.hex}}",

    "badge.background": "{{colors.primary.hex}}",
    "badge.foreground": "{{colors.on_primary.hex}}",

    "list.activeSelectionBackground": "{{colors.primary | alpha: 0.20}}",
    "list.activeSelectionForeground": "{{colors.fg.hex}}",
    "list.inactiveSelectionBackground": "{{colors.primary | alpha: 0.12}}",
    "list.inactiveSelectionForeground": "{{colors.fg.hex}}",
    "list.hoverBackground": "{{colors.primary | alpha: 0.08}}",
    "list.highlightForeground": "{{colors.primary.hex}}",
    "list.errorForeground": "{{colors.red.hex}}",
    "list.warningForeground": "{{colors.yellow.hex}}",

    "activityBar.background": "{{colors.tinted_bg_alt.hex}}",
    "activityBar.foreground": "{{colors.fg.hex}}",
    "activityBar.inactiveForeground": "{{colors.fg_muted.hex}}",
    "activityBar.border": "{{colors.outline_variant.hex}}",
    "activityBarBadge.background": "{{colors.primary.hex}}",
    "activityBarBadge.foreground": "{{colors.on_primary.hex}}",

    "sideBar.background": "{{colors.tinted_bg_alt.hex}}",
    "sideBar.foreground": "{{colors.fg.hex}}",
    "sideBar.border": "{{colors.outline_variant.hex}}",
    "sideBarTitle.foreground": "{{colors.fg.hex}}",
    "sideBarSectionHeader.background": "{{colors.tinted_bg_elevated.hex}}",
    "sideBarSectionHeader.foreground": "{{colors.fg.hex}}",

    "titleBar.activeBackground": "{{colors.tinted_bg_elevated.hex}}",
    "titleBar.activeForeground": "{{colors.fg.hex}}",
    "titleBar.inactiveBackground": "{{colors.tinted_bg_alt.hex}}",
    "titleBar.inactiveForeground": "{{colors.fg_muted.hex}}",
    "titleBar.border": "{{colors.outline_variant.hex}}",

    "editorGroupHeader.tabsBackground": "{{colors.tinted_bg_alt.hex}}",
    "editorGroupHeader.tabsBorder": "{{colors.outline_variant.hex}}",
    "editorGroup.border": "{{colors.outline_variant.hex}}",

    "tab.activeBackground": "{{colors.tinted_surface.hex}}",
    "tab.activeForeground": "{{colors.fg.hex}}",
    "tab.activeBorderTop": "{{colors.primary.hex}}",
    "tab.inactiveBackground": "{{colors.tinted_bg_alt.hex}}",
    "tab.inactiveForeground": "{{colors.fg_muted.hex}}",
    "tab.border": "{{colors.outline_variant.hex}}",

    "editor.background": "{{colors.tinted_surface.hex}}",
    "editor.foreground": "{{colors.fg.hex}}",
    "editor.lineHighlightBackground": "{{colors.line_highlight.hex}}",
    "editor.selectionBackground": "{{colors.primary | alpha: 0.22}}",
    "editor.selectionHighlightBackground": "{{colors.primary | alpha: 0.12}}",
    "editor.findMatchBackground": "{{colors.primary | alpha: 0.30}}",
    "editor.findMatchHighlightBackground": "{{colors.primary | alpha: 0.16}}",
    "editorCursor.foreground": "{{colors.cursor.hex}}",
    "editorLineNumber.foreground": "{{colors.fg_subtle.hex}}",
    "editorLineNumber.activeForeground": "{{colors.primary.hex}}",
    "editorIndentGuide.background1": "{{colors.fg_subtle | alpha: 0.18}}",
    "editorIndentGuide.activeBackground1": "{{colors.primary | alpha: 0.35}}",
    "editorWhitespace.foreground": "{{colors.fg_subtle | alpha: 0.25}}",
    "editorBracketMatch.background": "{{colors.primary | alpha: 0.18}}",
    "editorBracketMatch.border": "{{colors.primary.hex}}",

    "editorGutter.background": "{{colors.tinted_surface.hex}}",
    "editorGutter.addedBackground": "{{colors.green.hex}}",
    "editorGutter.modifiedBackground": "{{colors.yellow.hex}}",
    "editorGutter.deletedBackground": "{{colors.red.hex}}",

    "editorWidget.background": "{{colors.tinted_bg_elevated.hex}}",
    "editorWidget.border": "{{colors.outline_variant.hex}}",
    "editorSuggestWidget.background": "{{colors.tinted_bg_elevated.hex}}",
    "editorSuggestWidget.border": "{{colors.outline_variant.hex}}",
    "editorSuggestWidget.selectedBackground": "{{colors.primary | alpha: 0.20}}",

    "panel.background": "{{colors.tinted_bg.hex}}",
    "panel.border": "{{colors.outline_variant.hex}}",
    "panelTitle.activeBorder": "{{colors.primary.hex}}",
    "panelTitle.activeForeground": "{{colors.fg.hex}}",
    "panelTitle.inactiveForeground": "{{colors.fg_muted.hex}}",

    "statusBar.background": "{{colors.tinted_bg_alt.hex}}",
    "statusBar.foreground": "{{colors.fg.hex}}",
    "statusBar.border": "{{colors.outline_variant.hex}}",
    "statusBar.noFolderBackground": "{{colors.tinted_bg_alt.hex}}",
    "statusBar.debuggingBackground": "{{colors.primary.hex}}",
    "statusBar.debuggingForeground": "{{colors.on_primary.hex}}",

    "terminal.background": "{{colors.tinted_surface.hex}}",
    "terminal.foreground": "{{colors.fg.hex}}",
    "terminalCursor.foreground": "{{colors.cursor.hex}}",
    "terminal.ansiBlack": "{{colors.ansi_black.hex}}",
    "terminal.ansiBrightBlack": "{{colors.ansi_bright_black.hex}}",
    "terminal.ansiRed": "{{colors.red.hex}}",
    "terminal.ansiBrightRed": "{{colors.red | lighten: 0.1}}",
    "terminal.ansiGreen": "{{colors.green.hex}}",
    "terminal.ansiBrightGreen": "{{colors.green | lighten: 0.1}}",
    "terminal.ansiYellow": "{{colors.yellow.hex}}",
    "terminal.ansiBrightYellow": "{{colors.yellow | lighten: 0.1}}",
    "terminal.ansiBlue": "{{colors.blue.hex}}",
    "terminal.ansiBrightBlue": "{{colors.blue | lighten: 0.1}}",
    "terminal.ansiMagenta": "{{colors.purple.hex}}",
    "terminal.ansiBrightMagenta": "{{colors.purple | lighten: 0.1}}",
    "terminal.ansiCyan": "{{colors.cyan.hex}}",
    "terminal.ansiBrightCyan": "{{colors.cyan | lighten: 0.1}}",
    "terminal.ansiWhite": "{{colors.ansi_white.hex}}",
    "terminal.ansiBrightWhite": "{{colors.ansi_bright_white.hex}}",

    "gitDecoration.addedResourceForeground": "{{colors.green.hex}}",
    "gitDecoration.modifiedResourceForeground": "{{colors.yellow.hex}}",
    "gitDecoration.deletedResourceForeground": "{{colors.red.hex}}",
    "gitDecoration.untrackedResourceForeground": "{{colors.green.hex}}",
    "gitDecoration.ignoredResourceForeground": "{{colors.fg_subtle.hex}}",

    "editorError.foreground": "{{colors.red.hex}}",
    "editorWarning.foreground": "{{colors.yellow.hex}}",
    "editorInfo.foreground": "{{colors.blue.hex}}",
    "editorHint.foreground": "{{colors.fg_muted.hex}}",

    "scrollbarSlider.background": "{{colors.fg_subtle | alpha: 0.25}}",
    "scrollbarSlider.hoverBackground": "{{colors.fg_muted | alpha: 0.40}}",
    "scrollbarSlider.activeBackground": "{{colors.fg_muted | alpha: 0.55}}",

    "settings.headerForeground": "{{colors.fg.hex}}",
    "settings.modifiedItemIndicator": "{{colors.primary.hex}}",
    "settings.checkboxBackground": "{{colors.tinted_surface.hex}}",
    "settings.checkboxBorder": "{{colors.outline.hex}}",
    "settings.checkboxForeground": "{{colors.fg.hex}}",
    "settings.textInputBackground": "{{colors.tinted_surface.hex}}",
    "settings.textInputBorder": "{{colors.outline_variant.hex}}",
    "settings.textInputForeground": "{{colors.fg.hex}}",
    "settings.numberInputBackground": "{{colors.tinted_surface.hex}}",
    "settings.numberInputBorder": "{{colors.outline_variant.hex}}",
    "settings.numberInputForeground": "{{colors.fg.hex}}",
    "settings.dropdownBackground": "{{colors.tinted_surface.hex}}",
    "settings.dropdownBorder": "{{colors.outline_variant.hex}}",
    "settings.dropdownForeground": "{{colors.fg.hex}}",
    "settings.focusedRowBackground": "{{colors.primary | alpha: 0.08}}",
    "settings.focusedRowBorder": "{{colors.outline_variant.hex}}",
    "settings.rowHoverBackground": "{{colors.primary | alpha: 0.05}}",
    "settings.sashBorder": "{{colors.outline_variant.hex}}",

    "editorWidget.foreground": "{{colors.fg.hex}}",
    "breadcrumb.foreground": "{{colors.fg_muted.hex}}",
    "breadcrumb.focusForeground": "{{colors.fg.hex}}"
  },
  "tokenColors": [
    {
      "name": "Comment",
      "scope": ["comment", "punctuation.definition.comment"],
      "settings": { "foreground": "{{colors.comment.hex}}", "fontStyle": "italic" }
    },
    {
      "name": "String",
      "scope": ["string", "string.template"],
      "settings": { "foreground": "{{colors.green.hex}}" }
    },
    {
      "name": "String Escape & Regex",
      "scope": ["constant.character.escape", "string.regexp"],
      "settings": { "foreground": "{{colors.orange.hex}}" }
    },
    {
      "name": "Number & Constant",
      "scope": ["constant.numeric", "constant.language", "variable.other.constant"],
      "settings": { "foreground": "{{colors.purple.hex}}" }
    },
    {
      "name": "Keyword",
      "scope": ["keyword", "storage.type", "storage.modifier"],
      "settings": { "foreground": "{{colors.blue.hex}}" }
    },
    {
      "name": "Function",
      "scope": ["entity.name.function", "support.function"],
      "settings": { "foreground": "{{colors.blue.hex}}" }
    },
    {
      "name": "Type & Class",
      "scope": ["entity.name.type", "entity.name.class", "support.type", "support.class"],
      "settings": { "foreground": "{{colors.cyan.hex}}" }
    },
    {
      "name": "Variable",
      "scope": ["variable", "variable.other"],
      "settings": { "foreground": "{{colors.fg.hex}}" }
    },
    {
      "name": "Special Variable",
      "scope": ["variable.language"],
      "settings": { "foreground": "{{colors.red.hex}}", "fontStyle": "italic" }
    },
    {
      "name": "Property & Attribute",
      "scope": ["variable.other.property", "entity.other.attribute-name"],
      "settings": { "foreground": "{{colors.purple.hex}}" }
    },
    {
      "name": "Tag",
      "scope": ["entity.name.tag"],
      "settings": { "foreground": "{{colors.blue.hex}}" }
    },
    {
      "name": "Operator & Punctuation",
      "scope": ["keyword.operator", "punctuation"],
      "settings": { "foreground": "{{colors.fg_muted.hex}}" }
    },
    {
      "name": "Markup Heading",
      "scope": ["markup.heading"],
      "settings": { "foreground": "{{colors.primary.hex}}", "fontStyle": "bold" }
    }
  ]
}
