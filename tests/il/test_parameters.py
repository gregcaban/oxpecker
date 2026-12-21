"""Parameter lists beyond plain names (oxpecker/il/generators/calls.py, `parameters`): default
values, destructuring patterns with default values and computed keys inside them, and the richer
patterns of the destructuring generators (strategies.binding_pattern). The hour-long campaign of
2026-12-08 parsed none of them: `oxpecker coverage RUN --lines Parser:parseFunctionParams`."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import ops as O
from oxpecker.il.analysis import analyse, verify
from oxpecker.il.builder import Builder
from oxpecker.il.environment import Keys
from oxpecker.il.lift import LiftOptions, lift
from oxpecker.il.ops import ArrayElement, ArrayPattern, Binding, ObjectPattern, ObjectProperty, Parameters, PropertyTarget
from oxpecker.il.strategies import generate
from oxpecker.il.types import ANY, ARRAY, NUMBER, OBJECT, ParamMode


def js(b: Builder) -> list[str]:
    return [ln.strip() for ln in lift(b.finish(), LiftOptions(probes=False, comments=False)).splitlines() if ln.strip()]


def a_function(b: Builder):
    """function (p, [q, r = <n>] = <arr>, {PI: s, [<key>]: t, ...u}, v = <n>, ...w) {}"""
    n = b.declare(b.load_int(7))
    arr = b.declare(b.create_int_array([1, 2]))
    key = b.declare(b.load_string("E"))
    first = ArrayPattern((ArrayElement(Binding()), ArrayElement(Binding(), has_default=True)))
    second = ObjectPattern((ObjectProperty(Keys.PI, Binding()), ObjectProperty(None, Binding())), has_rest=True)
    params = Parameters(5, has_rest=True, default_indices=(1, 3), destructuring=((1, first), (2, second)))
    # inputs in parameter order: the first pattern's default value, that parameter's own default, the
    # second pattern's computed key, the fourth parameter's default
    with b.plain_function(params, types=[NUMBER, ARRAY, OBJECT, NUMBER, ANY], defaults=[n, arr, key, n]) as (f, inner):
        pass
    return f, inner, params


def test_patterns_and_defaults_lift_in_parameter_order():
    b = Builder()
    f, inner, params = a_function(b)
    assert params.num_inputs == 4 and params.num_bindings == 8 and len(inner) == 8
    text = js(b)
    assert text[3] == "var f6 = function (p7, [p8, p9 = n1] = arr3, {PI: p10, [s5]: p11, ...p12}, p13 = n1, ...p14) {", text[3]


def test_bindings_of_a_pattern_are_untyped_and_trailing_defaults_are_optional():
    b = Builder()
    f, inner, _ = a_function(b)
    code = b.finish()
    verify(code)
    an = analyse(code)
    sig = an.type_at(len(code) - 1, f).signature
    assert [q.mode for q in sig.params] == [ParamMode.PLAIN, ParamMode.PLAIN, ParamMode.PLAIN, ParamMode.OPT, ParamMode.REST]
    assert [q.type for q in sig.params][:4] == [NUMBER, ARRAY, OBJECT, NUMBER]
    begin = next(k for k, i in enumerate(code) if isinstance(i.op, O.BeginPlainFunction))
    types = [an.type_at(begin + 1, v) for v in inner]
    assert types[0] == NUMBER and types[1:6] == [ANY] * 5 and types[6] == NUMBER and types[7] == ARRAY


def test_a_default_in_the_middle_is_not_optional():
    b = Builder()
    n = b.declare(b.load_int(1))
    with b.plain_function(Parameters(3, default_indices=(0, 2)), defaults=[n, n]) as (f, _):
        pass
    code = b.finish()
    sig = analyse(code).type_at(len(code) - 1, f).signature
    assert [q.mode for q in sig.params] == [ParamMode.PLAIN, ParamMode.PLAIN, ParamMode.OPT]


def test_a_parameter_pattern_declares_names_only():
    member = ArrayPattern((ArrayElement(PropertyTarget(Keys.PI)),))
    with pytest.raises(ValueError, match="declares names"):
        Parameters(1, destructuring=((0, member),))
    with pytest.raises(ValueError, match="rest parameter"):
        Parameters(2, has_rest=True, destructuring=((1, ArrayPattern((ArrayElement(Binding()),))),))
    assert O.declares_only(ObjectPattern((ObjectProperty(None, ArrayPattern((ArrayElement(None),), rest=Binding())),)))


def census(n: int) -> Counter[str]:
    seen: Counter[str] = Counter()

    def pattern(p, where: str) -> None:
        targets = [q.target for q in p.properties] if isinstance(p, ObjectPattern) else [e.target for e in p.elements]
        entries = p.properties if isinstance(p, ObjectPattern) else [e for e in p.elements if e.target is not None]
        seen[where + " default inside"] += any(e.has_default for e in entries)
        seen[where + " computed key"] += isinstance(p, ObjectPattern) and any(q.key is None for q in p.properties)
        seen[where + " nested"] += any(isinstance(t, (ObjectPattern, ArrayPattern)) for t in targets)
        seen[where + " hole"] += isinstance(p, ArrayPattern) and any(e.target is None for e in p.elements)

    for seed in range(n):
        for i in generate(seed).code:
            params = getattr(i.op, "parameters", None)
            if isinstance(i.op, O.FUNCTION_BEGINS) and params is not None:
                seen["default parameter"] += bool(params.default_indices)
                seen["destructured parameter"] += bool(params.destructuring)
                seen["destructured parameter with a default"] += any(k in params.default_indices for k, _ in params.destructuring)
                seen["arrow with a default or a pattern"] += isinstance(i.op, O.BeginArrowFunction) and bool(
                    params.default_indices or params.destructuring)
                for _, p in params.destructuring:
                    pattern(p, "parameter pattern:")
            elif isinstance(i.op, O.Destruct):
                pattern(i.op.pattern, "declaration:")
    return seen


def test_whole_programs_hold_the_parameter_forms_and_the_richer_patterns():
    seen = census(300)
    for name, least in (("default parameter", 50), ("destructured parameter", 25), ("destructured parameter with a default", 15),
                        ("arrow with a default or a pattern", 1), ("parameter pattern: default inside", 12),
                        ("parameter pattern: nested", 4), ("declaration: default inside", 3), ("declaration: nested", 2)):
        assert seen[name] >= least, (name, seen[name], dict(seen))


@pytest.mark.slow
def test_programs_with_these_parameter_lists_parse_and_mostly_complete(harness):
    """Each drawn form asked the capability table first, so no program is a SyntaxError; and a
    pattern in a parameter list must not turn most calls into a TypeError."""
    statuses: Counter[str] = Counter()
    for seed in range(400):
        g = generate(seed)
        if not any(isinstance(i.op, O.FUNCTION_BEGINS) and (i.op.parameters.default_indices or i.op.parameters.destructuring)
                   for i in g.code):
            continue
        out = harness.run(g.source, modes=("interpreted",), wall_ms=3000).results["interpreted"]
        statuses[out.status] += 1
        assert out.status != "syntax", (seed, out.thrown, g.plain_source)
        if sum(statuses.values()) == 40:
            break
    # 600 seeds complete 66 % of the time with these forms drawn and 64 % with them switched off (2026-12-21)
    assert sum(statuses.values()) == 40 and statuses["ok"] >= 14, statuses
