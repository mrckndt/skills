# Diagram skeletons for explain-me

Use this reference when drawing a containment map, sequence view, flow chart, swimlane, state machine, dependency chart, tradeoff plane, quantity chart or change figure. Pick the figure that matches what the reader has to see, then adapt the skeleton. No figure shape is prescribed: draw whatever the explanation calls for. Sections 1-9 below are common shapes and token examples, not a required set; combine or invent shapes when the content needs it, and sections 10-11 add other shapes and page pieces.

Every full-width drawing uses `viewBox="0 0 750 H"` with `width="100%"` inside `<figure class="diagram">`, `role="img"` and an `aria-label` that says what it shows. A smaller drawing takes its pixel width. A figure carries its own names and numbers, with the deciding one at display size; add a `<figcaption>` only when it says something the drawing does not, never to repeat labels, and give a part its own `<title>` when hovering it should name what it is.

Keep one `--accent` accent per figure on the focal element; a figure with nothing current or lit carries no accent at all. `--ok` marks a good outcome (green in Zenburn, cyan in Polar), `--warn` (orange) and `--danger` (red) mark real state only; `--manual` (violet) marks a step only a person can do. For custom marks: `--fg-1` is the label that matters, `--fg-2` ordinary marks, `--fg-3` secondary text and quiet arrows; `--bg-3` is the code and hover surface; `--line-2` visible borders. Labels are 2-5 words and sit in text elements, never as paths. SVG text does not wrap: shorten a label to its column, cut it with an ellipsis, or split it across two `<text>` lines.

Use solid strokes for owned, verified paths. Dashed strokes mean something other than a verified path: external systems and boundary frames, lifelines (`.edge-dashed`) and waits, retry or return edges (`.edge-back`) and inferred edges (`.edge-dashed`, always labeled `inferred`). Add a `.key` whenever a dashed mark could be misread.

Each figure that draws arrows brings its own `<defs>` with a **document-wide unique** marker id (`arr-1`, `arr-2`, ...; never reuse an id across figures, even inside closed `<details>`). Edge labels sit on an `<rect class="edge-chip">` so they stay legible over lines. Never place a label on a box or another label; leave a gap between columns wide enough for the longest label that crosses it (about 6 units per character plus 20).

`scripts/check_page.py` errors on broken or duplicate ids and missing `viewBox` or accessible names; it warns about sub-11px scaled text and long or out-of-bounds labels. Fix its errors before saving.

## 1. Containment and boundary map

Use for structure, ownership and trust boundaries: internal parts inside a dashed boundary frame, external systems as unfilled dashed boxes, links pointing from user to used with what the call does.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 220" role="img" aria-label="Orders sits inside the service boundary and calls Payments outside it">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="group" x="12" y="24" width="468" height="168" rx="10"/>
  <text class="group-label" x="26" y="44">Checkout service</text>
  <rect class="box" x="24" y="84" width="130" height="44" rx="8"/>
  <text class="label" x="89" y="100">API</text>
  <text class="sublabel" x="89" y="115">Node process</text>
  <rect class="box box-info" x="284" y="84" width="160" height="44" rx="8"/>
  <text class="label" x="364" y="100">Orders</text>
  <text class="sublabel" x="364" y="115">owns the order state</text>
  <rect class="box box-ext" x="580" y="84" width="140" height="44" rx="8"/>
  <text class="label" x="650" y="100">Payments</text>
  <text class="sublabel" x="650" y="115">not ours</text>
  <path class="edge" d="M154 106 H284" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="174" y="96" width="90" height="18" rx="3"/>
  <text class="edge-label" x="219" y="106">creates order</text>
  <path class="edge" d="M444 106 H580" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="473" y="96" width="78" height="18" rx="3"/>
  <text class="edge-label" x="512" y="106">charges card</text>
  <text class="fine" x="26" y="176">Solid: owned. Dashed: external.</text>
