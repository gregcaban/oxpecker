"""The constructs the line report of the coverage runs still listed as never run, and their
generators: a catch clause with a pattern or without a binding, a for-of head that is a
destructuring pattern (oxpecker/il/generators/control.py), and a name that is found when the
program runs, in a `with` object or after an eval declared it (generators/runtime.py)."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import ops as O
from oxpecker.il.analysis import InvalidProgram, analyse, verify
from oxpecker.il.builder import Builder, BuilderError
from oxpecker.il.environment import Builtins, Keys
from oxpecker.il.lift import LiftOptions, lift
from oxpecker.il.ops import ArrayElement, ArrayPattern, Binding, NamedVariableMode, ObjectPattern, ObjectProperty, PropertyTarget
from oxpecker.il.options import GenOptions
from oxpecker.il.strategies import run_generator


def js(b: Builder) -> list[str]:
    return [ln.strip() for ln in lift(b.finish(), LiftOptions(probes=False, comments=False)).splitlines() if ln.strip()]


def test_a_catch_clause_lifts_with_a_pattern_and_without_a_binding():
    b = Builder()
    with b.try_() as t:
        b.throw(b.load_int(1))
        with t.catch_pattern(ObjectPattern((ObjectProperty(Keys.LENGTH, Binding()), ObjectProperty(Keys.A, Binding())), has_rest=True)) as (n, a, rest):
            b.typeof(rest)
    with b.try_() as t:
        with t.catch_pattern(ArrayPattern((ArrayElement(Binding()), ArrayElement(None), ArrayElement(Binding())))) as (x, y):
            b.typeof(y)
    with b.try_() as t:
        with t.catch_unbound() as nothing:
            assert nothing is None
        with t.finally_():
            pass
    text = " ".join(js(b))
    assert "} catch ({length: e1, a: e2, ...e3}) { typeof e3; }" in text, text
    assert "} catch ([e5, , e6]) { typeof e6; }" in text, text
    assert "} catch { } finally { }" in text, text


def test_a_catch_patterns_names_are_typed_and_scoped_to_the_clause():
    b = Builder()
    with b.try_() as t:
        with t.catch_pattern(ObjectPattern((ObjectProperty(Keys.A, Binding()),))) as (a,):
            inside = b.typeof(a)
    after = b.load_int(0)
    code = b.finish()
    verify(code)
    an = analyse(code)
    use, end = next(i.index for i in code if inside in i.outputs), next(i.index for i in code if after in i.outputs)
    assert a in an.visible_at[use] and a not in an.visible_at[end]
    assert [O.BeginCatch().inner_outputs(), O.BeginCatch(binding=False).inner_outputs(),
            O.BeginCatch(ArrayPattern((ArrayElement(Binding()), ArrayElement(None), ArrayElement(Binding())))).inner_outputs()] == [1, 0, 2]


def test_a_catch_pattern_takes_no_inputs_and_binds_names_only():
    with pytest.raises(ValueError):
        O.BeginCatch(ObjectPattern((ObjectProperty(Keys.A, Binding(), has_default=True),)))
    with pytest.raises(ValueError):
        O.BeginCatch(ObjectPattern((ObjectProperty(None, Binding()),)))             # a computed key is an input
    with pytest.raises(ValueError):
        O.BeginCatch(ObjectPattern((ObjectProperty(Keys.A, PropertyTarget(Keys.A)),)))
    with pytest.raises(ValueError):
        O.BeginCatch(ArrayPattern((ArrayElement(Binding()),)), binding=False)
    b = Builder()
    with b.try_() as t:
        with t.catch_unbound():
            pass
        with pytest.raises(BuilderError):
            with t.catch():
                pass
        with t.finally_():
            pass


def test_a_named_variable_lifts_under_its_name_wherever_it_is_used():
    b = Builder()
    f = b.builtin(Builtins.MATH)
    a = b.named_variable(Keys.A, NamedVariableMode.GLOBAL, f)
    v = b.named_variable(Keys.B, NamedVariableMode.VAR, f)
    with b.object_literal() as lit:
        lit.add_property(Keys.A, f)
    with b.with_(lit.result):
        b.typeof(a)
        b.reassign(v, a)
    lines = js(b)
    assert lines[0] == "a = Math;" and lines[1] == "var b = Math;", lines
    assert "typeof a;" in lines and "b = a;" in lines, lines
    verify(b.finish())


def test_a_named_variable_is_not_a_bare_assignment_in_strict_code_nor_named_twice_with_let():
    def program(*modes, strict=False):
        b = Builder(GenOptions(strict=strict))
        for mode in modes:
            b.named_variable(Keys.A, mode, b.load_int(1))
        return b.finish()

    M = NamedVariableMode
    verify(program(M.VAR, M.GLOBAL, M.VAR))
    verify(program(M.LET))
    verify(program(M.VAR, strict=True), strict=True)
    with pytest.raises(InvalidProgram) as e:
        verify(program(M.GLOBAL, strict=True), strict=True)
    assert e.value.kind == "strict"
    for modes in ((M.LET, M.VAR), (M.VAR, M.CONST), (M.LET, M.LET), (M.CONST, M.GLOBAL)):
        with pytest.raises(InvalidProgram) as e:
            verify(program(*modes))
        assert e.value.kind == "singular", modes


EMITS = {
    "catch_forms": (O.BeginCatch,),
    "dynamic_name_call": (O.CreateNamedVariable,),
    "for_of_pattern_loop": (O.BeginForEachLoop,),
}


@pytest.mark.parametrize("name", sorted(EMITS))
def test_generator_emits_its_operation(name):
    for seed in range(30):
        s = run_generator(name, seed)
        assert any(isinstance(i.op, EMITS[name]) for i in s.emitted), (name, seed, s.js)


def test_the_catch_generator_draws_every_form_and_the_loop_both_patterns():
    forms: Counter[str] = Counter()
    for seed in range(120):
        for i in run_generator("catch_forms", seed).emitted:
            if isinstance(i.op, O.BeginCatch):
                forms["unbound" if not i.op.binding else type(i.op.pattern).__name__] += 1
        for i in run_generator("for_of_pattern_loop", seed).emitted:
            if isinstance(i.op, O.BeginForEachLoop) and i.op.pattern is not None:      # a nested statement may be a plain loop
                forms["for-of " + type(i.op.pattern).__name__] += 1
    for form in ("unbound", "ObjectPattern", "ArrayPattern", "for-of ObjectPattern", "for-of ArrayPattern"):
        assert forms[form] >= 10, forms


@pytest.mark.slow
@pytest.mark.parametrize("name", sorted(EMITS))
def test_generator_runs_on_rhino(harness, name):
    statuses: Counter[str] = Counter()
    for seed in range(24):
        s = run_generator(name, seed)
        out = harness.run(s.js, modes=("interpreted",), wall_ms=3000).results["interpreted"]
        statuses[out.status] += 1
        assert out.status != "syntax", (out.thrown, s.js)
    assert statuses["timeout"] <= 1, statuses
    assert statuses["ok"] >= 18, statuses
