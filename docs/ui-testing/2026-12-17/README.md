# Soft Slate Dark browser checks, 17 December 2026

Both [3.7.2](../../../theme.css) and [3.7.3](../../../next-release/theme.css) completed four fixture views at desktop and mobile widths. The stylesheets differ only in their version comment. Each sheet shows 3.7.3 in reading order, with the note and editor above the menu and preferences dialog.

- [Desktop, 560 by 320 per view](desktop.webp)
- [Mobile, 370 by 320 per view](mobile.webp)

## What ran

Python Playwright drove offline Chromium 151 on Windows. A synthetic page used the locally installed Obsidian 1.15.0 base stylesheet, representative classes, fixture layout rules and the selected theme. Mobile used touch emulation and the is-mobile class. This does not establish native compatibility with Obsidian 1.15.1 or later. No vault or account was opened.

The fixture checked and cleared a task, hovered and followed a local link, tabbed to Edit, entered text and returned to reading. It opened Options, cancelled, reopened the menu, entered Preferences, switched a setting on and off and closed the dialog. The fixture supplies these actions. The theme supplies styling only.

## Computed styles

- The note background was #232831. Reading and editor bullets used #d3c9b9.
- Keyboard focus in the workspace, menu and dialog used a 2px solid #abd2ff outline. The enabled thumb resolved to #232831.
- Dialogs and the desktop menu had a 1px #66758a border. The host's more specific mobile menu rule removed that border. Focus remained visible.
- Editor inline padding measured 0px on desktop and 8px on mobile.
- Switching to light mode preserved the sampled host background variable, dialog border, editor padding and reading bullet color compared with the same fixture without the theme.

For the separate selector and metadata checks, run `python -B -m unittest discover -s tests` from the repository root. All ten checks passed across the two packages.