</svg>
<figcaption>Orders sits inside the service boundary and is the only part that calls Payments.</figcaption>
</figure>
```

Use `.box-ext` for anything outside the project or team, `.group` plus `.group-label` for real boundaries (runtime, trust zone, repository), and a stacked offset `<rect class="box" ...>` behind a box only when it opens into a sub-map. Do not wrap every box in its own dashed group.

## 2. Sequence view

Use when multiple actors or services exchange messages in order. One lifeline per actor in stable left-to-right order; messages run top-down and are numbered or labeled in order. Height is order, not duration. Split the normal and the failing path into two focused figures or wrap a branch in a dashed `alt` frame.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 300" role="img" aria-label="Browser posts a refund to API, which charges Payments and returns 202 unless the charge fails">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="box" x="30" y="14" width="120" height="32" rx="6"/>
  <text class="label" x="90" y="31">Browser</text>
  <rect class="box" x="270" y="14" width="120" height="32" rx="6"/>
  <text class="label" x="330" y="31">API</text>
  <rect class="box box-ext" x="550" y="14" width="130" height="32" rx="6"/>
  <text class="label" x="615" y="31">Payments</text>
  <line class="edge edge-dashed" x1="90" y1="46" x2="90" y2="286"/>
  <line class="edge edge-dashed" x1="330" y1="46" x2="330" y2="286"/>
  <line class="edge edge-dashed" x1="615" y1="46" x2="615" y2="286"/>
  <line class="edge" x1="90" y1="82" x2="330" y2="82" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="166" y="72" width="88" height="18" rx="3"/>
  <text class="edge-label" x="210" y="82">POST /refunds</text>
  <line class="edge" x1="330" y1="132" x2="615" y2="132" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="430" y="122" width="84" height="18" rx="3"/>
  <text class="edge-label" x="472" y="132">charge card</text>
  <line class="edge edge-back" x1="330" y1="174" x2="90" y2="174" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="166" y="164" width="88" height="18" rx="3"/>
  <text class="edge-label" x="210" y="174">202 accepted</text>
  <rect class="group" x="270" y="198" width="430" height="82" rx="6"/>
  <text class="fine" x="282" y="215">alt charge fails</text>
  <line class="edge edge-back" x1="615" y1="246" x2="336" y2="246" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="430" y="236" width="84" height="18" rx="3"/>
  <text class="edge-label" x="472" y="246">402 declined</text>
</svg>
<figcaption>API charges the card before it returns 202; Payments returns 402 to API when the charge is declined. Order is shown, not duration.</figcaption>
</figure>
```

Use `--ok`/`--danger` on the endpoint or message only when the sequence itself is a success or failure path. Do not add a second y-axis meaning "time"; state in the caption that order is shown, not duration.

## 3. Flow chart

Use for branching decision logic inside one process. One flow direction, every branch edge labeled with its condition (`hit`, `miss`, `2xx`, `timeout`), not an unlabeled fork. Route retries and feedback with `.edge-back` below or above the boxes, never back through them.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 240" role="img" aria-label="A request checks the cache; a hit serves the cache, a miss loads the record, and both return 200">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="box" x="310" y="14" width="130" height="36" rx="18"/>
  <text class="label" x="375" y="32">Request</text>
  <path class="edge" d="M375 50 V76" marker-end="url(#arr-1)"/>
  <polygon class="box box-info" points="305,106 375,76 445,106 375,136"/>
  <text class="label" x="375" y="106">Cached?</text>
  <path class="edge" d="M305 106 H190" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="228" y="96" width="34" height="18" rx="3"/>
  <text class="edge-label" x="245" y="106">hit</text>
  <path class="edge" d="M445 106 H560" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="494" y="96" width="34" height="18" rx="3"/>
  <text class="edge-label" x="511" y="106">miss</text>
  <rect class="box box-ok" x="40" y="88" width="150" height="40" rx="8"/>
  <text class="label" x="115" y="108">Serve cache</text>
  <rect class="box" x="560" y="88" width="150" height="40" rx="8"/>
  <text class="label" x="635" y="108">Load record</text>
  <path class="edge" d="M115 128 V180" marker-end="url(#arr-1)"/>
  <path class="edge" d="M635 128 V180" marker-end="url(#arr-1)"/>
  <rect class="box" x="40" y="180" width="150" height="32" rx="8"/>
  <text class="label" x="115" y="196">Return 200</text>
  <rect class="box" x="560" y="180" width="150" height="32" rx="8"/>
  <text class="label" x="635" y="196">Return 200</text>
