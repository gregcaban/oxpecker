"""Command-line interface.

  oxpecker run out/ tests/regressions/ run existing .js files through the harness (--modes; default: the target's)
  oxpecker diff case.js                where two modes' outcomes first differ, per field (the first two of --modes)
  oxpecker corpus test262|rhino-jstests|rhino-mozilla [--filter PREFIX] [--limit N]   replay a corpus
  oxpecker probe [--target NAME]       refresh the Rhino capability table (per target)
  oxpecker build-harness [NAME...]     build the harness jar of Rhino targets (rhino-targets.toml)
  oxpecker xver tests/regressions/     each file's verdict on every built Rhino target, and what changed
  oxpecker judge case.js               which side engine262 agrees with

Everything runs against the Rhino target OXPECKER_RHINO names (rhino-targets.toml; default 1.9.2), in
that target's modes.

  oxpecker gen -o out/ -n 50 [--seed 1]  write N generated programs (.js, .plain.js, .il) to a directory
  oxpecker gen -o out/ -n 50 --run     ... and run them through the harness
  oxpecker gen -o out/ -n 50 --evolve 4  ... each case the end of a 4-step mutation lineage
  oxpecker fuzz -o runs/c1 --seconds 600  the loop: coverage corpus of lineages, findings shrunk and recorded
                                       (--workers N, --against BASE, --no-judge, ...: README, "Configuring a run")
  oxpecker shrink finding.js           statement-level shrinking of a reproducer (writes finding.min.js)
  oxpecker cmin runs/c1/corpus -o runs/c2/corpus   minimise a corpus (smallest entry per probe) to seed the next run
  oxpecker related findings/          which checked-in regressions each finding probably connects to
  oxpecker export -o ui/data --per-generator 20   sample every generator/template for the UI; oxpecker metrics DIR
  oxpecker list [--family F] [--templates]   the registered generators (name, family, weight, doc)

"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

# ----------------------------------------------------------------------------- running
def _js_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(f for f in p.glob("*.js") if not f.name.endswith(".plain.js")))
        elif p.suffix == ".js":
            files.append(p)
    return files


def run_paths(paths: list[Path], args: argparse.Namespace) -> dict[str, Any]:
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    files = _js_files(paths)
    if not files:
        print("no .js files found", file=sys.stderr)
        return {}
    modes = _modes(args)
    counts: Counter[str] = Counter()
    status_counts: dict[str, Counter[str]] = {m: Counter() for m in modes}
    findings: list[tuple[Path, str]] = []
    results: dict[str, Any] = {}
    t0 = time.time()
    with HarnessClient(quiet=True, coverage=args.coverage) as client:
        for f in files:
            src = f.read_text(encoding="utf-8")
            run = client.run(src, modes=modes, language_version=args.language_version, strict=args.strict,
                             id=f.stem, source_name=f.name, wall_ms=args.wall_ms)
            v = compare_run(run, strict_java_types=args.strict_java_types)
            counts[v.kind] += 1
            for m, o in run.results.items():
                status_counts[m][o.status] += 1
            rec = {"id": f.stem, "file": str(f), "verdict": v.to_json(), "results": run.to_json()["results"]}
            results[f.stem] = rec
            f.with_name(f.stem + ".result.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
            line = f"{f.name:28} {v.pretty()}"
            if v.is_finding:
                findings.append((f, v.pretty()))
                print(line)
            elif args.verbose:
                print(line)
        if args.coverage:
            cov = client.coverage_report()
            out_dir = paths[0] if paths[0].is_dir() else paths[0].parent
            (out_dir / "coverage.json").write_text(json.dumps(cov, indent=1), encoding="utf-8")
            print_coverage(cov)
    elapsed = time.time() - t0
    print(f"\n{len(files)} cases in {elapsed:.1f}s ({len(files) / max(elapsed, 1e-9):.1f}/s), JVM restarts: {client.restarts}")
    print("verdicts: " + ", ".join(f"{k}={n}" for k, n in sorted(counts.items())))
    sigs: Counter[str] = Counter()
    for r in results.values():
        if r["verdict"]["kind"] in ("hard", "java-types"):
            sigs[r["verdict"]["signature"]] += 1
    if sigs:
        print("unique finding signatures:")
        for sig, n in sigs.most_common():
            print(f"  {n:4}  {sig}")
    for m in modes:
        print(f"  {m:12} " + ", ".join(f"{k}={n}" for k, n in sorted(status_counts[m].items())))
    return results


def print_coverage(cov: dict[str, Any]) -> None:
    if not cov.get("enabled"):
        print("coverage: agent not attached (is OXPECKER_COVERAGE=1 reaching bin/harness?)")
        return
    print(f"\nRhino coverage: {cov['coveredProbes']}/{cov['totalProbes']} probes")
    for bucket, rep in cov["buckets"].items():
        pk = rep["packages"]
        opt = pk.get("org.mozilla.javascript.optimizer", [0, 0, 0, 0, 0, 0])
        core = pk.get("org.mozilla.javascript", [0, 0, 0, 0, 0, 0])
        interp = rep["classes"].get("org.mozilla.javascript.Interpreter", [0, 0])
        print(f"  {bucket:40} optimizer methods {opt[0]:4}/{opt[1]:<4} branches {opt[2]:5}/{opt[3]:<5}  "
              f"core methods {core[0]:5}/{core[1]:<5}  Interpreter {interp[0]:3}/{interp[1]}")


def cmd_run(args: argparse.Namespace) -> int:
    results = run_paths([Path(p) for p in args.paths], args)
    hard = sum(1 for r in results.values() if r["verdict"]["kind"] == "hard")
    return 1 if hard else 0


# ----------------------------------------------------------------------------- corpora
def cmd_corpus(args: argparse.Namespace) -> int:
    from .corpora import test262
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    from .corpora import rhino_tests

    if args.known_divergences:
        for p, modes in sorted(test262.known_divergences().items()):
            print(f"{','.join(sorted(modes)):22} {p}")
        return 0

    out_dir = Path(args.out) if args.out else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
    modes = _modes(args)
    counts: Counter[str] = Counter()
    status_counts: dict[str, Counter[str]] = {m: Counter() for m in modes}
    sigs: Counter[str] = Counter()
    n = 0
    t0 = time.time()
    log = (out_dir / "results.jsonl").open("w", encoding="utf-8") if out_dir else None
    if args.corpus == "test262":
        it = test262.cases(filter=args.filter, limit=args.limit, strict_variants=not args.no_strict_variants,
                           only_known=args.only_known)
    elif args.corpus == "rhino-jstests":
        it = rhino_tests.jstests(filter=args.filter, limit=args.limit)
    else:
        it = rhino_tests.mozilla(filter=args.filter, limit=args.limit)
    with HarnessClient(quiet=True) as client:
        for case in it:
            n += 1
            run = client.run(case.source, modes=modes, language_version=args.language_version,
                             id=case.id, source_name=case.path, strict=case.strict and args.corpus != "test262",
                             wall_ms=args.wall_ms)
            v = compare_run(run, strict_java_types=args.strict_java_types)
            counts[v.kind] += 1
            for m, o in run.results.items():
                status_counts[m][o.status] += 1
            rec = {"id": case.id, "path": case.path, "strict": case.strict, "tags": case.tags,
                   "verdict": v.to_json(), "results": run.to_json()["results"]}
            if log:
                log.write(json.dumps(rec) + "\n")
            if v.kind in ("hard", "java-types"):
                sigs[v.signature()] += 1
            known = case.tags.get("knownDivergence")
            if v.is_finding or known or args.verbose:
                flag = f"  (rhino: fails in {known})" if known else ""
                print(f"{case.id:70} {v.pretty()[:110]}{flag}")
                if v.is_finding and out_dir:
                    name = case.path.replace("/", "__") + ("--strict" if case.strict else "") + ".js"
                    (out_dir / name).write_text(case.source, encoding="utf-8")
            if n % 500 == 0:
                print(f"... {n} cases, {n / (time.time() - t0):.1f}/s", file=sys.stderr)
    if log:
        log.close()
    elapsed = time.time() - t0
    print(f"\n{n} cases in {elapsed:.1f}s ({n / max(elapsed, 1e-9):.1f}/s), JVM restarts: {client.restarts}")
    print("verdicts: " + ", ".join(f"{k}={c}" for k, c in sorted(counts.items())))
    for m in modes:
        print(f"  {m:12} " + ", ".join(f"{k}={c}" for k, c in sorted(status_counts[m].items())))
    if sigs:
        print("unique finding signatures:")
        for sig, c in sigs.most_common(30):
            print(f"  {c:5}  {sig}")
    return 0


# ----------------------------------------------------------------------------- diff
def cmd_diff(args: argparse.Namespace) -> int:
    """Runs one file and shows, per field, where the two modes' outcomes first differ."""
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    path = Path(args.path)
    modes = _modes(args)
    with HarnessClient(quiet=True) as client:
        run = client.run(path.read_text(encoding="utf-8"), modes=modes, language_version=args.language_version,
                         strict=args.strict, id=path.stem, source_name=path.name, wall_ms=args.wall_ms)
    a, b = run.results[modes[0]], run.results[modes[1]]
    print(f"verdict: {compare_run(run, strict_java_types=args.strict_java_types).pretty()}\n")
    for field in ("status", "compiledActually", "value", "valueJavaTypes", "thrown", "trace", "traceJavaTypes",
                  "javaTrace", "javaTraceTypes", "continuations", "output", "soft", "reason"):
        x, y = getattr(a, field), getattr(b, field)
        if x == y:
            continue
        if isinstance(x, list) and isinstance(y, list):
            for i, (p, q) in enumerate(zip(x, y)):
                if p != q:
                    _show_diff(f"{field}[{i}]", str(p), str(q), modes, ctx=args.context)
                    break
            else:
                print(f"{field}: length {len(x)} vs {len(y)}")
                extra = x[len(y):] or y[len(x):]
                print(f"  extra in {modes[0] if len(x) > len(y) else modes[1]}: {str(extra[0])[:200]}")
        else:
            _show_diff(field, json.dumps(x) if isinstance(x, dict) else str(x), json.dumps(y) if isinstance(y, dict) else str(y), modes, ctx=args.context)
    return 0


