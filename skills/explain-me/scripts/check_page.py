#!/usr/bin/env python3
"""Check an explain-me HTML page for facts a script can decide. Read-only."""
import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
    "param", "source", "track", "wbr",
}
SVG_LEAF_TAGS = {"use", "stop", "image", "animate", "set"}
PLACEHOLDER = re.compile(r"\{\{[^{}\n]{1,80}\}\}")
URL_REF = re.compile(r"""url\(\s*(['"]?)#(?P<target>[^)\s'"]+)\1\s*\)""", re.IGNORECASE)
URL_ANY = re.compile(r"url\(\s*['\"]?([^)'\"]+)", re.IGNORECASE)
ESCAPED_ELEMENT = re.compile(
    r"<\s*([a-z][a-z0-9-]*)\b[^>]*>[^<]*<\s*/\s*\1\s*>",
    re.IGNORECASE,
)
TEMPLATE_COMMENT_MARKERS = (
    "explain-me page shell",
    "{{PLACEHOLDER}}",
    "Omit Repository when the topic is not in a repo",
    "Basis: what the explanation rests on",
    "Orient first: 1-2 sentences naming what this is and why it matters",
)


class Node:
    __slots__ = ("tag", "attrs", "line", "parent", "children", "text")

    def __init__(self, tag, attrs, line, parent):
        self.tag = tag
        self.attrs = attrs
        self.line = line
        self.parent = parent
        self.children = []
        self.text = []

    def iter(self):
        yield self
        for child in self.children:
            yield from child.iter()

    def own_text(self):
        return "".join(self.text)

    def full_text(self):
        return "".join("".join(node.text) for node in self.iter())


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, 1, None)
        self.stack = [self.root]
        self.comments = []

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {k.lower(): "" if v is None else v for k, v in attrs},
                    self.getpos()[0], self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS and tag not in SVG_LEAF_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, {k.lower(): "" if v is None else v for k, v in attrs},
                    self.getpos()[0], self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].text.append(data)

    def handle_comment(self, data):
        self.comments.append((self.getpos()[0], data))


def parse(html):
    parser = PageParser()
    parser.feed(html)
    parser.close()
    return parser


def find_references(parser):
    findings = []
    ids = {}
    for node in parser.root.iter():
        value = node.attrs.get("id", "").strip()
        if not value:
            continue
        if value in ids:
            findings.append(("ERROR", node.line,
                             f'svg/html duplicate id "{value}" (first at line {ids[value]})'))
        else:
            ids[value] = node.line
    all_ids = set(ids)
    for node in parser.root.iter():
        for name, value in node.attrs.items():
            for match in URL_REF.finditer(value):
                target = match.group("target")
                if target not in all_ids:
                    findings.append(("ERROR", node.line,
                                     f'reference url(#{target}) in {name} names no id'))
            if name in ("href", "xlink:href"):
                value = value.strip()
                if value.startswith("#") and len(value) > 1 and value[1:] not in all_ids:
                    findings.append(("ERROR", node.line,
                                     f'anchor href="{value}" names no id'))
                if node.tag == "use" and value and not value.startswith("#"):
                    findings.append(("ERROR", node.line, f"use href external resource {value}"))
        if node.tag == "style":
            for match in URL_REF.finditer(node.own_text()):
                target = match.group("target")
                if target not in all_ids:
                    findings.append(("ERROR", node.line,
                                     f'reference url(#{target}) in style names no id'))
    return findings


def ancestors(node):
    parent = node.parent
    while parent is not None:
        yield parent
        parent = parent.parent


def find_nested_details(parser):
    findings = []
    for node in parser.root.iter():
        if node.tag == "details" and any(a.tag == "details" for a in ancestors(node)):
            findings.append(("ERROR", node.line, "nested <details>; keep folds one level deep"))
    return findings


def inside_code_or_pre(node):
    return node.tag in ("code", "pre") or any(a.tag in ("code", "pre") for a in ancestors(node))