</svg>
<figcaption>A cache hit skips the database; a miss reads the record before returning.</figcaption>
</figure>
```

For a retry or feedback loop, draw a dashed `.edge-back` routed below the main rows from the retry step back to the repeated step and label its condition:

```html
<path class="edge-back" d="M470 210 H540 V150 H430" marker-end="url(#arr-1)"/>
```

Keep one concept per flow: the happy path and the error branch, or one decision tree. Cap the figure at about 12 nodes; above that split it or explain the branch in a table.

## 4. Swimlane and fork/join

Use when work crosses owners or runs in parallel. Lanes show who acts; vertical `fork-join` bars split and rejoin parallel paths. Never imply parallel work is a serial chain.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 250" role="img" aria-label="You approve the release; Backend builds the API while Frontend builds the UI; both join before shipping">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="lane" x="10" y="10" width="730" height="68" rx="6"/>
  <rect class="lane" x="10" y="88" width="730" height="68" rx="6"/>
  <rect class="lane" x="10" y="166" width="730" height="68" rx="6"/>
  <text class="group-label" x="22" y="28">You</text>
  <text class="group-label" x="22" y="106">Backend</text>
  <text class="group-label" x="22" y="184">Frontend</text>
  <rect class="box" x="120" y="30" width="150" height="36" rx="8"/>
  <text class="label" x="195" y="48">Approve plan</text>
  <path class="edge" d="M270 48 H320" marker-end="url(#arr-1)"/>
  <rect class="fork-join" x="320" y="28" width="5" height="170"/>
  <path class="edge" d="M325 118 H380" marker-end="url(#arr-1)"/>
  <path class="edge" d="M325 192 H380" marker-end="url(#arr-1)"/>
  <rect class="box" x="380" y="100" width="170" height="36" rx="8"/>
  <text class="label" x="465" y="118">Build API</text>
  <rect class="box" x="380" y="174" width="170" height="36" rx="8"/>
  <text class="label" x="465" y="192">Build UI</text>
  <path class="edge" d="M550 118 H600" marker-end="url(#arr-1)"/>
  <path class="edge" d="M550 192 H600" marker-end="url(#arr-1)"/>
  <rect class="fork-join" x="600" y="28" width="5" height="170"/>
  <path class="edge" d="M605 48 H650" marker-end="url(#arr-1)"/>
  <rect class="box box-info" x="650" y="30" width="80" height="36" rx="18"/>
  <text class="label" x="690" y="48">Ship</text>
</svg>
<figcaption>Backend and Frontend build in parallel after your approval; both join before shipping.</figcaption>
</figure>
```

Only add lanes for actors that actually act. Do not create a lane for a passive store or document.

## 5. State machine

Use for the lifecycle of one thing a person would talk about (order, task, session). Name states in the project's words, first state first; mark the initial state with `.state-start` and terminal states with an inner `.state-end` outline. Label each transition `trigger / condition`; skip two-state booleans.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 220" role="img" aria-label="An order moves from placed to paid when the charge clears, then to shipped when the label is printed, or the shopper cancels it to refunded">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <rect class="box state-start" x="30" y="80" width="120" height="42" rx="21"/>
  <text class="label" x="90" y="101">Placed</text>
  <rect class="box" x="280" y="80" width="100" height="42" rx="21"/>
  <text class="label" x="330" y="101">Paid</text>
  <rect class="box" x="520" y="80" width="130" height="42" rx="21"/>
  <rect class="state-end" x="523" y="83" width="124" height="36" rx="18"/>
  <text class="label" x="585" y="101">Shipped</text>
  <rect class="box" x="315" y="158" width="130" height="42" rx="21"/>
  <rect class="state-end" x="318" y="161" width="124" height="36" rx="18"/>
  <text class="label" x="380" y="179">Refunded</text>
  <path class="edge" d="M150 101 H280" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="164" y="91" width="102" height="18" rx="3"/>
  <text class="edge-label" x="215" y="101">charge clears</text>
  <path class="edge" d="M380 101 H520" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="404" y="91" width="92" height="18" rx="3"/>
  <text class="edge-label" x="450" y="101">label printed</text>
  <path class="edge edge-back" d="M330 122 V158" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="302" y="132" width="56" height="18" rx="3"/>
  <text class="edge-label" x="330" y="142">cancel</text>