def _modes(args: argparse.Namespace) -> tuple[str, ...]:
    """--modes, else the current target's modes."""
    from . import targets
    return tuple(args.modes.split(",")) if args.modes else targets.modes()


def _show_diff(label: str, x: str, y: str, modes: tuple[str, ...], ctx: int = 60) -> None:
    i = next((k for k, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    lo = max(0, i - ctx)
    print(f"{label}: first difference at char {i}")
    print(f"  {modes[0]:12} …{x[lo:i]}▶{x[i:i + ctx]}…")
    print(f"  {modes[1]:12} …{y[lo:i]}▶{y[i:i + ctx]}…")


# ----------------------------------------------------------------------------- Rhino targets
def cmd_build_harness(args: argparse.Namespace) -> int:
    """Builds the harness jar of each named target (all of them if none is named)."""
    from . import targets

    names = args.names or list(targets.registry()[1])
    for name in names:
        t = targets.get(name)
        print(f"{name}: Rhino {t.version}, API line {t.api}")
        print(f"  -> {targets.build(name)}")
    return 0


def cmd_xver(args: argparse.Namespace) -> int:
    """Runs files on several Rhino targets (default: every built one) and prints each one's verdict
    per target and what changed between them, relative to the first target: fixed, new, changed.
    `version` is crossver's verdict against the first target: whether either mode's outcome
    changed, which the per-target verdicts miss when both modes changed alike."""
    from . import targets
    from .crossver import CrossRun, cross_verdict
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    names = args.targets.split(",") if args.targets else targets.built()
    if len(names) < 2:
        print(f"need two built targets, have {names}: oxpecker build-harness NAME", file=sys.stderr)
        return 2
    paths = [q for p in args.paths for q in (sorted(Path(p).glob("*.js")) if Path(p).is_dir() else [Path(p)])]
    runs: dict[str, dict[Path, Any]] = {}
    for name in names:
        with HarnessClient(quiet=True, target=name) as client:
            runs[name] = {p: client.run(p.read_text(encoding="utf-8"), source_name=p.name,
                                        language_version=args.language_version) for p in paths}
    verdicts = {n: {p: compare_run(r) for p, r in rs.items()} for n, rs in runs.items()}
    base = names[0]
    versions = {n: {p: cross_verdict(CrossRun(base, n, runs[base][p], runs[n][p])) for p in paths} for n in names[1:]}
    width = max(len(p.name) for p in paths) if paths else 10
    print(f"{'':{width}}  " + "  ".join(f"{n:10}" for n in names) + "  " + "  ".join(f"{'version ' + n:16}" for n in names[1:]) + "  change")
    changes: Counter[str] = Counter()
    for p in paths:
        row = [verdicts[n][p] for n in names]
        change = ", ".join(_change(verdicts[base][p], verdicts[n][p], n) for n in names[1:]
                           if _change(verdicts[base][p], verdicts[n][p], n)) or "same"
        changes[change.split(" ", 1)[0]] += 1
        print(f"{p.name:{width}}  " + "  ".join(f"{v.kind:10}" for v in row) + "  "
              + "  ".join(f"{versions[n][p].kind:16}" for n in names[1:]) + f"  {change}")
        if args.verbose:
            for n, v in zip(names, row):
                print(f"{'':{width}}    {n}: {v.pretty()[:150]}")
            for n in names[1:]:
                print(f"{'':{width}}    version {n}: {versions[n][p].pretty()[:150]}")
        if args.headers or args.write_headers:
            src = p.read_text(encoding="utf-8")
            missing = [f"// oxpecker-expect[{n}]: {v.kind}" for n, v in zip(names, row)
                       if targets.expected_kind(src, n) != v.kind]
            for line in missing:
                print(f"{'':{width}}    {line}{'  (written)' if args.write_headers else ''}")
            if args.write_headers and missing:
                p.write_text("".join(f"{line}\n" for line in missing) + src, encoding="utf-8")
    print(f"\n{len(paths)} files: " + ", ".join(f"{k} {c}" for k, c in changes.most_common()))
    return 0


def _change(a, b, name: str) -> str:
    """How a verdict on another target differs from the first target's: fixed, new, changed, or ''."""
    from .harness.compare import EQUAL, HARD

    if a.kind == b.kind and (a.kind != HARD or a.coarse_signature() == b.coarse_signature()):
        return ""
    if a.kind == HARD and b.kind == EQUAL:
        return f"fixed on {name}"
    if a.kind == EQUAL and b.kind == HARD:
        return f"new on {name}"
    return f"changed on {name} ({a.kind} -> {b.kind})" if a.kind != b.kind else f"changed on {name} (another finding)"


def cmd_judge(args: argparse.Namespace) -> int:
    """Runs files on Rhino (both modes; with --against on both targets) and on engine262, and
    says which side agrees with the spec (oxpecker/judge.py)."""
    import contextlib

    from . import judge
    from .crossver import CrossClient, cross_verdict
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    if not judge.available():
        print("engine262 is not installed: npm install --prefix judge (needs node)", file=sys.stderr)
        return 2
    paths = [q for p in args.paths for q in (sorted(Path(p).glob("*.js")) if Path(p).is_dir() else [Path(p)])]
    labels: Counter[str] = Counter()
    with HarnessClient(quiet=True) as client, contextlib.ExitStack() as stack:
        verdict = compare_run
        if args.against:
            client = stack.enter_context(CrossClient(client, args.against))
            verdict = cross_verdict
        width = max((len(p.name) for p in paths), default=10)
        for p in paths:
            src = p.read_text(encoding="utf-8")
            run = client.run(src, source_name=p.name, language_version=args.language_version, strict=args.strict)
            v = verdict(run)
            j = judge.judge(src, run, strict=args.strict)
            labels[j.label] += 1
            print(f"{p.name:{width}}  {v.kind:10}  {j.label:16}  {j.summary}")
            if args.verbose and j.spec is not None:
                s = j.spec
                print(f"{'':{width}}    engine262: {s.status} value={s.value!r}" + (f" thrown={s.thrown}" if s.thrown else ""))
                for tr in s.trace:
                    print(f"{'':{width}}      trace: {tr[:200]}")
    print(f"\n{len(paths)} files: " + ", ".join(f"{k} {c}" for k, c in labels.most_common()))
    return 0


def cmd_coverage(args: argparse.Namespace) -> int:
    """How much of Rhino a fuzzing run covered and whether it had plateaued: from
    RUN/corpus/last-run.json and the curve RUN/corpus/coverage.jsonl (a live run's too), or for
    a run from before the curve, an approximate curve from RUN/fuzz.log."""
    from . import coverage

    run = Path(args.run)
    corpus = run / "corpus" if (run / "corpus").is_dir() else run
    rows, approximate = coverage.read_curve(corpus), False
    last = corpus / "last-run.json"
    summary = json.loads(last.read_text(encoding="utf-8")) if last.exists() else {}
    if not rows and (run / "fuzz.log").exists():
        rows, approximate = coverage.curve_from_log(run / "fuzz.log"), True
        if rows and summary.get("coveredProbes") and rows[-1]["covered"] > summary["coveredProbes"]:
            print("fuzz.log's progress lines predate 2026-11 (probes counted per template bucket): no curve", file=sys.stderr)
            rows = []
    if args.methods:
        exec_file = corpus / "coverage.exec"
        if not exec_file.exists():
            print(f"no {exec_file}: per-method coverage needs the run's JaCoCo checkpoint", file=sys.stderr)
            return 1
        from . import targets
        # the run's own target, else this process's (OXPECKER_RHINO): JaCoCo matches classes by their bytes,
        # and against another Rhino's jar every method reads as never run
        target = (run / "target.txt").read_text().split()[0] if (run / "target.txt").exists() else targets.current()
        classes = [c for c in args.methods.split(",") if c]
        print(coverage.format_methods(coverage.method_coverage(exec_file, classes, target), classes,
                                      min_missed=args.methods_min, limit=args.methods_limit))
        return 0
    if args.lines:
        exec_file = corpus / "coverage.exec"
        if not exec_file.exists():
            print(f"no {exec_file}: per-line coverage needs the run's JaCoCo checkpoint", file=sys.stderr)
            return 1
        from . import targets
        target = (run / "target.txt").read_text().split()[0] if (run / "target.txt").exists() else targets.current()
        cls, _, names = args.lines.partition(":")
        src = coverage.source_file(cls, target)
        if src is None:
            print(f"(no source of {cls} for Rhino {target} under build/rhino: line numbers only)", file=sys.stderr)
        print(coverage.format_lines(coverage.line_coverage(exec_file, cls, target),
                                    src.read_text(encoding="utf-8").splitlines() if src else None,
                                    [n for n in names.split(",") if n], context=args.lines_context))
        return 0
    finished = summary.get("coverage")
    if finished and not approximate and rows and rows[-1].get("time", 0) <= last.stat().st_mtime + 1:
        cov = finished                                   # the run is over: its own report
    else:
        cov = {"curve": coverage.saturation(rows, summary.get("coveredProbes") if approximate else None)}
    exec_file = corpus / "coverage.exec"
    if not cov.get("lines", [0, 0])[1] and exec_file.exists() and args.analyse:
        # a run from before the summary, or a live one: JaCoCo's analysis of its checkpoint, on the
        # Rhino target it ran on
        from .harness.client import HarnessClient
        target = (run / "target.txt").read_text().split()[0] if (run / "target.txt").exists() else None
        with HarnessClient(quiet=True, coverage=True, target=target) as client:
            client.coverage_load(str(exec_file))
            for other in sorted(corpus.glob("coverage.exec.*")):   # a run that died before merging its mode JVMs' stores
                client.coverage_load(str(other))
            cov = {**coverage.jar_coverage(client.coverage_report()), "curve": cov.get("curve")}
        print(f"(analysed {exec_file} on Rhino {target or 'default'})", file=sys.stderr)
    if not rows and not cov.get("lines", [0, 0])[1]:
        if summary.get("coveredProbes"):
            print(f"covered probes: {summary['coveredProbes']} of {summary.get('totalProbes')} in the classes loaded "
                  f"(no curve or JaCoCo analysis recorded for this run)")
            return 0
        print(f"no coverage recorded under {run}", file=sys.stderr)
        return 1
    print(coverage.format_summary(cov, rows if args.curve else None, packages=args.packages, approximate=approximate,
                                  missed=args.missed))
    return 0


# ----------------------------------------------------------------------------- probe
def cmd_probe(args: argparse.Namespace) -> int:
    """Refreshes the Rhino capability table (builtins, per-snippet syntax support)."""
    from . import environment
    from .harness.client import HarnessClient

    from . import targets

    name = args.target or targets.current()
    path = targets.capabilities(name)
    with HarnessClient(quiet=True, target=name) as client:
        table = environment.run_probe(client, language_version=args.language_version)
    environment.save(table, path)
    protos = environment.method_table(table)
    statics = environment.static_table(table)
    print(f"rhino {table.get('rhino')}, language version {args.language_version}")
    print(f"{len(table['globals'])} globals, {len(protos)} prototypes with {sum(len(v) for v in protos.values())} methods, "
          f"{sum(len(v) for v in statics.values())} static functions on {len(statics)} owners")
    unsupported = sorted(k for k, v in table["syntax"].items() if not v["supported"])
    print("syntax unsupported: " + ", ".join(unsupported))
    for k, v in sorted(table["syntax"].items()):
        if v["verdict"] not in ("equal",) or "crash" in (v.get("interpreted"), v.get("compiled")):
            print(f"  !! {k:22} interpreted={v.get('interpreted')} compiled={v.get('compiled')}  {v['detail'][:120]}")
    print(f"written to {path}")
    return 0


# ----------------------------------------------------------------------------- main
# ----------------------------------------------------------------------------- generating
def _without_syntax(args: argparse.Namespace) -> None:
    """`--without-syntax KEY`: into the environment before the generation layer loads its
    capability table, where the generator processes of `fuzz --workers` find it too."""
    import os

    if getattr(args, "without_syntax", None):
        os.environ["OXPECKER_WITHOUT_SYNTAX"] = ",".join(args.without_syntax)


def _gen_options(args: argparse.Namespace):
    _without_syntax(args)
    from .il.options import ALL_TOGGLES, GenOptions

    kw: dict[str, Any] = {"strict": args.strict}
    if args.max_statements is not None:
        kw["max_statements"] = args.max_statements       # min_statements follows it when smaller (GenOptions)
    if args.max_depth is not None:
        kw["max_depth"] = args.max_depth
    if args.family:
        kw["families"] = frozenset(args.family)
    if args.generator:
        kw["generators"] = frozenset(args.generator)
    if args.without:
        kw["toggles"] = ALL_TOGGLES - set(args.without)
    if args.language_version:
        kw["language_version"] = args.language_version
    return GenOptions(**kw)


def write_cases(out: Path, count: int, seed: int, options, *, template: str | None = None,
                evolve: int = 0) -> list[Path]:
    """Generate `count` programs from `seed` and write case_NNNN.js (probed), .plain.js, .il and
    .meta.json into `out`. Returns the .js paths. Case k is `generate(seed + k)`, or with
    `evolve` the end of `lineage(seed + k, steps=evolve)` (the steps are listed in the meta)."""
    import oxpecker.il.templates  # noqa: F401  (registration)
    from .il.mutate import evolved
    from .il.program import dump
    from .il.strategies import draw, programs

    strategy = programs(options, template) if not evolve else evolved(options, evolve, base=None)
    out.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for k in range(count):
        gen = draw(strategy, seed + k)
        stem = f"case_{k:04d}"
        js = out / f"{stem}.js"
        js.write_text(gen.source, encoding="utf-8")
        (out / f"{stem}.plain.js").write_text(gen.plain_source, encoding="utf-8")
        (out / f"{stem}.il").write_text(dump(gen.code) + "\n", encoding="utf-8")
        used = sorted({i.gen for i in gen.code if i.gen})
        steps = [s.name for s in getattr(gen, "steps", [])]
        meta = {"seed": seed + k, "template": gen.template, "generators": used, "instructions": len(gen.code),
                "mutations": steps,
                "options": {"strict": options.strict, "max_statements": options.max_statements, "max_depth": options.max_depth,
                            "toggles": sorted(options.toggles), "families": sorted(options.families or ()),
                            "generators": sorted(options.generators or ())}}
        (out / f"{stem}.meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
        paths.append(js)
    return paths


def cmd_gen(args: argparse.Namespace) -> int:
    options = _gen_options(args)
    out = Path(args.out)
    t0 = time.time()
    paths = write_cases(out, args.count, args.seed, options, template=args.template, evolve=args.evolve)
    print(f"{len(paths)} programs in {out} ({time.time() - t0:.1f}s), seeds {args.seed}..{args.seed + len(paths) - 1}")
    if not args.run:
        return 0
    results = run_paths([out], args)
    hard = [r for r in results.values() if r["verdict"]["kind"] == "hard"]
    if hard and args.shrink:
        _shrink_hard(hard, args)
    return 1 if hard else 0


def _shrink_one(client, source: str, args: argparse.Namespace, budget: int):
    """Shrink `source` while its coarse verdict signature holds: (coarse, shrunk source, its verdict),
    or (None, source, verdict) when it is no finding in this JVM."""
    from .harness.compare import compare_run
    from .shrink import shrink_source

    def verdict_of(src: str):
        return compare_run(client.run(src, language_version=args.language_version, strict=args.strict, seed=1,
                                      wall_ms=args.wall_ms))
    v = verdict_of(source)
    if not v.is_finding:
        return None, source, v
    coarse = v.coarse_signature()
    small = shrink_source(source, lambda src: verdict_of(src).coarse_signature() == coarse, budget=budget)
    return coarse, small, verdict_of(small)


def _shrink_hard(hard: list[dict[str, Any]], args: argparse.Namespace) -> None:
    """`gen --run --shrink`: the hard verdicts grouped by coarse signature, the shortest program of
    each shrunk into case_NNNN.min.js beside it. One group is one thing to read, not one per case."""
    from .harness.client import HarnessClient
    from .harness.compare import compare_run

    with HarnessClient(quiet=True) as client:
        groups: dict[str, list[Path]] = {}
        for rec in hard:
            path = Path(rec["file"])
            v = compare_run(client.run(path.read_text(encoding="utf-8"), language_version=args.language_version,
                                       strict=args.strict, seed=1, wall_ms=args.wall_ms))
            groups.setdefault(v.coarse_signature() if v.kind == "hard" else "not hard when run again", []).append(path)
        print(f"{len(hard)} hard verdicts, {len(groups)} coarse signatures")
        for coarse, paths in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            path = min(paths, key=lambda q: q.stat().st_size)
            print(f"{len(paths):4}  {coarse}")
            if coarse == "not hard when run again":
                print(f"      {', '.join(q.name for q in paths[:8])}")
                continue
            source = path.read_text(encoding="utf-8")
            _, small, final = _shrink_one(client, source, args, budget=args.shrink_budget)
            out = path.with_name(path.stem + ".min.js")
            out.write_text(small, encoding="utf-8")
            print(f"      {len(source.splitlines())} -> {len(small.splitlines())} lines: {out}\n      {final.pretty()}")


def cmd_list(args: argparse.Namespace) -> int:
    import oxpecker.il.templates  # noqa: F401
    from .il.strategies import FAMILY_ORDER, REGISTRY, TEMPLATES

    if args.templates:
        for name in sorted(TEMPLATES):
            t = TEMPLATES[name]
            print(f"{name:28} weight {t.weight:3}  {t.doc.strip().splitlines()[0] if t.doc else ''}")
        return 0
    specs = sorted(REGISTRY.values(), key=lambda s: (FAMILY_ORDER.index(s.family) if s.family in FAMILY_ORDER else 99, s.rank, s.name))
    family = None
    for spec in specs:
        if args.family and spec.family not in args.family:
            continue
        if spec.family != family:
            family = spec.family
            print(f"\n[{family}]")
        first = spec.doc.strip().splitlines()[0] if spec.doc else ""
        ctx = "" if spec.context.name == "JAVASCRIPT" else f" ctx={spec.context.name}"
        inputs = "" if not spec.inputs else " inputs=" + ",".join(str(t) for t in spec.inputs)
        print(f"  {spec.name:30} w{spec.weight:<3}{ctx}{inputs}  {first}")
    return 0


def cmd_shrink(args: argparse.Namespace) -> int:
    """Statement-level delta debugging of a reproducer while its coarse verdict signature holds."""
    from .harness.client import HarnessClient

    path = Path(args.path)
    source = path.read_text(encoding="utf-8")
    with HarnessClient(quiet=True) as client:
        coarse, small, final = _shrink_one(client, source, args, budget=args.budget)
    if coarse is None:
        print(f"not a finding: {final.pretty()}", file=sys.stderr)
        return 1
    print(f"kept: {coarse}", file=sys.stderr)
    out = path.with_name(path.stem + ".min.js") if args.out is None else Path(args.out)
    out.write_text(small, encoding="utf-8")
    print(f"{len(source.splitlines())} -> {len(small.splitlines())} lines: {out}\n{final.pretty()}")
    return 0


def cmd_cmin(args: argparse.Namespace) -> int:
    """Minimise a corpus the way afl-cmin does (oxpecker.cmin)."""
    from .cmin import minimise
    from .harness.client import HarnessClient

    with HarnessClient(quiet=True, coverage=True) as client:
        if not client.info().get("coverage"):
            print("coverage agent not attached: the harness build must include jacocoagent.jar", file=sys.stderr)
            return 2
        s = minimise(Path(args.corpus), Path(args.out), client=client, language_version=args.language_version,
                     quiet=args.quiet)
    r = s["rebuild"]
    print(f"{s['entries']} -> {s['kept']} entries; probes: {s['probes_chosen']} chosen on, {s['covered_probes']} "
          f"covered by the kept entries alone; {s['seconds']}s, {r.get('seconds', 0)}s of it rebuilding "
          f"(median {r.get('median_ms')} ms, p90 {r.get('p90_ms')} ms); {len(s['undecodable'])} no longer "
          f"decode, {len(s['restarted'])} restarted the JVM: {args.out}")
    return 0


def cmd_related(args: argparse.Namespace) -> int:
    """Which checked-in regressions each finding probably connects to (oxpecker.related)."""
    from .harness.client import HarnessClient
    from .harness.compare import compare_run
    from .related import Fingerprint, known_index

    files = _js_files([Path(p) for p in args.paths])
    with HarnessClient(quiet=True) as client:
        index = known_index(client)
        for f in files:
            src = f.read_text(encoding="utf-8")
            run = client.run(src, language_version=args.language_version, source_name=f.name)
            v = compare_run(run)
            print(f"{f}\n  {v.pretty()[:160]}" + ("  [known signature]" if v.signature() in index.signatures else ""))
            related = index.related(Fingerprint.of(f.name, src, run, v), limit=args.limit)
            for r in related:
                print(f"  related: {r}")
            if not related:
                print("  related: none")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    from . import inspector

    options = _gen_options(args)
    out = inspector.export(Path(args.out), per_generator=args.per_generator, per_template=args.per_template,
                           seed=args.seed, options=options, language_version=args.language_version, coverage=args.coverage)
    print(f"exported to {out}\n")
    inspector.print_table(out / "metrics.json", worst=args.worst)
    return 0


def cmd_metrics(args: argparse.Namespace) -> int:
    from . import inspector
    inspector.print_table(Path(args.path) / "metrics.json", worst=args.worst)
    return 0


def cmd_fuzz(args: argparse.Namespace) -> int:
    import contextlib
    import os

    from . import crossver, findings, targets
    _without_syntax(args)
    if args.against:
        # before the generation layer loads its capability table: it draws from what both Rhinos have
        os.environ[crossver.BASELINE_ENV] = args.against
    from .fuzz import FAULT_CAP, fuzz
    from .harness.client import HarnessClient
    from .harness.compare import compare_run
    from .related import known_index

    base = crossver.baseline()
    if base and not targets.jar(base).exists():
        print(f"no harness jar for the baseline {base}: oxpecker build-harness {base}", file=sys.stderr)
        return 2
    from . import judge
    judge_findings = judge.available() if args.judge is None else args.judge
    if judge_findings and not judge.available():
        print("--judge: engine262 is not installed (npm install --prefix judge)", file=sys.stderr)
        return 2
    options = _gen_options(args)
    if args.class_compiler > 0:
        os.environ["OXPECKER_CLASS_COMPILER"] = str(args.class_compiler)     # read by the harness JVMs started below
    mode_jvms = args.workers > 1 if args.mode_jvms is None else args.mode_jvms
    if mode_jvms:
        from .harness.client import ModeClients
        own = ModeClients(quiet=True, coverage=True)
    else:
        own = HarnessClient(quiet=True, coverage=True)
    with own as client, contextlib.ExitStack() as stack:
        if not client.info().get("coverage"):
            print("coverage agent not attached: the harness build must include jacocoagent.jar", file=sys.stderr)
            return 2
        verdict = compare_run
        if base:
            client = stack.enter_context(crossver.CrossClient(client, base))
            verdict = crossver.cross_verdict
            if not args.quiet:
                print(f"comparing Rhino {client.cand_target} with {base}: a changed mode is a finding", file=sys.stderr)
        index = known_index(client, verdict=verdict)
        known = index.signatures if not args.ignore_known else set()
        summary = fuzz(corpus_dir=Path(args.corpus), options=options, iterations=args.iterations, seconds=args.seconds,
                       steps=args.steps, p_new=args.p_new, seed=args.seed, known=known, related_index=index,
                       findings_dir=Path(args.findings_dir) if args.findings_dir else findings.DEFAULT_DIR,
                       shrink_budget=args.shrink_budget, compact_budget=args.compact_budget,
                       source_shrink_budget=args.source_shrink_budget,
                       language_version=args.language_version, client=client, quiet=args.quiet,
                       max_depth=args.max_lineage_depth, verdict=verdict, judge_findings=judge_findings,
                       pipeline=args.pipeline, generators=args.workers if args.workers > 1 else 0, wall_ms=args.wall_ms,
                       shrink_process=args.workers > 1 if args.shrink_process is None else args.shrink_process,
                       rare_energy=args.rare_energy, fault_cap=FAULT_CAP if args.fault_cap is None else args.fault_cap)
    # CPU spent, now that the JVMs and the generator processes have exited and been waited for:
    # this process (picking, comparing; drawing too without --workers) and its children
    t = os.times()
    summary["cpu_seconds"] = {"python": round(t.user + t.system, 1), "children": round(t.children_user + t.children_system, 1)}
    (Path(args.corpus) / "last-run.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("signatures", "coverage")}, indent=1))
    if summary.get("coverage"):
        from . import coverage
        print(coverage.format_summary(summary["coverage"]))
    if summary["signatures"]:
        print("hard signatures seen:")
        for sig, n in sorted(summary["signatures"].items(), key=lambda kv: -kv[1]):
            print(f"  {n:4}  {sig}")
    return 0


def _add_run_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("--modes", help="comma-separated; default: the target's (interpreted,compiled, and interpreted-v2 where Rhino has it)")
    p.add_argument("--language-version", type=int, default=200, help="Rhino language version: 200=ES6, 250=ECMASCRIPT")
    p.add_argument("--wall-ms", type=int, default=5000)
    p.add_argument("--strict-java-types", action="store_true",
                   help="treat Integer-vs-Double style Java representation differences as hard findings")
    p.add_argument("-v", "--verbose", action="store_true", help="print every case, not only findings")
    p.add_argument("--coverage", action="store_true",
                   help="attach JaCoCo to the harness and report which Rhino code was reached (per template bucket)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="oxpecker", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run .js files or directories through the harness")
    r.add_argument("paths", nargs="+")
    r.add_argument("--strict", action="store_true", help="prepend \"use strict\"")
    _add_run_options(r)
    r.set_defaults(fn=cmd_run)

    c = sub.add_parser("corpus", help="replay a corpus (test262) through the harness")
    c.add_argument("corpus", choices=["test262", "rhino-jstests", "rhino-mozilla"])
    c.add_argument("--filter", help="path prefix under test262/test, e.g. language/statements/try")
    c.add_argument("--limit", type=int, help="stop after N test files")
    c.add_argument("--only-known", action="store_true", help="only files test262.properties tags per mode")
    c.add_argument("--known-divergences", action="store_true", help="list those files and exit")
    c.add_argument("--no-strict-variants", action="store_true", help="run only the sloppy variant")
    c.add_argument("-o", "--out", help="directory for results.jsonl and finding sources")
    _add_run_options(c)
    c.set_defaults(fn=cmd_corpus)
    c.set_defaults(language_version=250, strict=False)

    d = sub.add_parser("diff", help="run one file and show where the modes first differ, per field")
    d.add_argument("path")
    d.add_argument("--strict", action="store_true")
    d.add_argument("--context", type=int, default=60, help="characters of context around the first difference")
    _add_run_options(d)
    d.set_defaults(fn=cmd_diff)

    g = sub.add_parser("gen", help="generate programs into a directory (and optionally run them)")
    g.add_argument("-o", "--out", required=True, help="output directory")
    g.add_argument("-n", "--count", type=int, default=20)
    g.add_argument("--seed", type=int, default=0, help="seed of the first case; case k uses seed+k")
    g.add_argument("--template", help="one template only (see `oxpecker list --templates`)")
    g.add_argument("--family", action="append", help="restrict the pools to a family (repeatable)")
    g.add_argument("--generator", action="append", help="restrict the pools to a generator (repeatable)")
    g.add_argument("--without", action="append", help="disable a toggle: let, generators, for-of, destructuring, spread, continuations, with, eval")
    g.add_argument("--without-syntax", action="append", metavar="KEY",
                   help="draw as if the target did not parse this form (a syntax key of the capability table, e.g. pattern-default; repeatable)")
    g.add_argument("--max-statements", type=int)
    g.add_argument("--max-depth", type=int)
    g.add_argument("--strict", action="store_true", help="generate strict-mode programs")
    g.add_argument("--evolve", type=int, default=0, metavar="K", help="write the end of a K-step mutation lineage per case")
    g.add_argument("--run", action="store_true", help="run the written cases through the harness")
    g.add_argument("--shrink", action="store_true",
                   help="with --run: group the hard verdicts by coarse signature and shrink the shortest program of each (case_NNNN.min.js)")
    g.add_argument("--shrink-budget", type=int, default=300, help="harness runs to spend on each shrink")
    _add_run_options(g)
    g.set_defaults(fn=cmd_gen)

    fz = sub.add_parser("fuzz", help="the differential-testing loop: lineages, a coverage corpus, shrunk findings")
    fz.add_argument("-o", "--corpus", required=True, help="corpus directory (corpus.jsonl, coverage.exec); resumed if present")
    fz.add_argument("-n", "--iterations", type=int, help="stop after N runs")
    fz.add_argument("--seconds", type=float, help="stop after this many seconds")
    fz.add_argument("--steps", type=int, default=5, help="mutation steps per round at most: a fresh lineage or one extension (Fuzzilli: 5)")
    fz.add_argument("--max-lineage-depth", type=int, default=20, help="safety cap on a lineage's depth (mutation steps) over all extension rounds")
    fz.add_argument("--p-new", type=float, default=0.2, help="probability of a fresh lineage instead of extending a corpus entry")
    fz.add_argument("--seed", type=int)
    fz.add_argument("--shrink-budget", type=int, default=150, help="harness runs Hypothesis may spend shrinking one finding")
    fz.add_argument("--compact-budget", type=int, default=0, help="runs spent shrinking each new corpus entry while it still reaches its probes (0 = off)")
    fz.add_argument("--source-shrink-budget", type=int, default=300, help="runs spent on statement-level shrinking of each finding after Hypothesis (0 = off)")
    fz.add_argument("--findings-dir", help="where findings are recorded (default tests/findings)")
    fz.add_argument("--against", metavar="TARGET",
                    help="also run every program on this Rhino target (OXPECKER_RHINO_BASELINE): a mode whose outcome changed is a finding")
    fz.add_argument("--judge", action=argparse.BooleanOptionalAction, default=None,
                    help="judge each new finding on engine262 (default: when judge/ is installed)")
    fz.add_argument("--ignore-known", action="store_true", help="shrink and record findings whose signature a regression already has")
    fz.add_argument("--family", action="append")
    fz.add_argument("--generator", action="append")
    fz.add_argument("--without", action="append", help="disable a toggle")
    fz.add_argument("--without-syntax", action="append", metavar="KEY",
                    help="draw as if the target did not parse this form (a syntax key of the capability table; repeatable)")
    fz.add_argument("--max-statements", type=int)
    fz.add_argument("--max-depth", type=int)
    fz.add_argument("--strict", action="store_true")
    fz.add_argument("--language-version", type=int, default=200)
    fz.add_argument("-q", "--quiet", action="store_true")
    fz.add_argument("--workers", type=int, default=1, metavar="N",
                    help="draw the programs in N generator processes; this one picks parents, runs them in the one JVM, "
                         "judges and keeps the corpus (drawing is the slow, single-threaded half of the loop)")
    fz.add_argument("--wall-ms", type=int, default=1500,
                    help="a mode's time limit; past it the run counts as timed out (default 1500; oxpecker run and diff use 5000)")
    fz.add_argument("--class-compiler", type=int, default=0, metavar="N",
                    help="compile one compiled-mode program in N through ClassCompiler and class files, chosen by the "
                         "hash of its source (sets OXPECKER_CLASS_COMPILER for the harness JVMs; 0: none)")
    fz.add_argument("--rare-energy", action=argparse.BooleanOptionalAction, default=True,
                    help="extend more often the corpus entries that found coverage in Rhino classes few entries found any in "
                         "(fuzz.Rarity); on by default")
    fz.add_argument("--fault-cap", type=int, metavar="N",
                    help="shrink at most N new findings per coarse signature of a crash or a thrown error in a run; "
                         "later ones are recorded as found and counted (default 3; 0: no cap)")
    fz.add_argument("--shrink-process", action=argparse.BooleanOptionalAction, default=None,
                    help="shrink and record new findings in a process of their own, with its own JVM, while the loop "
                         "goes on (default: with --workers)")
    fz.add_argument("--mode-jvms", action=argparse.BooleanOptionalAction, default=None,
                    help="one JVM per mode, run at once, instead of one JVM running the modes in turn (default: with --workers)")
    fz.add_argument("--pipeline", action=argparse.BooleanOptionalAction, default=True,
                    help="without --workers: draw the next program while the current one runs (default: on)")
    fz.set_defaults(fn=cmd_fuzz)

    sh = sub.add_parser("shrink", help="statement-level shrinking of a reproducer while its coarse verdict holds")
    sh.add_argument("path")
    sh.add_argument("-o", "--out", help="output file (default <stem>.min.js next to the input)")
    sh.add_argument("--budget", type=int, default=300, help="harness runs to spend")
    sh.add_argument("--strict", action="store_true")
    sh.add_argument("--language-version", type=int, default=200)
    sh.add_argument("--wall-ms", type=int, default=5000)
    sh.set_defaults(fn=cmd_shrink)

    cm = sub.add_parser("cmin", help="minimise a corpus: the smallest entry per coverage probe (afl-cmin)")
    cm.add_argument("corpus", help="corpus directory to minimise")
    cm.add_argument("-o", "--out", required=True, help="new corpus directory")
    cm.add_argument("--language-version", type=int, default=200)
    cm.add_argument("-q", "--quiet", action="store_true")
    cm.set_defaults(fn=cmd_cmin)

    rl = sub.add_parser("related", help="which checked-in regressions each finding probably connects to")
    rl.add_argument("paths", nargs="+")
    rl.add_argument("--limit", type=int, default=3)
    rl.add_argument("--language-version", type=int, default=200)
    rl.set_defaults(fn=cmd_related)

    ex = sub.add_parser("export", help="sample every generator and template, run them, write a run directory for the UI")
    ex.add_argument("-o", "--out", default="ui/data", help="run directories go under here (default ui/data)")
    ex.add_argument("--per-generator", type=int, default=20)
    ex.add_argument("--per-template", type=int, default=20)
    ex.add_argument("--seed", type=int, default=0)
    ex.add_argument("--worst", type=int, help="print only the N worst rows of the quality table")
    ex.add_argument("--coverage", action="store_true", help="attach JaCoCo and write coverage.json per focus")
    ex.add_argument("--family", action="append")
    ex.add_argument("--generator", action="append")
    ex.add_argument("--without", action="append", help="disable a toggle")
    ex.add_argument("--max-statements", type=int)
    ex.add_argument("--max-depth", type=int)
    ex.add_argument("--strict", action="store_true")
    ex.add_argument("--language-version", type=int, default=200)
    ex.set_defaults(fn=cmd_export)

    me = sub.add_parser("metrics", help="print the quality table of an exported run")
    me.add_argument("path", help="the run directory (ui/data/<run-id>)")
    me.add_argument("--worst", type=int)
    me.set_defaults(fn=cmd_metrics)

    ls = sub.add_parser("list", help="list the registered generators (or templates)")
    ls.add_argument("--family", action="append")
    ls.add_argument("--templates", action="store_true")
    ls.set_defaults(fn=cmd_list)

    pr = sub.add_parser("probe", help="probe Rhino's builtins/syntax and refresh the environment model")
    pr.add_argument("--language-version", type=int, default=250)
    pr.set_defaults(fn=cmd_probe)
    pr.add_argument("--target", help="Rhino target to probe (default: OXPECKER_RHINO or the registry's default)")

    bh = sub.add_parser("build-harness", help="build the harness jar of Rhino targets (rhino-targets.toml)")
    bh.add_argument("names", nargs="*", help="targets to build (default: all)")
    bh.set_defaults(fn=cmd_build_harness)

    cv = sub.add_parser("coverage", help="how much of Rhino a fuzzing run covered, and whether it had plateaued")
    cv.add_argument("run", help="a run directory (runs/NAME) or a corpus directory")
    cv.add_argument("--no-curve", dest="curve", action="store_false", help="do not print the curve")
    cv.add_argument("--packages", type=int, default=8, help="packages to list, largest first")
    cv.add_argument("--missed", type=int, default=15, help="classes with the most lines never run to list")
    cv.add_argument("--no-analyse", dest="analyse", action="store_false",
                    help="do not start a harness to analyse coverage.exec when the run recorded no line/branch counts")
    cv.add_argument("--methods", metavar="CLASS[,CLASS...]",
                    help="instead of the summary: these classes' methods by lines never run (names as --missed prints "
                         "them: ScriptRuntime, regexp.NativeRegExp); analysed from coverage.exec by harness-java/tools/MethodCoverage.java")
    cv.add_argument("--lines", metavar="CLASS[:METHOD,...]",
                    help="instead of the summary: the lines of these methods of one class the run never reached (!) or "
                         "ran in part (~), with the source of a git target (build/rhino/TARGET); every method when none is named")
    cv.add_argument("--lines-context", type=int, default=2, help="with --lines: source lines shown around a marked one")
    cv.add_argument("--methods-min", type=int, default=3, help="with --methods: hide methods with fewer lines missed")
    cv.add_argument("--methods-limit", type=int, default=0, help="with --methods: at most N methods per class (0: all)")
    cv.set_defaults(fn=cmd_coverage)

    jd = sub.add_parser("judge", help="which side of a finding agrees with the spec: Rhino vs engine262")
    jd.add_argument("paths", nargs="+")
    jd.add_argument("--against", metavar="TARGET", help="judge a cross-version difference against this Rhino target")
    jd.add_argument("--strict", action="store_true")
    jd.add_argument("--language-version", type=int, default=200)
    jd.add_argument("-v", "--verbose", action="store_true", help="print engine262's outcome")
    jd.set_defaults(fn=cmd_judge)

    xv = sub.add_parser("xver", help="each file's verdict on several Rhino targets, and what changed")
    xv.add_argument("paths", nargs="+", help=".js files or directories")
    xv.add_argument("--targets", help="comma-separated, the first is the baseline (default: every built target)")
    xv.add_argument("--language-version", type=int, default=200)
    xv.add_argument("--headers", action="store_true",
                    help="print the // oxpecker-expect[NAME]: lines a file needs to match what it does now")
    xv.add_argument("--write-headers", action="store_true",
                    help="... and prepend them to the file (after a deliberate target bump or a new target)")
    xv.add_argument("-v", "--verbose", action="store_true", help="print each verdict")
    xv.set_defaults(fn=cmd_xver)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