def find_placeholders(parser):
    findings = []
    for node in parser.root.iter():
        if inside_code_or_pre(node):
            continue
        for match in PLACEHOLDER.finditer(node.own_text()):
            findings.append(("ERROR", node.line,
                             f"unfilled placeholder {match.group(0)}; replace it before saving"))
        for name, value in node.attrs.items():
            for match in PLACEHOLDER.finditer(value):
                findings.append(("ERROR", node.line,
                                 f"unfilled placeholder {match.group(0)} in {name}; replace it before saving"))
    for line, data in parser.comments:
        for match in PLACEHOLDER.finditer(data):
            findings.append(("ERROR", line,
                             f"unfilled placeholder {match.group(0)} in comment; replace it before saving"))
        compact = " ".join(data.split())
        if any(marker in compact for marker in TEMPLATE_COMMENT_MARKERS):
            findings.append(("ERROR", line,
                             "template comment remains; remove all template comments"))
    return findings


def css_external_problems(css, where):
    problems = []
    if "@import" in css.lower():
        problems.append(f"external @import in {where} is not allowed")
    for match in URL_ANY.finditer(css):
        target = match.group(1).strip()
        if not target.startswith(("#", "data:")):
            problems.append(f"external url({target}) in {where} is not allowed")
    return problems


def find_forbidden_resources(parser):
    findings = []
    for node in parser.root.iter():
        tag = node.tag
        if tag == "script":
            findings.append(("ERROR", node.line,
                             "script is not allowed; the page is self-contained with no scripts"))
            continue
        if tag in ("link", "iframe", "frame", "frameset", "object", "embed", "base"):
            findings.append(("ERROR", node.line,
                             f"external resource or embedded document <{tag}> is not allowed"))
            continue
        if tag == "meta" and node.attrs.get("http-equiv", "").lower() == "refresh":
            findings.append(("ERROR", node.line, "meta refresh is not allowed"))
        if tag == "img":
            src = node.attrs.get("src", "").strip()
            if not src.startswith("data:"):
                findings.append(("ERROR", node.line,
                                 f"external image {src or '(no src)'} is not allowed"))
        elif tag == "image":
            href = node.attrs.get("href", node.attrs.get("xlink:href", "")).strip()
            if href and not href.startswith(("data:", "#")):
                findings.append(("ERROR", node.line, f"external image href is not allowed: {href}"))
        if tag not in ("img", "meta"):
            for name in ("src", "poster", "data"):
                value = node.attrs.get(name, "").strip()
                if value:
                    findings.append(("ERROR", node.line,
                                     f"external resource in <{tag} {name}> is not allowed: {value}"))
        if node.attrs.get("srcset", "").strip():
            findings.append(("ERROR", node.line, "external resource in srcset is not allowed"))
        for name, value in node.attrs.items():
            if re.fullmatch(r"on[a-z]+", name):
                findings.append(("ERROR", node.line,
                                 f"inline event handler {name} is not allowed; the page is static with no scripts"))
            if name in ("href", "xlink:href", "src", "action", "formaction"):
                compact = re.sub(r"[\s\x00-\x1f]+", "", value).lower()
                if compact.startswith("javascript:"):
                    findings.append(("ERROR", node.line,
                                     f"javascript: URL in {name} is not allowed"))
            if name == "style":
                findings.extend(("ERROR", node.line, problem)
                                for problem in css_external_problems(value, "style"))
        if tag == "style":
            findings.extend(("ERROR", node.line, problem)
                            for problem in css_external_problems(node.own_text(), "<style>"))
    return findings


def find_escaped_markup(parser):
    findings = []
    for node in parser.root.iter():
        if inside_code_or_pre(node):
            continue
        for chunk in node.text:
            match = ESCAPED_ELEMENT.search(chunk)
            if match:
                findings.append(("ERROR", node.line,
                                 f'text holds entity-escaped markup "{match.group(0)}"; send tags, not escaped HTML'))
                break
    return findings