</svg>
<figcaption>An order starts at Placed and ends at Shipped or Refunded; only Paid can move on.</figcaption>
</figure>
```

If one component makes a transition and it is not obvious, add a small fine-print note beside the edge or put the actor in the transition label (`API / charge clears`) rather than inventing a new shape.

## 6. Dependency and plan chart

Use when the order and waits of parts matter: one row per part, its start condition in words, a bar for when it can run, dashed `.edge-back` connectors from a prerequisite's end to a dependent's start, and parallel parts sharing the same x position. State in the caption that bar lengths show order, not duration. Mark steps only a person can do with `.plan-bar-manual`.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 220" role="img" aria-label="Part 1 starts on approval; part 2 starts after part 1 merges; the step only you can do, 3, follows part 2">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <text class="label-start" x="16" y="44">1  Draft the schema</text>
  <text class="fine" x="16" y="62">Starts when you approve</text>
  <rect class="plan-bar" x="270" y="36" width="110" height="16" rx="8"/>
  <text class="label-start" x="16" y="104">2  Build the reader</text>
  <text class="fine" x="16" y="122">Starts after part 1 merges</text>
  <rect class="plan-bar" x="450" y="96" width="110" height="16" rx="8"/>
  <text class="label-start" x="16" y="160">3  Share the result</text>
  <text class="fine" x="16" y="178">You, after part 2 merges</text>
  <rect class="plan-bar plan-bar-manual" x="630" y="152" width="110" height="16" rx="8"/>
  <path class="edge-back" d="M380 44 H415 V104 H450" marker-end="url(#arr-1)"/>
  <path class="edge-back" d="M560 104 H595 V160 H630" marker-end="url(#arr-1)"/>
</svg>
<figcaption>Part 2 waits for part 1 to merge; your step 3 waits for part 2; bars show order, not duration.</figcaption>
</figure>
```

For a plan with a single sequence and no waits, use a numbered list or table instead of bars. Never draw bar lengths proportional to guessed durations.

## 7. Tradeoffs

Use a table when choices differ on two or more whole-product qualities the reader wants more of. Name headings positively so high is always better (`save cost`, never `cost`; `easy to undo`, never `hard to undo`). One row per option, a few words per cell, and one sentence naming the pick and what it gives up.

```html
<table class="tradeoff">
  <thead><tr><th>Option</th><th>Save cost</th><th>Ship fast</th><th>Easy to undo</th></tr></thead>
  <tbody>
    <tr><th>Do nothing <span class="badge info-b">As built</span></th><td>high: no new cost</td><td>high: no work</td><td>high: nothing changes</td></tr>
    <tr><th>Synchronous fix <span class="badge info-b">Recommended</span></th><td>medium: one more worker</td><td>medium: one day</td><td>high: revert one commit</td></tr>
    <tr><th>New queue</th><td>low: a new service</td><td>low: a week</td><td>medium: drain the queue</td></tr>
  </tbody>
</table>
<p class="note">The synchronous fix costs one more worker; it ships in a day and reverts in one commit.</p>
```

For two qualities that can share a 3x3 plane, place the options in a `table.plane` with the qualities on the axes (write the lower end of each axis in the corner and the higher end at the far row and column):

```html
<table class="plane">
  <thead><tr><th>Low save cost / slow to ship</th><th>Slow</th><th>Medium</th><th>Fast</th></tr></thead>
  <tbody>
    <tr><th>Low save cost</th><td><b>New queue</b></td><td></td><td></td></tr>
    <tr><th>Medium</th><td></td><td><b>Synchronous fix</b></td><td></td></tr>
    <tr><th>High save cost</th><td></td><td></td><td><b>Do nothing</b></td></tr>
  </tbody>
</table>
```

Only mark `Recommended` or `As built` when the source names them; explain-me does not invent a recommendation. For more than three qualities, a small table beats a radar.

## 8. Quantities

Use bars or dots on a common zero-based baseline for comparisons and scaling costs. Label marks directly in mono (`.num` or `.value`) rather than through a legend when labels fit, and keep one accent for the deciding number. Round each bar's ends (`rx` half its height). Bars start at zero; never truncate a bar, line or area axis to exaggerate change. Do not add a second y-axis: use two aligned panels instead. For a dot plot, put one `<circle class="dot">` per value on the same zero-based scale, with `.dot-focus` on the deciding one.

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 220" role="img" aria-label="Requests per second: before 120, after 420, at the limit 600">
  <line class="axis" x1="60" y1="180" x2="720" y2="180"/>
  <rect class="bar" x="110" y="154" width="64" height="26" rx="13"/>
  <text class="num" x="142" y="144" text-anchor="middle">120</text>
  <text class="fine" x="142" y="200" text-anchor="middle">Before</text>
  <rect class="bar bar-focus" x="310" y="89" width="64" height="91" rx="45.5"/>
  <text class="num" x="342" y="79" text-anchor="middle">420</text>
  <text class="fine" x="342" y="200" text-anchor="middle">After</text>
  <rect class="bar" x="510" y="50" width="64" height="130" rx="65"/>
  <text class="num" x="542" y="40" text-anchor="middle">600</text>
  <text class="fine" x="542" y="200" text-anchor="middle">Limit</text>
