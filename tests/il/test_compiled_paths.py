"""Constructs the line-level coverage report showed the compiler never generated code for in an
hour (`oxpecker coverage RUN --lines optimizer.BodyCodegen:visitIncDec,visitSetVar,...`):
assignments to a `const`, array literals with empty slots (beside spreads too), what a
direct-call target does with a parameter it uses as a number, the optional call of eval."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import ops as O
from oxpecker.il.analysis import InvalidProgram, analyse, verify
from oxpecker.il.builder import Builder
from oxpecker.il.lift import LiftOptions, lift
from oxpecker.il.ops import BinaryOperator as B
from oxpecker.il.ops import DeclarationKind as DK
from oxpecker.il.ops import UnaryOperator as U
from oxpecker.il.strategies import REGISTRY, generate, run_generator
from oxpecker.il.types import NUMERIC, UNDEFINED


def js(b: Builder) -> list[str]:
    return [ln.strip() for ln in lift(b.finish(), LiftOptions(probes=False, comments=False)).splitlines() if ln.strip()]


def test_holes_are_slots_of_the_literal_and_a_last_one_has_its_own_comma():
    b = Builder()
    x, y = b.declare(b.load_int(1)), b.declare(b.load_int(2))
    b.declare(b.create_array([x, y], holes=(1,)))
    b.declare(b.create_array([x], holes=(0, 2)))
    b.declare(b.create_array([], holes=(0,)))
    b.declare(b.create_array_spread([x, y], [False, True], holes=(1, 3)))
    text = js(b)
    assert [ln.split(" = ", 1)[1] for ln in text[2:]] == ["[n1, , n3];", "[, n1, ,];", "[,];", "[n1, , ...n3, ,];"]
    assert O.array_slots((1, 3), 2) == [0, None, 1, None]


def test_holes_must_be_sorted_slots_within_the_literal():
    for holes, elements in (((1, 0), 2), ((0, 0), 2), ((3,), 2), ((-1,), 1)):
        with pytest.raises(ValueError, match="holes"):
            O.CreateArray(elements, holes)
    O.CreateArrayWithSpread((True,), (0, 2))


def test_an_array_with_a_hole_may_hold_undefined():
    b = Builder()
    arr = b.declare(b.create_array([b.load_int(1)], holes=(0,)))
    code = b.finish()
    assert analyse(code).type_at(len(code) - 1, arr).element.MayBe(UNDEFINED)


def test_assignments_to_a_const_lift_as_the_assignment_they_are():
    b = Builder()
    c = b.declare(b.load_int(1), DK.CONST)
    v = b.declare(b.load_int(2), DK.VAR)
    b.assign_const(c, v)
    b.assign_const(c, v, B.ADD)
    b.increment_const(c, U.PRE_DEC)
    r = b.declare(b.increment_const(c, U.POST_INC), DK.VAR)
    code = b.finish()
    verify(code)
    assert analyse(code).type_at(len(code) - 1, r).Is(NUMERIC)
    assert js(b)[2:] == ["n1 = n3;", "n1 += n3;", "--n1;", "var v6 = n1++;"]


def test_a_const_assignment_names_a_const_and_the_others_never_do():
    b = Builder()
    v = b.declare(b.load_int(2), DK.VAR)
    b.assign_const(v, v)
    with pytest.raises(InvalidProgram, match="is not a const"):
        verify(b.finish())
    b = Builder()
    v = b.declare(b.load_int(2), DK.LET)
    b.increment_const(v, U.POST_INC)
    with pytest.raises(InvalidProgram, match="is not a const"):
        verify(b.finish())
    b = Builder()
    c = b.declare(b.load_int(1), DK.CONST)
    b.reassign(c, c)
    with pytest.raises(InvalidProgram, match="is not assignable"):
        verify(b.finish())
    with pytest.raises(ValueError):
        O.IncrementConst(U.MINUS)


EMITS = {
    "const_assignment": (O.AssignConst, O.IncrementConst),
    "direct_call_number_parameter": (O.BeginPlainFunction, O.CallFunction),
    "array_holes": (O.CreateArray,),
}


@pytest.mark.parametrize("name", sorted(EMITS))
def test_generator_emits_its_operation(name):
    assert name in REGISTRY
    for seed in range(30):
        s = run_generator(name, seed)
        assert any(isinstance(i.op, EMITS[name]) for i in s.emitted), (name, seed, s.js)
    if name == "array_holes":
        assert all(any(isinstance(i.op, O.CreateArray) and i.op.holes for i in run_generator(name, seed).emitted) for seed in range(30))


def test_every_form_of_a_const_assignment_is_drawn():
    seen: Counter[str] = Counter()
    for seed in range(60):
        for i in run_generator("const_assignment", seed).emitted:
            if isinstance(i.op, O.AssignConst):
                seen["plain" if i.op.op is None else "compound"] += 1
            elif isinstance(i.op, O.IncrementConst):
                seen["postfix" if i.op.op.is_postfix else "prefix"] += 1
    assert all(seen[k] >= 5 for k in ("plain", "compound", "postfix", "prefix")), seen


def test_whole_programs_hold_these_constructs():
    seen: Counter[str] = Counter()
    for seed in range(400):
        for i in generate(seed).code:
            op = i.op
            seen["const assignment"] += isinstance(op, (O.AssignConst, O.IncrementConst))
            seen["hole"] += isinstance(op, (O.CreateArray, O.CreateArrayWithSpread)) and bool(op.holes)
            seen["hole beside a spread"] += isinstance(op, O.CreateArrayWithSpread) and bool(op.holes)
            seen["optional call"] += isinstance(op, O.CallFunction) and op.call_optional
    # const assignment: 8 until 2026-12-30, when eight more generators shared the draws and 400 programs held 6 and 7
    for name, least in (("const assignment", 4), ("hole", 6), ("hole beside a spread", 1), ("optional call", 3)):
        assert seen[name] >= least, (name, dict(seen))


RUN = ("const_assignment", "direct_call_number_parameter", "array_holes", "array_spread")


@pytest.mark.slow
@pytest.mark.parametrize("name", RUN)
def test_generator_runs_the_same_in_both_modes_on_rhino(harness, name):
    """A const assignment throws inside the generated function and is caught at the call, so these
    programs complete; and no draw is a SyntaxError."""
    from oxpecker.harness.compare import compare_run

    statuses: Counter[str] = Counter()
    for seed in range(24):
        s = run_generator(name, seed)
        run = harness.run(s.js, wall_ms=3000)
        out = run.results["interpreted"]
        statuses[out.status] += 1
        assert out.status != "syntax", (out.thrown, s.js)
        assert compare_run(run).kind != "hard", (compare_run(run).pretty(), s.js)
    assert statuses["ok"] >= 20, statuses