DEFAULT_FONT_SIZE = 12.5
USUAL_FIGURE_WIDTH = 750.0
MIN_RENDERED_TYPE = 11.0
CLASS_FONTS = {
    "label": 13.0, "label-start": 13.0, "sublabel": 11.0, "edge-label": 11.0,
    "group-label": 11.0, "tag": 11.0, "fine": 11.0, "num": 12.0, "value": 11.0,
}
CENTERED_CLASSES = {"label", "sublabel", "edge-label", "tag"}
CLASS_RULE = re.compile(r"\.([A-Za-z_][A-Za-z0-9_-]*)\s*\{([^}]*)\}")
FONT_PX = re.compile(r"font-size\s*:\s*([0-9.]+)px")


def page_class_fonts(parser):
    fonts = dict(CLASS_FONTS)
    for node in parser.root.iter():
        if node.tag != "style":
            continue
        for name, body in CLASS_RULE.findall(node.own_text()):
            match = FONT_PX.search(body)
            if match:
                fonts[name] = float(match.group(1))
    return fonts


def inline_font_size(node):
    style = node.attrs.get("style", "")
    match = FONT_PX.search(style)
    if match:
        return float(match.group(1))
    declared = node.attrs.get("font-size", "").strip()
    match = re.fullmatch(r"([0-9.]+)\s*(?:px)?", declared)
    return float(match.group(1)) if match else None


def effective_font_size(node, stop, class_fonts):
    current = node
    while current is not None:
        direct = inline_font_size(current)
        if direct is not None:
            return direct
        for name in current.attrs.get("class", "").split():
            if name in class_fonts:
                return class_fonts[name]
        if current is stop:
            break
        current = current.parent
    return DEFAULT_FONT_SIZE


def text_anchor(node):
    style = node.attrs.get("style", "")
    match = re.search(r"text-anchor\s*:\s*(start|middle|end)", style)
    if match:
        return match.group(1)
    declared = node.attrs.get("text-anchor", "").strip()
    if declared in ("start", "middle", "end"):
        return declared
    for name in node.attrs.get("class", "").split():
        if name in CENTERED_CLASSES:
            return "middle"
    return "start"


def vertically_centered(node):
    style = node.attrs.get("style", "")
    if re.search(r"dominant-baseline\s*:\s*(middle|central)", style):
        return True
    declared = node.attrs.get("dominant-baseline", "").strip()
    if declared in ("middle", "central"):
        return True
    return any(name in CENTERED_CLASSES for name in node.attrs.get("class", "").split())


def viewbox_and_scale(svg):
    values = re.split(r"[\s,]+", svg.attrs.get("viewbox", "").strip())
    if len(values) != 4:
        return None, None
    try:
        box = [float(value) for value in values]
    except ValueError:
        return None, None
    width = svg.attrs.get("width", "").strip()
    available = USUAL_FIGURE_WIDTH
    if width.endswith("%"):
        try:
            available = USUAL_FIGURE_WIDTH * float(width[:-1]) / 100
        except ValueError:
            available = USUAL_FIGURE_WIDTH
    else:
        match = re.fullmatch(r"([0-9.]+)\s*(?:px)?", width)
        if match:
            available = float(match.group(1))
    if box[2] <= 0 or box[3] <= 0:
        return box, None
    return box, min(USUAL_FIGURE_WIDTH, available) / box[2]


def inside_figure(node):
    return any(parent.tag == "figure" for parent in ancestors(node))


