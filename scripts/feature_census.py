"""How often language and library features appear in generated programs.

Usage: .venv/bin/python scripts/feature_census.py PATH... [--json] [--top N]

Each PATH is one of
- a run's findings directory (it holds java-types.jsonl, hard.jsonl or soft.jsonl, one JSON object
  per line with a "source" string; the hard-*.js files next to them repeat those programs and are
  not read again),
- a directory of .js files (recursive),
- a single .js file or a .jsonl file of {"source": ...} lines,
- a run's corpus directory (it holds corpus.jsonl): the programs are rebuilt by replaying the
  lineages, as scripts/corpus_sources.py does, which takes a while on a large corpus.

Prints the number of programs and their mean size; per feature the share of programs having it and
its mean occurrences per program; method calls per program by receiver variable prefix (generated
variables are named by type: o1 object, arr2 array, s3 string, n4 number, f5 function, ...); the
commonest prefix.method pairs; constructions (`new X(`) per program, those of a generated
variable (new f12() under its prefix, f#; --top limits both lists. --json prints the same as JSON.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterator

LOGS = ("java-types.jsonl", "hard.jsonl", "soft.jsonl")

FEATURES = {
    "regex literal": r"= /[^/*\n][^\n]*?/[a-z]*;",
    "regex literal as an argument": r"\((?:[^()\n]*, )?/[^/*\n][^\n]*?/[a-z]*[,)]",
    ".replace/.replaceAll/.match/.matchAll/.search/.split call": r"\.(replace|replaceAll|match|matchAll|search|split)\(",
    ".exec/.test call": r"\.(exec|test)\(",
    "new RegExp / RegExp(": r"\bRegExp\(",
    "new Promise(": r"new Promise\(",
    "Promise.resolve/reject/all/race/...": r"\bPromise\.(resolve|reject|all|allSettled|race|any)\(",
    ".then/.catch/.finally call": r"\.(then|catch|finally)\(",
    "new DataView(": r"new DataView\(",
    "new ArrayBuffer(": r"new ArrayBuffer\(",
    ".getInt8/.setFloat64/... (DataView accessor)": r"\.(get|set)(Int|Uint|Float|BigInt|BigUint)\d+\(",
    "new Date(": r"new Date\(",
    "Date method (.getX/.setX/.toXString)": r"\.(get|set)(UTC)?(Date|Day|FullYear|Hours|Milliseconds|Minutes|Month|Seconds|Time|TimezoneOffset|Year)\(|\.to(ISO|UTC|GMT|Date|Time|Locale\w*)String\(",
    "JSON.parse/stringify": r"\bJSON\.(parse|stringify)\(",
    "new Proxy(": r"new Proxy\(",
    "Symbol.iterator / for-of": r"Symbol\.iterator|for \([^;\n]* of ",
    "eval(": r"\beval\(",
    "String method beyond the typed ones": r"\.(normalize|localeCompare|padEnd|trimStart|trimEnd|codePointAt|at|substr|anchor|big|blink|bold|fixed|link|small|strike|sub|sup|toLocaleUpperCase|toLocaleLowerCase|isWellFormed|toWellFormed)\(",
    "label/break/continue": r"\b(break|continue) L\d+",
    "try/catch": r"\bcatch \(",
    "with (": r"\bwith \(",
    "switch (": r"\bswitch \(",
    "generator function": r"function\*",
    "getter/setter": r"\b(get|set) \w+\(",
    "template literal": r"`",
    "destructuring": r"(var|let|const) [\[{]",
    "default value inside a pattern": r"(var|let|const) [\[{][^;\n]*: ?[\[{\w]* = [^;\n]*[\]}] = |(var|let|const) \[[^;\n]*\w = [^;\n]*\] = ",
    "default parameter value": r"function\*? ?\w* ?\([^()\n]*\w = |\(\w+ = [^()\n]*\) =>",
    "destructured parameter": r"function\*? ?\w* ?\((?:[^()\n]*, )?[\[{]|= \((?:[^()\n]*, )?[\[{][^()\n]*\) =>",
    "spread/rest": r"\.\.\.",
    "delete": r"\bdelete ",
    "instanceof": r" instanceof ",
    "typeof": r"\btypeof ",
    "in operator": r" in \w",
    "new.target": r"new\.target",
    "arguments": r"\barguments\b",
    "comma/void": r"\bvoid ",
    "exponent **": r"\*\*",
    "optional chaining": r"\?\.",
    "nullish ??": r"\?\?",
    "do-while": r"\bdo \{",
    "for-in": r"for \([^;\n]* in ",
    "throw": r"\bthrow ",
    "finally": r"\bfinally \{",
}
CALL = re.compile(r"\b([a-zA-Z]+?)\d+\.([A-Za-z_]\w*)\(")
NEW = re.compile(r"new ([A-Za-z_]\w*)\(")


def _jsonl_sources(path: Path) -> Iterator[str]:
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.strip():
            src = json.loads(ln).get("source")
            if isinstance(src, str):
                yield src


def _corpus_sources(path: Path) -> Iterator[str]:
    from oxpecker.cmin import _lineages_depth_first
    from oxpecker.fuzz import Corpus
    from oxpecker.il.options import GenOptions
    for _, lineage, _, _ in _lineages_depth_first(Corpus(path), GenOptions(), 5):
        if lineage is not None:
            yield lineage.source


def sources(path: Path) -> Iterator[str]:
    if path.is_dir():
        logs = [path / n for n in LOGS if (path / n).exists()]
        if logs:
            for log in logs:
                yield from _jsonl_sources(log)
        elif (path / "corpus.jsonl").exists():
            yield from _corpus_sources(path)
        else:
            for f in sorted(path.rglob("*.js")):
                yield f.read_text(encoding="utf-8", errors="replace")
    elif path.suffix == ".jsonl":
        yield from _jsonl_sources(path)
    else:
        yield path.read_text(encoding="utf-8", errors="replace")


def census(srcs: list[str], top: int = 40) -> dict:
    n = len(srcs)
    per = lambda x: round(x / n, 3) if n else 0.0
    by_prefix, by_pair, news = Counter(), Counter(), Counter()
    for s in srcs:
        for prefix, method in CALL.findall(s):
            by_prefix[prefix] += 1
            by_pair[f"{prefix}.{method}"] += 1
        # a constructor held in a generated variable (new f12(...)) counts under its prefix, "f#"
        news.update(re.sub(r"^([a-z]+)\d+$", r"\1#", c) for c in NEW.findall(s))
    features = {}
    for label, pat in FEATURES.items():
        rx = re.compile(pat)
        counts = [len(rx.findall(s)) for s in srcs]
        features[label] = {"share": per(sum(1 for c in counts if c)), "per_program": per(sum(counts))}
    return {"programs": n,
            "mean_chars": sum(map(len, srcs)) // n if n else 0,
            "mean_lines": round(sum(s.count("\n") + 1 for s in srcs) / n, 1) if n else 0,
            "features": features,
            "calls_per_program_by_receiver_prefix": {k: per(v) for k, v in by_prefix.most_common()},
            "commonest_calls": [[k, v, per(v)] for k, v in by_pair.most_common(top)],
            "constructions_per_program": {k: per(v) for k, v in news.most_common(top)}}


def render(c: dict) -> str:
    out = [f"{c['programs']} programs, mean {c['mean_chars']} chars, {c['mean_lines']} lines", "",
           f"{'feature':58s} {'% of programs':>13s} {'per program':>12s}"]
    for label, f in sorted(c["features"].items(), key=lambda kv: -kv[1]["share"]):
        out.append(f"{label:58s} {100 * f['share']:12.1f}% {f['per_program']:12.2f}")
    out += ["", "method calls per program by receiver prefix:"]
    out += [f"  {k:8s} {v:8.3f}" for k, v in c["calls_per_program_by_receiver_prefix"].items()]
    out += ["", f"{len(c['commonest_calls'])} commonest prefix.method pairs (total, per program):"]
    out += [f"  {k:28s} {v:8d} {p:8.3f}" for k, v, p in c["commonest_calls"]]
    out += ["", "constructions (new X(...)) per program:"]
    out += [f"  {k:20s} {v:8.3f}" for k, v in c["constructions_per_program"].items()]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+", type=Path, help="findings dir, directory of .js files, corpus dir, .js or .jsonl file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--top", type=int, default=40, help="prefix.method pairs to list")
    args = ap.parse_args()
    missing = [p for p in args.paths if not p.exists()]
    if missing:
        print(f"no such path: {missing[0]}", file=sys.stderr)
        return 2
    srcs = [s for p in args.paths for s in sources(p)]
    c = census(srcs, args.top)
    print(json.dumps(c, indent=1) if args.json else render(c))
    return 0


if __name__ == "__main__":
    sys.exit(main())
