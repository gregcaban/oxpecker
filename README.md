# oxpecker

[![CI](https://github.com/gregcaban/oxpecker/actions/workflows/ci.yml/badge.svg)](https://github.com/gregcaban/oxpecker/actions/workflows/ci.yml)

Differential testing of [Mozilla Rhino](https://github.com/mozilla/rhino). Rhino runs JavaScript
two ways: an **interpreter**, and a **compiler** that emits JVM bytecode. The two should agree on
every program. oxpecker generates programs, runs each one both ways in one JVM, canonicalises what
came out, and treats any difference as a bug candidate. The
[findings so far](docs/findings-explained.md) range from `-0` lost in compiled arithmetic to
`super` references that crash the compiler.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "ui-sans-serif, system-ui, sans-serif", "fontSize": "14px", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8"}}}%%
flowchart LR
    subgraph py["Python"]
        G["generate or mutate<br/>Hypothesis strategies over the IL"] --> L["lift<br/>IL to JavaScript"] --> C["harness client"]
        V["compare<br/>equal · java-types · soft · hard"] --> K["corpus + findings<br/>new coverage kept, bugs shrunk"]
        K -. next round .-> G
    end
    subgraph jvm["Java harness, one JVM with Rhino embedded"]
        H["fresh scope<br/>per case and mode"] --> I["interpreted"] --> N["canonicalise<br/>values, probes, errors"]
        H --> O["compiled"] --> N
    end
    C -- "source" --> H
    N -- "outcomes, coverage" --> V
    classDef gen fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
    classDef rhino fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef out fill:#dcfce7,stroke:#16a34a,color:#14532d
    class G,L,C gen
    class H,I,O,N rhino
    class V,K out
    style py fill:#f8fafc,stroke:#94a3b8,stroke-width:1px
    style jvm fill:#fffbeb,stroke:#d97706,stroke-width:1px
```

## Install

JDK 21 and Python 3.13. The JDK is found by itself where Homebrew puts it and, on macOS, among the
installed ones of any vendor; elsewhere, or to choose one, set `OXPECKER_JAVA` (the `java` to run
the harness with) and `OXPECKER_JAVA_HOME` (the JDK to build with). `./gradlew` needs the shell's
`java` or `JAVA_HOME` to be 21 or newer.

```bash
(cd harness-java && ./gradlew fatJar)              # harness jar, bundles Rhino 1.9.2 from Maven Central
python3.13 -m venv .venv && .venv/bin/pip install -e '.[dev]'
source .venv/bin/activate
```

That jar runs the default Rhino target, 1.9.2. Other targets are named in `rhino-targets.toml`
(`master`, upstream at a pinned commit, which also runs Rhino's second
interpreter as a third mode, see [Configuring a run](#configuring-a-run)); `oxpecker build-harness master` builds Rhino and its harness, and
`OXPECKER_RHINO=master` runs anything against it (`OXPECKER_RHINO=master pytest`,
`OXPECKER_RHINO=master scripts/campaign.sh start ...`). `oxpecker xver FILES` compares the verdicts
on every built target. To fuzz master with 1.9.2 as the oracle, where any mode whose outcome
changed is a finding: `OXPECKER_RHINO=master OXPECKER_RHINO_BASELINE=1.9.2 scripts/campaign.sh start NAME HOURS`
(or `oxpecker fuzz --against 1.9.2`).

With Node 22, `npm install --prefix judge` installs engine262, which judges each new hard finding
of the loop: it says which mode (or version) agrees with the spec. `oxpecker judge FILE...` judges files.

## First run

Generate a handful of programs and read them:

```bash
oxpecker gen -n 10 -o runs/first --seed 1
```

Each case is written three ways: `case_0003.js` with `__probe` snapshots and a `// [generator]`
marker per statement, `case_0003.plain.js` without them, and `case_0003.il`, the intermediate form
it was built in. A plain one looks like this:

```js
var arr0 = [];
let n2 = 0x6708;
for (let i4 in arr0) {
    let n7 = -1000.0;
    arr0[0] = "µ¹z";
}
var n10 = 33;
var o11 = new BigUint64Array(n10);
function f18(p19, p20, p21, p22) {
    arr0[p21] /= n10;
    return arr0;
}
for (let i26 = 0; i26 < 100; i26++) {
    let arr33 = f18(f18, [4, 7, 10, 5], o11, "function");
}
```

Run them through the target's modes (two on the default target) and see the verdicts:

```bash
oxpecker gen -n 50 -o runs/first --seed 1 --run
```

```
  1  java-types:diff Double,Double,Double vs Integer,Integer,Integer
  interpreted  ok=15, throw=5
  compiled     ok=14, throw=5, unsupported=1
```

Most programs agree. `java-types` means the JavaScript behaviour was identical and only the Java
class of a number differed at the probe (the interpreter hands Java a `Double`, compiled code an
`Integer`), which matters to embedders and is recorded, not failed on. A **hard** verdict is a
real difference: a value, a thrown error, or a crash in one mode. With `--shrink` the hard
verdicts are grouped by cause (the coarse signature) and the shortest program of each group is
shrunk to `case_NNNN.min.js`, so that a batch of 300 leaves a handful of short programs to read.

Look at one file and see exactly where the modes part:

```bash
oxpecker diff tests/regressions/compiled-top-level-multiply-by-zero-loses-sign.js
```

```
verdict: HARD: trace[0] arg1 true vs false
trace[0]: first difference at char 9
  interpreted  …"step" | ▶true | -Infinity | true…
  compiled     …"step" | ▶false | Infinity | false…
```

That file is three lines: `var x = -3; var y = x * 0;` and a probe of `Object.is(y, -0)`. Compiled
code types `x` as an int and loses the sign of zero.

## Let it search

```bash
oxpecker fuzz -o runs/c1 --seconds 600
```

This is the loop in the diagram. It keeps a corpus of programs that each reached Rhino code
nothing before them had (JaCoCo probes over Rhino's classes), extends a corpus entry by a few
mutation steps or draws a fresh program, runs it, and keeps it if it covered something new. A hard
verdict with a signature no regression already has is shrunk, first at the IL level by
Hypothesis, then statement by statement on the source, and written to `tests/findings/` as a
small reproducer. The corpus and coverage persist in `-o`, so a second run continues.

An hour runs about seven thousand programs and has so far turned up one new Rhino bug per
campaign; the numbers are in
[the findings doc, section 7](docs/findings-explained.md#7-the-hour-long-campaigns).

## Configuring a run

What a run does is decided in four places: the Rhino target, the flags of `oxpecker fuzz`, whether
engine262 is installed, and for a campaign the script that launches it. Nothing else changes it.

**The target decides the Rhino and the modes.** `OXPECKER_RHINO=NAME` selects a target of
`rhino-targets.toml` for a whole process; unset, it is the default.

| target | Rhino | modes compared |
|---|---|---|
| `1.9.2` (default) | the release, from Maven Central | `interpreted`, `compiled` |
| `master` | upstream at a pinned commit (`a2b607f3c5`, 2026-12-29) | `interpreted`, `compiled`, `interpreted-v2` |

`interpreted` is Rhino's original interpreter, `compiled` its bytecode compiler, and
`interpreted-v2` the second interpreter upstream added in December 2026. The modes are the
target's `modes` key in `rhino-targets.toml`. `oxpecker run`, `corpus` and `diff` take `--modes`
to override them (`debugger` is a fourth, for triage); `oxpecker fuzz` has no such flag and always
runs the target's. With three modes a finding says which one stands alone
([implementation guide](docs/implementation-generation-layer.md)).

**Another Rhino as the oracle is off unless asked for.** `oxpecker fuzz --against BASE` (or
`OXPECKER_RHINO_BASELINE=BASE` for `scripts/campaign.sh`) also runs every program on target BASE,
and a mode whose outcome changed between the two is a finding. Only the modes both targets have
are compared across them. `oxpecker xver FILES` does the same for files.

**engine262 judges little, and only in the loop.** It is on when installed
(`npm install --prefix judge`; `--no-judge` turns it off). `oxpecker fuzz` asks it about each
*new hard finding*, once, after shrinking, and the answer says which side agrees with the spec.
It is not asked about: a hard verdict whose signature is already known (most of them), Java-type
and soft findings, findings over the fault cap or that the shrink process could not reproduce,
programs it cannot run (the Java object `J`, continuations, Rhino extensions: `not-judged`), or
any program on which the modes agree. With three modes the judgement also says which side the
second interpreter is on (`interpreted-v2-wrong` when it alone disagrees with engine262). `oxpecker run`, `gen --run` and `shrink` never ask it; `oxpecker judge
FILE...` does by hand.

**The loop's flags and their defaults** (`oxpecker fuzz --help` has all of them):

| flag | default | what it does |
|---|---|---|
| `--seconds S` / `-n N` | none: one is needed to stop | how long |
| `--seed N` | random | the same seed draws the same programs |
| `--workers N` | 1 | N processes draw the programs. Above 1 it also turns on `--mode-jvms` (a JVM per mode, run at once) and `--shrink-process` (findings shrunk in a process of their own); each can be set separately |
| `--class-compiler N` | 0 (off) | one compiled-mode program in N goes through `ClassCompiler` and class files |
| `--fault-cap N` | 3 | new findings shrunk per kind of crash or thrown error in a run; later ones are recorded as found. 0: no cap |
| `--wall-ms MS` | 1500 | a mode's time limit (`run`, `diff` and `shrink` use 5000) |
| `--language-version V` | 200 | Rhino's language version |
| `--without-syntax KEY` | none | draw as if the target did not parse a form (a syntax key of the capability table, `oxpecker/environment/__init__.py`; repeatable; also on `gen`). For measuring what one form costs or finds on the same seeds |
| `--against BASE` | off | the baseline, above |
| `--judge` / `--no-judge` | on when installed | engine262, above |
| `--ignore-known` | off | also shrink findings a regression already has. Known means: every `tests/regressions/*.js` run on the target when the loop starts, plus `tests/known_signatures.txt` |
| `--shrink-budget`, `--source-shrink-budget` | 150, 300 | harness runs spent shrinking a finding: on its lineage, then on its source |
| `--steps`, `--p-new`, `--max-lineage-depth`, `--rare-energy`, `--pipeline`, `--compact-budget` | 5, 0.2, 20, on, on, 0 | how programs are drawn and parents picked; leave them |
| `-o DIR`, `--findings-dir DIR` | required; `tests/findings/` | the corpus (a second run with the same `-o` continues it) and where findings go |

**Campaigns** go through `scripts/campaign.sh`, in the background, into `runs/NAME`:

| command | what it runs |
|---|---|
| `scripts/campaign.sh long NAME [HOURS]` | the standard long run: one hour unless told, target `master` (three modes) unless `OXPECKER_RHINO` names another, an empty corpus, `--workers 5 --seed 11 --class-compiler 4`, the judge when installed, no baseline |
| `scripts/campaign.sh start NAME HOURS [--fresh] [fuzz flags]` | the loop with its defaults and whatever flags are given, on the current target, seeded with the previous campaign's corpus minimised unless `--fresh` |
| `scripts/campaign.sh status NAME`, `stop`, `extract`, `reduce` | progress and coverage, stopping, findings as files, replay and `oxpecker shrink` |

A change to the generators is measured with the long run twice, one after the other and with
nothing else running: `scripts/campaign.sh long NAME`, then
`OXPECKER_RHINO=1.9.2 scripts/campaign.sh long NAME-192` (two modes there, the rest the same).
Both are reported: the release is what embedders run, and its coverage and findings do not follow
from upstream's.

`scripts/nightly.sh` is a ten-minute `oxpecker fuzz` with the defaults on the default target,
beside the regression tests and the corpus replays. CI runs no campaign: it runs the test suite
on `1.9.2` with engine262 installed, and on `master` without it, which does not block a merge.

## The IL underneath

Programs are not built as text. Generators and mutators are
[Hypothesis](https://hypothesis.readthedocs.io/) strategies over a small typed intermediate
language in the style of [Fuzzilli](https://github.com/googleprojectzero/fuzzilli)'s FuzzIL;
a lifter turns it into JavaScript at the end. The `.il` file next to each case shows it:

```
v0 <- CreateArray(num_elements=0)
v2 <- LoadInteger(value=26376, radix=<Radix.HEX: 16>)
BeginForEachLoop(kind=<ForEachKind.IN: 'in'>, declaration=<DeclarationKind.LET: 'let'>) v0 -> v4, v5
    v6 <- LoadFloat(value=1000.0, style=<FloatStyle.PLAIN: 'plain'>)
    v7 <- UnaryOperation(op=<UnaryOperator.MINUS: 'minus'>) v6
    SetElement(index=0) v0, v1
EndForEachLoop()
```

Because mutation happens on the generator's choices rather than on JavaScript text, every
mutant is a valid program, and Hypothesis's shrinker works on findings for free. A program's
whole history is a choice sequence, which is what the corpus stores.

To play with the pieces from a Python shell (generate, print the IL, lift, analyse, mutate, run in
Rhino), follow [`docs/repl-tutorial.md`](docs/repl-tutorial.md). `oxpecker gen --evolve 4` writes
cases that are the end of a four-step mutation lineage; `oxpecker list` prints the generators.

## Reading on

- [`docs/design.md`](docs/design.md): the harness, the comparison rules, the corpora, what is in scope.
- [`docs/design-generation-layer.md`](docs/design-generation-layer.md) and
  [`docs/implementation-generation-layer.md`](docs/implementation-generation-layer.md): the IL,
  generators, mutators and the loop, as designed and as built.
- [`docs/findings-explained.md`](docs/findings-explained.md): every finding by root cause, with
  which mode is right; [`docs/upstream-crosscheck.md`](docs/upstream-crosscheck.md) has what Rhino
  already knows about each.
- [`docs/glossary.md`](docs/glossary.md): the words used above and in the code.
- `oxpecker --help`: the other commands (replaying test262 and Rhino's own suites, coverage,
  the capability probe, the inspector export).

## Findings

Every confirmed bug is a file under `tests/regressions/` with a header that says what the modes
do and which is right; `oxpecker diff <file>` replays it, and the test suite checks it stays
detected on every built Rhino target; a `// oxpecker-expect[master]: equal` header records one that
master fixed (`oxpecker xver tests/regressions` shows which).

## Tests

```bash
pytest                        # about three minutes; needs the harness jar
pytest tests/il               # the generation layer alone, mostly without a JVM
```