def find_svg_issues(parser):
    findings = []
    class_fonts = page_class_fonts(parser)
    svgs = [node for node in parser.root.iter() if node.tag == "svg"]
    if not svgs:
        findings.append(("WARNING", 1,
                         "page has no inline SVG figure; that is fine when prose or a table is clearer, otherwise add one diagram that carries a point"))
    for svg in svgs:
        raw_viewbox = svg.attrs.get("viewbox", "").strip()
        box, scale = viewbox_and_scale(svg)
        if box is None:
            message = ('svg has no viewBox; add viewBox="0 0 750 H"' if not raw_viewbox
                       else 'svg viewBox is invalid; use four numbers viewBox="0 0 750 H"')
            findings.append(("ERROR", svg.line, message))
        elif box[2] <= 0 or box[3] <= 0:
            findings.append(("ERROR", svg.line,
                             "svg viewBox width and height must be positive"))
        role = svg.attrs.get("role", "").strip()
        if role != "img":
            findings.append(("WARNING", svg.line,
                             'svg has no role="img"; add role="img" with an aria-label'))
        has_name = bool(svg.attrs.get("aria-label", "").strip()) or any(
            child.tag == "title" and child.full_text().strip()
            for child in svg.children
        )
        if not has_name:
            findings.append(("ERROR", svg.line,
                             'svg needs an accessible name: role="img" with an aria-label or a <title>'))
        if not inside_figure(svg):
            findings.append(("WARNING", svg.line,
                             "svg sits outside a <figure>; wrap it in figure.diagram with a caption"))
        if box is None or scale is None:
            continue
        min_x, min_y, box_w, box_h = box
        for node in svg.iter():
            if node is svg or node.tag not in ("text", "tspan"):
                continue
            words = " ".join(node.own_text().split())
            if not words:
                continue
            size = effective_font_size(node, svg, class_fonts)
            rendered = size * scale
            if rendered < MIN_RENDERED_TYPE - 0.001:
                findings.append(("WARNING", node.line,
                                 f"figure text would draw at {rendered:.1f} px in the usual 750px column "
                                 f"(declared {size:g} px), under 11 px; consider a drawing of at most 750 units or larger type"))
            if len(words) > 42:
                findings.append(("WARNING", node.line,
                                 f"long SVG label ({len(words)} characters); SVG text does not wrap, shorten it or split it"))
            try:
                x = float(node.attrs.get("x", "0"))
                y = float(node.attrs.get("y", "0"))
            except ValueError:
                continue
            width = size * 0.6 * len(words)
            anchor = text_anchor(node)
            if anchor == "middle":
                left = x - width / 2
            elif anchor == "end":
                left = x - width
            else:
                left = x
            if vertically_centered(node):
                top, bottom = y - size / 2, y + size / 2
            else:
                top, bottom = y - size * 0.8, y + size * 0.25
            if (left < min_x - 1 or left + width > min_x + box_w + 1
                    or top < min_y - 1 or bottom > min_y + box_h + 1):
                findings.append(("WARNING", node.line,
                                 f'SVG text "{words[:24]}" extends outside its viewBox; widen the viewBox or move the label'))
    return findings


def check(html):
    parser = parse(html)
    findings = []
    findings.extend(find_placeholders(parser))
    findings.extend(find_forbidden_resources(parser))
    findings.extend(find_references(parser))
    findings.extend(find_nested_details(parser))
    findings.extend(find_escaped_markup(parser))
    findings.extend(find_svg_issues(parser))
    findings.sort(key=lambda item: (item[1], item[0], item[2]))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check an explain-me HTML page; prints errors and warnings, writes nothing."
    )
    parser.add_argument("page", help="path to the generated HTML page")
    args = parser.parse_args(argv)
    try:
        html = Path(args.page).read_text(encoding="utf-8")
    except OSError as error:
        print(f"error: cannot read {args.page}: {error}", file=sys.stderr)
        return 2
    findings = check(html)
    errors = [finding for finding in findings if finding[0] == "ERROR"]
    warnings = [finding for finding in findings if finding[0] == "WARNING"]
    for level, line, message in findings:
        print(f"{args.page}:{line}: {level}: {message}")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