</svg>
<figcaption>The change lifts throughput from 120 to 420 requests per second, below the 600 limit.</figcaption>
</figure>
```

When only a few exact values matter, a table beside the sentence is clearer than a chart. For before/after quantities, use the same scale and identical bar order, or small multiples with identical axes.

## 9. Change and delta figure

For a change, keep the same `viewBox`, node positions and edge routes before and after: draw one aligned figure or pair with identical geometry. Dim unchanged context with `.dim`, mark added elements with `.delta-add` (or `.box-ok`), removed ones with `.delta-rem` in a danger stroke, changed ones with `.delta-chg` (or `.box-warn`), and put a small `.tag` label above each changed element in a backing `.edge-chip`. Never tag something "unchanged" when you did not inspect it: leave it out or mark it "not checked".

```html
<figure class="diagram">
<svg width="100%" viewBox="0 0 750 180" role="img" aria-label="The change adds an Orders box between API and Payments and moves the charge call to it">
  <defs><marker id="arr-1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="var(--fg-3)"/></marker></defs>
  <g class="dim">
    <rect class="box" x="24" y="76" width="130" height="44" rx="8"/>
    <text class="label" x="89" y="98">API</text>
  </g>
  <rect class="edge-chip" x="260" y="32" width="72" height="16" rx="3"/>
  <text class="tag tag-add" x="296" y="40">Added</text>
  <rect class="box delta-add" x="284" y="76" width="160" height="44" rx="8"/>
  <text class="label" x="364" y="98">Orders</text>
  <rect class="box box-ext" x="580" y="76" width="140" height="44" rx="8"/>
  <text class="label" x="650" y="98">Payments</text>
  <path class="edge" d="M154 98 H284" marker-end="url(#arr-1)"/>
  <path class="edge delta-chg" d="M444 98 H580" marker-end="url(#arr-1)"/>
  <rect class="edge-chip" x="476" y="32" width="72" height="16" rx="3"/>
  <text class="tag tag-chg" x="512" y="40">Changed</text>
</svg>
<figcaption>The change adds Orders and makes it, not API, charge the card.</figcaption>
</figure>
```

If nobody can see the change (internal refactor, build script, doc wording), say so in one sentence rather than inventing a picture, and show a structural or data-flow delta only when it explains something. Fold commands, paths, counts and logs into one `<details><summary>How it was checked</summary>…</details>`. For a wording change, a before/after blockquote or a two-column table is clearer than a diagram; a page with no SVG is fine when that is the clearer form.

## 10. Other shapes

The matches above are common, not a closed list. Draw whatever the explanation calls for: a timeline, a matrix or 2x2 grid, a call tree, a layered stack, an annotated code path, a small multiple, a stage pipeline or a side-by-side comparison. Use the same tokens and classes, keep one concept per figure, and give the figure its own names and numbers. If two figures on a page look identical, check whether the content is actually the same; if not, let the shape follow the difference.

## 11. Page pieces

These pieces are a default order for a question or change, each optional when it does not serve the topic. A chronology, tutorial or exploratory walkthrough may open with the sequence itself. Orient the reader and give the answer first, with its confidence:

```html
<p>Checkout now retries a failed charge once before it returns an error. You asked how a declined card is handled.</p>
<div class="answer"><p>API retries the card charge once, then returns 402 without creating an order.</p>
<p class="note">Traced in source; not executed.</p></div>
```

Pre-teach repeated domain terms in one short list before the first figure uses them:

```html
<dl class="terms">
  <dt>Idempotency key</dt><dd>A caller-supplied id that lets a retry return the first result instead of charging twice.</dd>
  <dt>Trust boundary</dt><dd>Where data or control passes to a part the project does not own.</dd>
</dl>
```

Add a small key when line styles or marks need explanation:

```html
<div class="key">
  <span><i class="box"></i>Owned part</span>
  <span><i class="box-ext"></i>External system</span>
  <span><i class="edge"></i>Call</span>
  <span><i class="line-back"></i>Retry or feedback</span>
</div>
```

Use one level of folded detail with a summary that names what is inside:

```html
<details>
  <summary>How it was checked</summary>
  <p>Traced the charge path in <code>orders/charge.ts</code>; not run against the sandbox.</p>
</details>
```

A single folded "what happens if" question and answer can use the same fold when it helps a concept stick; never put a failure condition or cost there.
