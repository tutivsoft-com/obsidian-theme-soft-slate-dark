import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

import cssselect2
import tinycss2


ROOT = Path(__file__).resolve().parents[1]
MARKUP = """
<body class="{classes}">
  <div class="workspace-split mod-horizontal">
    <div class="workspace-leaf" />
    <div id="leaf" class="workspace-leaf" />
  </div>
  <div id="ribbon" class="workspace-ribbon" />
  <div class="workspace-leaf-content">
    <button id="workspace-focus" data-focus-visible="" />
  </div>
  <div id="enabled-toggle" class="checkbox-container is-enabled" />
  <div id="disabled-toggle" class="checkbox-container" />
  <div id="menu" class="menu">
    <button id="menu-focus" data-focus-visible="" />
  </div>
  <div id="modal" class="modal">
    <button id="modal-focus" data-focus-visible="" />
  </div>
  <div class="markdown-rendered"><span id="reading-bullet" class="list-bullet" /></div>
  <div class="markdown-source-view mod-cm6">
    <span id="editor-bullet" class="list-bullet" />
    <div class="cm-contentContainer"><div id="editor" class="cm-content" /></div>
  </div>
</body>
"""


class SoftSlateDarkTests(unittest.TestCase):
    source_root = ROOT / "next-release"

    def setUp(self):
        self.stylesheet = (self.source_root / "theme.css").read_text(encoding="utf-8")
        self.matcher = cssselect2.Matcher()
        rules = tinycss2.parse_stylesheet(self.stylesheet, skip_comments=True, skip_whitespace=True)
        for rule in rules:
            self.assertEqual(rule.type, "qualified-rule")
            declarations = {}
            for declaration in tinycss2.parse_declaration_list(
                rule.content, skip_comments=True, skip_whitespace=True
            ):
                self.assertEqual(declaration.type, "declaration")
                declarations[declaration.name] = tinycss2.serialize(declaration.value).strip()
            # The selector engine has no keyboard state. Model that state in the fixture.
            selector = tinycss2.serialize(rule.prelude).replace(":focus-visible", "[data-focus-visible]")
            for compiled_selector in cssselect2.compile_selector_list(selector):
                self.matcher.add_selector(compiled_selector, declarations)

    def styles_for(self, classes):
        root = ElementTree.fromstring(MARKUP.format(classes=classes))
        elements = cssselect2.ElementWrapper.from_html_root(root)
        styles = {}
        for element in elements.iter_subtree():
            for _, _, pseudo_element, declarations in self.matcher.match(element):
                styles.setdefault((element.id, pseudo_element), {}).update(declarations)
        return styles

    def test_light_mode_uses_host_styles_on_desktop_and_mobile(self):
        for classes in ("theme-light", "theme-light is-mobile"):
            with self.subTest(classes=classes):
                self.assertEqual(self.styles_for(classes), {})

    def test_dark_mode_keeps_palette_borders_keyboard_focus_and_bullets(self):
        styles = self.styles_for("theme-dark")
        self.assertIn("--background-primary", styles[(None, None)])
        for element in ("leaf", "ribbon", "menu", "modal"):
            with self.subTest(element=element):
                self.assertTrue({"border", "border-color"} & styles[(element, None)].keys())
        for element in ("workspace-focus", "menu-focus", "modal-focus"):
            with self.subTest(element=element):
                self.assertEqual(styles[(element, None)]["outline"], "2px solid var(--text-accent)")
        for element in ("reading-bullet", "editor-bullet"):
            with self.subTest(element=element):
                self.assertEqual(styles[(element, "after")]["background-color"], "var(--text-muted)")

    def test_icon_contrast_on_workspace_and_sidebar(self):
        palette = self.styles_for("theme-dark")[(None, None)]

        def luminance(token):
            color = palette[token]
            self.assertRegex(color, r"^#[0-9a-fA-F]{6}$")
            channels = [component / 255 for component in bytes.fromhex(color[1:])]
            linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return sum(weight * channel for weight, channel in zip((0.2126, 0.7152, 0.0722), linear))

        icon = luminance("--icon-color")
        for background in ("--background-primary", "--background-secondary"):
            with self.subTest(background=background):
                low, high = sorted((icon, luminance(background)))
                self.assertGreaterEqual((high + 0.05) / (low + 0.05), 3.0)

    def test_enabled_switch_uses_the_accent_foreground(self):
        styles = self.styles_for("theme-dark")
        self.assertEqual(styles[("enabled-toggle", None)]["--toggle-thumb-color"], "var(--text-on-accent)")
        self.assertNotIn(("disabled-toggle", None), styles)

    def test_editor_padding_applies_on_mobile_only(self):
        self.assertNotIn("padding-inline", self.styles_for("theme-dark").get(("editor", None), {}))
        mobile_styles = self.styles_for("theme-dark is-mobile")
        self.assertEqual(mobile_styles[("editor", None)]["padding-inline"], "8px")

    def test_source_version_matches_manifest(self):
        manifest = json.loads((self.source_root / "manifest.json").read_text(encoding="utf-8"))
        version = manifest["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn(f"Soft Slate Dark {version}.", self.stylesheet)
        self.assertIn(f"Source version {version}.", (ROOT / "README.md").read_text(encoding="utf-8"))


class PublishedThemeTests(SoftSlateDarkTests):
    source_root = ROOT


if __name__ == "__main__":
    unittest.main()
