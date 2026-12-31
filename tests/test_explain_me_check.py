import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/explain-me/scripts/check_page.py"
PYTHON = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]


VALID_PAGE = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Walkthrough</title></head>
<body>
<main>
<h1>How a retry works</h1>
<figure class="diagram">
<svg viewBox="0 0 750 120" role="img" aria-label="A retry loops back">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="box" x="20" y="40" width="160" height="40" rx="8"/>
  <text class="label" x="100" y="60">Request</text>
  <path class="edge" d="M180 60 L260 60" marker-end="url(#arr-1)"/>
</svg>
<figcaption>The request retries once.</figcaption>
</figure>
<details><summary>Deeper trace</summary><p>One extra attempt.</p></details>
</main>
</body>
</html>
"""


class ExplainMeCheckTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch, prefix="explain me check ")
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)

    def write(self, html, name="page.html"):
        page = self.base / name
        page.write_text(html, encoding="utf-8")
        return page

    def run_check(self, page):
        return subprocess.run(
            [*PYTHON, str(SCRIPT), str(page)],
            cwd=str(self.base),
            capture_output=True,
            encoding="utf-8",
        )

    def test_help(self):
        result = subprocess.run(
            [*PYTHON, str(SCRIPT), "--help"],
            cwd=str(self.base),
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage", result.stdout.lower())

    def test_valid_page_passes(self):
        result = self.run_check(self.write(VALID_PAGE))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_placeholder_and_template_comment_fail(self):
        page = self.write(VALID_PAGE.replace(
            "<h1>How a retry works</h1>",
            "<h1>{{TITLE}}</h1><!-- Shared HTML page shell -->",
        ))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1)
        self.assertIn("placeholder", result.stdout)
        self.assertIn("template comment", result.stdout)

    def test_comment_placeholder_fails(self):
        page = self.write(VALID_PAGE.replace("</main>", "<!-- {{META}} --></main>"))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("{{META}}", result.stdout)
        self.assertIn("placeholder", result.stdout)

    def test_attribute_placeholder_fails(self):
        page = self.write(VALID_PAGE.replace(
            'aria-label="A retry loops back"',
            'aria-label="{{TITLE}}"',
        ))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("placeholder", result.stdout)

    def test_shell_body_template_comments_fail(self):
        shell = (ROOT / "skills/explain-me/references/shell.html").read_text(encoding="utf-8")
        html = re.sub(r"<!--.*?-->", "", shell, count=1, flags=re.S)
        html = re.sub(r"\{\{[^{}\n]+\}\}", "Example", html)
        result = self.run_check(self.write(html))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout.count("ERROR: template comment remains"), shell.count("<!--") - 1, result.stdout)

    def test_benign_comment_passes(self):
        page = self.write(VALID_PAGE.replace("</main>", "<!-- reader note --></main>"))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_shell_without_template_comments_passes(self):
        shell = (ROOT / "skills/explain-me/references/shell.html").read_text(encoding="utf-8")
        html = re.sub(r"<!--.*?-->", "", shell, flags=re.S)
        figure = re.search(r'<figure class="diagram">.*?</figure>', VALID_PAGE, re.S).group(0)
        html = re.sub(
            r"\{\{([^{}\n]+)\}\}",
            lambda match: figure if match.group(1) == "CONTENT" else "Example",
            html,
        )
        result = self.run_check(self.write(html))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_shared_shell_filled_passes_for_each_theme(self):
        shell = (ROOT / "skills/explain-me/references/shell.html").read_text(encoding="utf-8")
        figure = re.search(r'<figure class="diagram">.*?</figure>', VALID_PAGE, re.S).group(0)
        html = re.sub(r"<!--.*?-->", "", shell, flags=re.S)
        html = html.replace("{{TITLE}}", "Example")
        html = html.replace("{{META}}", '<div class="meta"><span><strong>Date:</strong> 2026-12-31</span></div>')
        html = html.replace("{{CONTENT}}", figure)
        themes = {
            "zenburn": html,
            "polar": html.replace('<html lang="en">', '<html lang="en" data-theme="polar">'),
            "paper": html.replace('<html lang="en">', '<html lang="en" data-theme="paper">'),
        }
        for theme, page in themes.items():
            with self.subTest(theme=theme):
                result = self.run_check(self.write(page, f"{theme}.html"))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("0 errors, 0 warnings", result.stdout)

    def test_duplicate_id_fails(self):
        page = self.write(VALID_PAGE.replace("</defs>", '<rect id="dup" width="1" height="1"/><rect id="dup" width="1" height="1"/></defs>'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate id", result.stdout.lower())

    def test_unresolved_marker_reference_fails(self):
        page = self.write(VALID_PAGE.replace('marker-end="url(#arr-1)"', 'marker-end="url(#arr-9)"'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1)
        self.assertIn("arr-9", result.stdout)

    def test_quoted_url_fragment_must_resolve(self):
        cases = {
            "attribute": (
                VALID_PAGE.replace(
                    'marker-end="url(#arr-1)"',
                    "marker-end=\"url('#missing-marker')\"",
                ),
                "missing-marker",
            ),
            "style attribute": (
                VALID_PAGE.replace(
                    "</main>",
                    "<div style=\"fill:url('#missing-style')\"></div></main>",
                ),
                "missing-style",
            ),
            "style element": (
                VALID_PAGE.replace(
                    "<head>",
                    '<head><style>.missing { fill: url("#missing-sheet"); }</style>',
                ),
                "missing-sheet",
            ),
        }
        for name, (html, fragment) in cases.items():
            with self.subTest(case=name):
                page = self.write(html)
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(fragment, result.stdout)

    def test_quoted_url_fragment_resolves(self):
        page = self.write(VALID_PAGE.replace(
            'marker-end="url(#arr-1)"',
            "marker-end=\"url('#arr-1')\"",
        ))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_internal_anchor_must_resolve(self):
        page = self.write(VALID_PAGE.replace("</main>", '<a href="#missing">jump</a></main>'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing", result.stdout)

    def test_nested_details_fails(self):
        nested = '<details><summary>Outer</summary><details><summary>Inner</summary><p>x</p></details></details>'
        page = self.write(VALID_PAGE.replace("</figcaption>\n</figure>", "</figcaption>\n</figure>" + nested))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1)
        self.assertIn("nested <details>", result.stdout)

    def test_script_and_external_resources_fail(self):
        cases = {
            '<script>alert(1)</script>': "script",
            '<img src="https://example.com/pic.png" alt="x">': "external",
            '<link rel="stylesheet" href="style.css">': "external",
            '<iframe src="https://example.com"></iframe>': "external",
            '<div style="background:url(https://example.com/a.png)"></div>': "external",
        }
        for addition, word in cases.items():
            with self.subTest(addition=addition):
                page = self.write(VALID_PAGE.replace("</main>", addition + "</main>"))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(word, result.stdout.lower())

    def test_inline_handlers_and_javascript_urls_fail(self):
        cases = {
            '<div onclick="alert(1)">x</div>': "event handler",
            '<svg viewBox="0 0 10 10" onload="alert(1)"></svg>': "event handler",
            '<a href="javascript:alert(1)">x</a>': "javascript:",
            '<form action="javascript:alert(1)"></form>': "javascript:",
        }
        for addition, word in cases.items():
            with self.subTest(addition=addition):
                page = self.write(VALID_PAGE.replace("</main>", addition + "</main>"))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(word, result.stdout.lower())

    def test_svg_needs_viewbox_and_accessible_name(self):
        cases = (
            ('<svg viewBox="0 0 750 120" role="img" aria-label="A retry loops back">', "<svg>", "viewbox"),
            ('<figure class="diagram">\n<svg viewBox="0 0 750 120" role="img" aria-label="A retry loops back">',
             '<figure class="diagram">\n<svg viewBox="0 0 750 120">', "aria-label"),
        )
        for old, new, word in cases:
            with self.subTest(word=word):
                page = self.write(VALID_PAGE.replace(old, new))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(word, result.stdout.lower())

    def test_svg_title_counts_as_accessible_name(self):
        text = VALID_PAGE.replace('role="img" aria-label="A retry loops back"', 'role="img"')
        text = text.replace('<rect class="box"', '<title>A retry loops back</title><rect class="box"')
        result = self.run_check(self.write(text))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_part_title_does_not_name_svg(self):
        text = VALID_PAGE.replace('role="img" aria-label="A retry loops back"', 'role="img"')
        text = text.replace(
            '<rect class="box" x="20" y="40" width="160" height="40" rx="8"/>',
            '<rect class="box" x="20" y="40" width="160" height="40" rx="8"><title>Request box</title></rect>',
        )
        result = self.run_check(self.write(text))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("accessible name", result.stdout)

    def test_non_positive_viewbox_fails(self):
        for viewbox in ("0 0 0 120", "0 0 750 -1"):
            with self.subTest(viewbox=viewbox):
                page = self.write(VALID_PAGE.replace('viewBox="0 0 750 120"', f'viewBox="{viewbox}"'))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("positive", result.stdout)

    def test_uppercase_url_fragment_must_resolve(self):
        page = self.write(VALID_PAGE.replace('marker-end="url(#arr-1)"', 'marker-end="URL(#missing)"'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("missing", result.stdout)

    def test_small_scaled_text_warns(self):
        page = self.write(VALID_PAGE.replace(
            '<svg viewBox="0 0 750 120" role="img" aria-label="A retry loops back">',
            '<svg viewBox="0 0 1000 160" role="img" aria-label="A retry loops back">',
        ).replace('<rect class="box" x="20" y="40" width="160" height="40" rx="8"/>',
                  '<rect class="box" x="20" y="40" width="160" height="40" rx="8"/>'
                  '<text x="20" y="20" font-size="12">tiny</text>'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("WARNING", result.stdout)
        self.assertIn("under 11", result.stdout)

    def test_class_and_style_font_sizes_are_read(self):
        sized = VALID_PAGE.replace(
            "<head>", "<head><style>.fine { font-size: 11px; } .micro { font-size: 9px; }</style>"
        ).replace(
            '<text class="label" x="100" y="60">Request</text>',
            '<text class="fine" x="100" y="20">ok</text><text class="micro" x="100" y="100">bad</text>',
        ).replace('viewBox="0 0 750 120"', 'viewBox="0 0 750 160"')
        result = self.run_check(self.write(sized))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("WARNING", result.stdout)
        self.assertIn("under 11", result.stdout)
        self.assertIn("9.0 px", result.stdout)

    def test_placeholder_in_code_and_pre_passes(self):
        additions = {
            "code": "<p><code>{{ variable }}</code></p>",
            "pre": "<pre>{{ row.value }}</pre>",
        }
        for name, addition in additions.items():
            with self.subTest(tag=name):
                page = self.write(VALID_PAGE.replace("</main>", addition + "</main>"))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_comma_separated_viewbox_passes(self):
        page = self.write(VALID_PAGE.replace('viewBox="0 0 750 120"', 'viewBox="0,0,750,120"'))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_uppercase_css_import_and_url_fail(self):
        for css in ("@IMPORT url(https://example.com/x.css);",
                    "div { background: URL(https://example.com/a.png); }"):
            with self.subTest(css=css):
                page = self.write(VALID_PAGE.replace("<head>", f"<head><style>{css}</style>"))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("external", result.stdout.lower())

    def test_missing_file_exits_2(self):
        result = self.run_check(self.base / "missing.html")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_escaped_markup_fails(self):
        page = self.write(VALID_PAGE.replace("<p>One extra attempt.</p>", "<p>&lt;div&gt;One extra attempt.&lt;/div&gt;</p>"))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("escaped", result.stdout)

    def test_escaped_markup_in_code_and_pre_passes(self):
        additions = {
            "code": "<p><code>&lt;details&gt;opens a fold&lt;/details&gt;</code></p>",
            "pre": "<pre>&lt;details&gt;opens a fold&lt;/details&gt;</pre>",
        }
        for name, addition in additions.items():
            with self.subTest(tag=name):
                page = self.write(VALID_PAGE.replace("</main>", addition + "</main>"))
                result = self.run_check(page)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_prose_tag_mention_and_data_image_pass(self):
        page = self.write(VALID_PAGE.replace(
            "<p>One extra attempt.</p>",
            '<p>It returns <code>&lt;script&gt;</code> tags unescaped.</p>'
            '<img src="data:image/png;base64,iVBORw0KGgo=" alt="tiny">'
        ))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_marker_inside_details_resolves(self):
        html = VALID_PAGE.replace(
            "</main>",
            '<details><summary>Second</summary><svg viewBox="0 0 200 80" role="img" aria-label="Second">'
            '<path class="edge" d="M10 40 L100 40" marker-end="url(#arr-1)"/></svg></details></main>',
        )
        result = self.run_check(self.write(html))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_warnings_do_not_fail(self):
        long = "x" * 60
        page = self.write(VALID_PAGE.replace(
            '<text class="label" x="100" y="60">Request</text>',
            f'<text class="label" x="100" y="60">{long}</text>',
        ).replace("</main>", "<p>No figure here.</p></main>"))
        result = self.run_check(page)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("WARNING", result.stdout)
        self.assertIn("0 errors", result.stdout)

    def test_page_without_svg_warns_gently(self):
        html = "<!DOCTYPE html><html><head><title>x</title></head><body><main><p>text</p></main></body></html>"
        result = self.run_check(self.write(html))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("no inline SVG", result.stdout)
        self.assertIn("fine when prose or a table is clearer", result.stdout)

    def test_svg_outside_figure_warns(self):
        text = VALID_PAGE.replace('<figure class="diagram">\n', "").replace("</figure>\n", "")
        result = self.run_check(self.write(text))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("figure", result.stdout)

    def test_diagram_skeletons_are_clean(self):
        reference = ROOT / "skills/explain-me/references/diagrams.md"
        skeletons = re.findall(r"<svg\b.*?</svg>", reference.read_text(encoding="utf-8"), re.S)
        self.assertGreaterEqual(len(skeletons), 8)
        for index, svg in enumerate(skeletons, 1):
            with self.subTest(skeleton=index):
                page = (
                    "<!DOCTYPE html><html><head><title>x</title></head><body><main>"
                    f'<figure class="diagram">{svg}<figcaption>Skeleton</figcaption></figure>'
                    "</main></body></html>"
                )
                result = self.run_check(self.write(page))
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertIn("0 errors, 0 warnings", result.stdout)


if __name__ == "__main__":
    unittest.main()
