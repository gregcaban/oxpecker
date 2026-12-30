"""What the generators never draw, counted in the IL and not in Rhino's coverage.

Usage: .venv/bin/python scripts/il_census.py [-n PROGRAMS] [--lineages M] [--json] [--rare K]

Over PROGRAMS generated programs (seeds 0 to PROGRAMS-1; default 600) and M four-step mutation
lineages (default PROGRAMS/4), counts

- every operation class of oxpecker/il/ops.py,
- every value of every field of an operation that is a boolean or an enum,
- the kinds of target in the patterns of the destructuring operations and of parameter lists,
- whether an operation that may carry a pattern (a for-of head, a catch clause) has none, an object
  pattern or an array pattern,

and prints what is at zero and what was seen K times or fewer (default 5). No Rhino is run: it
takes about two minutes for 600 programs and is the same on every target but for the forms the
target's capability table switches off.

A zero is a question, not a defect: an operation may be switched off on purpose (the spread calls
on a Rhino that crashes on them) or wait for a generator. tests/il/test_il_census.py holds the
list of zeros that are accepted, each with its reason, and fails on any other.
"""

from __future__ import annotations

import argparse
import dataclasses
import inspect
import json
import sys
from collections import Counter
from enum import Enum
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import oxpecker.il.templates  # noqa: E402,F401  (registers the generators)
from oxpecker.il import ops as O  # noqa: E402
from oxpecker.il.mutate import lineage  # noqa: E402
from oxpecker.il.strategies import generate  # noqa: E402

OPTIONAL_PATTERN = (O.BeginForEachLoop, O.BeginCatch)      # a `pattern` field that may be None
PATTERN_TARGETS = ("Binding", "ObjectPattern", "ArrayPattern", "PropertyTarget", "ElementTarget", "ComputedTarget")


def operation_classes() -> list[type]:
    return sorted((c for _, c in inspect.getmembers(O, inspect.isclass)
                   if issubclass(c, O.Operation) and c is not O.Operation and not inspect.isabstract(c)
                   and dataclasses.is_dataclass(c)), key=lambda c: c.__name__)


def _domain(annotation: Any) -> list[Any] | None:
    """The values of a field that is a boolean or an enum, from its annotation (a string here)."""
    name = str(annotation).split("|")[0].strip()
    if name == "bool":
        return [False, True]
    cls = getattr(O, name, None)
    return list(cls) if inspect.isclass(cls) and issubclass(cls, Enum) else None


def _targets(pattern: Any, where: str, counts: Counter) -> None:
    entries = pattern.properties if isinstance(pattern, O.ObjectPattern) else \
        list(pattern.elements) + ([O.ArrayElement(pattern.rest)] if pattern.rest else [])
    for e in entries:
        t = getattr(e, "target", None)
        if t is None:
            continue
        counts[f"{where}/{type(t).__name__}"] += 1
        if isinstance(t, (O.ObjectPattern, O.ArrayPattern)):
            _targets(t, where, counts)


def census(programs: int = 600, lineages: int | None = None) -> dict[str, Any]:
    """{"instructions": n, "classes": {name: count}, "fields": {"Class.field=VALUE": count},
    "pattern_targets": {"Operation/TargetKind": count}}, zeros included."""
    classes = operation_classes()
    seen: Counter[str] = Counter({c.__name__: 0 for c in classes})
    fields: Counter[str] = Counter()
    for c in classes:
        for f in dataclasses.fields(c):
            for v in _domain(f.type) or ():
                fields[f"{c.__name__}.{f.name}={getattr(v, 'name', v)}"] = 0
    targets: Counter[str] = Counter({f"{w}/{t}": 0 for w in ("Destruct", "DestructAndReassign") for t in PATTERN_TARGETS})
    for c in OPTIONAL_PATTERN:
        for shape in ("NONE", "ObjectPattern", "ArrayPattern"):
            fields[f"{c.__name__}.pattern={shape}"] = 0

    def count(code) -> None:
        for i in code:
            op = i.op
            seen[type(op).__name__] += 1
            for f in dataclasses.fields(op):
                v = getattr(op, f.name)
                if isinstance(v, (bool, Enum)):
                    key = f"{type(op).__name__}.{f.name}={getattr(v, 'name', v)}"
                    if key in fields:
                        fields[key] += 1
            if isinstance(op, OPTIONAL_PATTERN):
                fields[f"{type(op).__name__}.pattern={'NONE' if op.pattern is None else type(op.pattern).__name__}"] += 1
            if isinstance(op, (O.Destruct, O.DestructAndReassign)):
                _targets(op.pattern, type(op).__name__, targets)

    for seed in range(programs):
        count(generate(seed).code)
    for seed in range(programs // 4 if lineages is None else lineages):
        count(lineage(seed, steps=4).code)
    return {"programs": programs, "instructions": sum(seen.values()), "classes": dict(seen), "fields": dict(fields),
            "pattern_targets": dict(targets)}


def zeros(c: dict[str, Any]) -> list[str]:
    """What was never seen: class names, `Class.field=VALUE` and `pattern:Operation/TargetKind`.
    A field value of a class that was itself never seen is not listed beside the class."""
    never = sorted(k for k, n in c["classes"].items() if n == 0)
    never += sorted(k for k, n in c["fields"].items() if n == 0 and c["classes"][k.split(".")[0]] > 0)
    never += sorted(f"pattern:{k}" for k, n in c["pattern_targets"].items() if n == 0)
    return never


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-n", "--programs", type=int, default=600)
    ap.add_argument("--lineages", type=int)
    ap.add_argument("--rare", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    c = census(args.programs, args.lineages)
    if args.json:
        print(json.dumps({**c, "zeros": zeros(c)}, indent=1))
        return
    print(f"{len(c['classes'])} operation classes, {c['instructions']} instructions in {c['programs']} programs and their lineages")
    z = zeros(c)
    print(f"never drawn ({len(z)}):")
    for k in z:
        print(f"  {k}")
    rare = sorted((n, k) for group in ("classes", "fields", "pattern_targets") for k, n in c[group].items() if 0 < n <= args.rare)
    print(f"drawn {args.rare} times or fewer ({len(rare)}):")
    for n, k in rare:
        print(f"  {n:3}  {k}")


if __name__ == "__main__":
    main()
