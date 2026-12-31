# HTML report format

Write one self-contained HTML page: inline CSS and inline SVG only. Keep this CSP meta tag and add no scripts, CDN links, external fonts or images. Use subtle colored full borders; no colored left-border accents.

```html
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
```

## Scaffold

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Architecture review: {{repo name}}</title>
<style>
  :root { --bg: #fbfbfa; --fg: #1f2328; --muted: #59636e; --line: #d8dee4; --card: #fff; --code: #f3f4f6; --ok: #1a7f37; --warn: #9a6700; --warn-line: rgba(154, 103, 0, 0.45); --bad: #cf222e; --info: #0969da; }
  @media (prefers-color-scheme: dark) { :root { --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1; --line: #30363d; --card: #151b23; --code: #1f2630; --ok: #3fb950; --warn: #d29922; --warn-line: rgba(210, 153, 34, 0.45); --bad: #f85149; --info: #4493f8; } }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }
  main { max-width: 58rem; margin: 0 auto; padding: 2.25rem 1.5rem 4rem; }
  h1 { font-size: 1.5rem; margin: 0 0 .35rem; } h2 { font-size: 1.15rem; margin: 2rem 0 .75rem; } h3 { font-size: 1rem; margin: 0 0 .5rem; }
  .meta, .files { color: var(--muted); font-size: .875rem; } code { font: .85em ui-monospace, Menlo, monospace; background: var(--code); padding: .1em .35em; border-radius: 4px; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1rem 1.2rem; margin: .9rem 0; }
  .split { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; } @media (max-width: 44rem) { .split { grid-template-columns: 1fr; } }
  .badge { display: inline-block; font-size: .75rem; font-weight: 600; padding: .1rem .5rem; border-radius: 999px; margin-right: .35rem; }
  .strong { color: var(--ok); } .explore { color: var(--warn); } .speculative { color: var(--muted); }
  .callout { border: 1px solid var(--warn-line); border-radius: 8px; padding: .5rem .75rem; margin: .75rem 0; background: var(--card); }
  .diagram { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: .6rem; }
  .diagram svg { display: block; width: 100%; height: auto; }
  svg .box { fill: var(--bg); stroke: var(--line); stroke-width: 1.5; }
  svg .deep { fill: #1e293b; stroke: #0f172a; } svg .label { fill: var(--fg); font-size: 12px; text-anchor: middle; } svg .deep + .label, svg .label.on-deep { fill: #fff; }
  svg .seam { stroke: var(--muted); stroke-dasharray: 5 5; } svg .leak { stroke: var(--bad); stroke-width: 2; } svg .edge { stroke: var(--muted); stroke-width: 1.5; }
</style>
</head>
<body>
<main>
  <header>
    <h1>Architecture review: {{repo name}}</h1>
    <p class="meta">{{date}} · solid box = module · dashed line = seam · red arrow = leakage · dark box = deep module</p>
  </header>
  <section id="candidates"><!-- one article.card per candidate --></section>
  <section id="top-recommendation"><!-- one larger card --></section>
</main>
</body>
</html>
```

## Candidate card

Each candidate is one `<article class="card" id="candidate-N">`:

- **Title**: short, names the deepening, for example "Collapse the Order intake pipeline".
- **Badges**: `Strong`, `Worth exploring` or `Speculative`, plus the dependency category when useful (`in-process`, `local-substitutable`, `ports & adapters`, `mock`).
- **Files**: short monospaced list.
- **Before / after diagrams**: side by side in `.split`, each in a `.diagram` with one inline SVG. Keep each SVG around 320px tall; use short 2-5 word labels.
- **Problem**: one sentence.
- **Solution**: one sentence.
- **Wins**: up to three short bullets in locality, leverage and test terms, for example "Tests hit one interface", "Pricing stops leaking".
- **ADR callout**: only when the candidate contradicts an ADR and is worth reopening.

End with one **Top recommendation** card: candidate name, one sentence why, and an anchor link to its card.

## Diagram patterns

Use inline SVG with a viewBox; give every marker and other `<defs>` element a unique id such as `arr-1`.

- **Graph**: boxes connected by edges; show before/after call flow or dependency leakage. Red `.leak` arrows for leaks; dashed `.seam` lines for seams.
- **Cross-section**: stacked horizontal bands showing thin layers before and one thick consolidated module after.
- **Mass diagram**: interface surface area as a short rectangle and implementation as a tall one; before is shallow, after is deep.
- **Call-graph collapse**: nested call boxes before; one deep module after with internal calls faded or listed inside.

No paragraphs of explanation. If a diagram needs a paragraph to be understood, redraw it.

## Tone and terms

Plain English, concise, with terms from `codebase-design`: module, interface, implementation, depth, deep, shallow, seam, adapter, leverage, locality. Never substitute component, service, unit for module; API or signature for interface; boundary for seam; layer or wrapper for module when you mean module.

Write wins in those terms, for example "locality: bugs concentrate in one module", "leverage: one interface, N call sites", "interface shrinks; implementation absorbs the wrappers". Avoid "cleaner code" and "easier to maintain".
