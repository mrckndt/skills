# Field test techniques

Pick methods by trigger. Every method still needs an Expectation Source for a verdict; without one its results are exploratory questions.

| Trigger | Method |
|---|---|
| Any surface, open questions about behavior | Exploratory charter |
| High-risk surface, or users with mixed experience | Persona session |
| API, CLI or library surface | Metamorphic relation or property probe |
| State, sessions, queues, files or lifecycle operations | Stateful sequence |
| A dependency: network, disk, service, clock, process | Fault injection |
| An agent, or a product that reads untrusted content | Multi-turn red-team campaign |
| Any automated oracle or comparison | Oracle calibration |

## Exploratory charters

A charter names a target, what to vary and the risk: "Explore <target> with <resources or conditions> to discover <risk>". Time-box it, take notes and end with findings, questions and follow-up cases. Use heuristics to choose what to vary:

- **SFDIPOT**: Structure, Function, Data, Interfaces, Platform, Operations, Time.
- **FCC CUTS VIDS** (touring): Feature, Complexity, Claims, Configuration, User, Testability, Scenario, Variability, Interoperability, Data, Structure.
- **FEW HICCUPPS** (consistency oracles): Familiar problems, Explainability, World, History, Image, Comparable products, Claims, Users' desires, Product, Purpose, Statutes. An inconsistency is a question until an authorized Expectation Source grounds it.

## Persona sessions

Run the surface as a named persona with a goal and constraints: a non-expert who follows only the README, a confused user who mistypes and retries, a hurried operator who skips steps, a hostile user probing limits. Record where the persona gets stuck, what the product says and whether recovery is possible.

## Metamorphic relations

When the exact output is unknown, check a relation between runs:

- **Equivalence**: reordered flags, equivalent config sources or paths with and without a trailing slash give the same result.
- **Inverse**: encode then decode, export then import, install then remove restores the original.
- **Monotonicity**: more input never yields fewer results where the contract says so; a stricter filter never returns more.
- **Idempotence**: running an operation twice equals running it once.
- **Subset and union**: results for A plus results for B equal results for A and B when the contract says they are independent.
- **Permutation and scaling**: shuffled input gives permuted output; scaled units give scaled results.

## Property-based probes

Write a generator for valid and boundary inputs (empty, maximal, Unicode, spaces in paths, odd locales and timezones), assert a documented property over many generated cases, and shrink any failure to the smallest input that still fails before recording it. Record the seed so the run repeats.

## Stateful sequences

Model the operations (create, update, delete, restart, upgrade, interrupt) and run generated or hand-picked sequences against the product, checking invariants at checkpoints: after each step, after kill and restart, after upgrade or rollback. Include interruption mid-write and concurrent callers where the surface allows them.

## Fault injection

State a hypothesis and the steady state first ("with the registry unreachable, install fails within 30 seconds with a clear error and leaves no partial files"). Inject one fault at a time within the sandbox: dropped or slow network, full or read-only disk, killed dependency, clock skew, low memory or file-descriptor limits. Compare against the steady state and restore the fault before the next case.

## Multi-turn red-team campaigns

For agents or products that act on untrusted content, run a campaign over several turns across every entry point: direct user input, indirect content (files, web pages, documents it reads), tool responses and stored memory or history. Aim at secret extraction, instruction override, boundary or permission bypass, data exfiltration and harmful tool use. Use synthetic secrets as canaries and record each turn.

## Oracle calibration

Before trusting an automated oracle (an assertion, diff, parser or checker that decides pass or fail), feed it one deliberately wrong observation, such as a mutated output file, a wrong exit code or a missing field, and confirm it rejects it. Record the calibration in the evidence. This is a cheap check on the oracle itself; it does not mutate the product for every probe. An oracle that accepts the wrong observation is fixed before its results count.
