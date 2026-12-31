"""The constructs the line report of the coverage runs still listed as never run, and their
generators: a catch clause with a pattern or without a binding, a for-of head that is a
destructuring pattern (oxpecker/il/generators/control.py), a name that is found when the
program runs, in a `with` object or after an eval declared it, a proxy's writes
(generators/runtime.py), a literal of more than ten members in a function (compiler.py), loose
equality across types (operations.py), array methods on receivers that are not dense arrays
and typed-array copies (builtins.py)."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import ops as O
from oxpecker.il.analysis import InvalidProgram, analyse, verify
from oxpecker.il.builder import Builder, BuilderError
from oxpecker.il.environment import Builtins, Keys, Methods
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


def test_programs_that_name_a_variable_several_times_verify():
    """A name declared with `let` is not named again, by any mode: 4,000 programs after two campaigns
    ended on one that did (a generator process raised InvalidProgram, which then could not be
    unpickled and broke the pool)."""
    import pickle

    from oxpecker.il.strategies import generate

    several = 0
    for seed in range(4000, 4400):
        code = generate(seed, families=("calls",)).code
        several += sum(isinstance(i.op, O.CreateNamedVariable) for i in code) >= 3
    assert several >= 5, several
    e = pickle.loads(pickle.dumps(InvalidProgram("singular", "a is named again", 7)))
    assert (e.kind, e.index, str(e)) == ("singular", 7, "singular: a is named again (at 7)")


EMITS = {
    "catch_forms": (O.BeginCatch,),
    "dynamic_name_call": (O.CreateNamedVariable,),
    "for_of_pattern_loop": (O.BeginForEachLoop,),
    "big_literal": (O.CreateArray, O.BeginObjectLiteral),
    "loose_equality": (O.Compare,),
    "array_like_method": (O.CallMethod,),
    "typed_array_copy": (O.CallMethod,),
    "regexp_legacy_text": (O.Construct, O.CallMethod),
    "regexp_own_exec": (O.LoadRegExp, O.SetProperty, O.CallMethod),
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


def test_a_big_literal_has_more_than_ten_members_and_is_mostly_in_a_function():
    arrays = objects = in_function = 0
    for seed in range(60):
        emitted = run_generator("big_literal", seed).emitted
        big_array = any(isinstance(i.op, O.CreateArray) and len(i.inputs) > 10 for i in emitted)
        members = sum(isinstance(i.op, (O.ObjectLiteralAddProperty, O.ObjectLiteralAddElement)) for i in emitted)
        assert big_array or members > 10, seed
        arrays, objects = arrays + big_array, objects + (members > 10)
        in_function += any(isinstance(i.op, O.BeginPlainFunction) for i in emitted)
    assert arrays >= 15 and objects >= 15 and 30 <= in_function < 60, (arrays, objects, in_function)


def test_the_proxy_handler_names_its_set_trap():
    """The handler's key came from the registry by the trap's name in capitals, and SET there is the
    constructor `Set`: no proxy the generator made had a `set` trap until 2026-12-30."""
    with_set = 0
    for seed in range(120):
        js_text = run_generator("proxy_operations", seed).js
        assert "Set: f" not in js_text, js_text
        with_set += "set: f" in js_text
    assert with_set >= 15, with_set


def test_loose_equality_meets_text_null_and_bigint():
    kinds: Counter[str] = Counter()
    for seed in range(150):
        emitted = run_generator("loose_equality", seed).emitted
        compare = next(i for i in reversed(emitted) if isinstance(i.op, O.Compare))
        assert compare.op.op in (O.Comparator.EQUAL, O.Comparator.NOT_EQUAL)
        for v in compare.inputs:
            kinds.update(type(i.op).__name__ for i in emitted if v in i.outputs)
    for kind in ("LoadString", "LoadNull", "LoadUndefined", "LoadBoolean", "LoadBigInt", "CreateArray", "CallFunction"):
        assert kinds[kind] >= 5, kinds


def test_a_template_part_is_spelled_with_the_template_grammars_escapes():
    from oxpecker.il.lift import spell_template_part as spell
    bs = chr(92)
    assert spell("a\tb") == "a" + bs + "tb" and spell("\r\n") == bs + "r\n"          # a raw carriage return would read as a newline
    assert spell("\0") == bs + "0" and spell("\0" + "1") == bs + "x001"                # NUL before a digit is no `\0`
    assert spell("\x01\x1f") == bs + "x01" + bs + "x1F" and spell("\xe9") == bs + "xE9"
    assert spell("\u2028") == bs + "u2028" and spell(chr(0x1F600)) == bs + "u{1F600}"
    assert spell("$") == "$" and spell("a${b") == "a" + bs + "${b" and spell("`" + bs) == bs + "`" + bs + bs
    assert spell("'" + '"') == bs + "'" + bs + '"' and spell("l1\nl2") == "l1\nl2"


@pytest.mark.slow
def test_a_template_spelled_with_escapes_is_the_string_it_was_drawn_as(harness):
    from oxpecker.il.environment import INTERESTING_STRINGS, TEMPLATE_TEXTS
    b = Builder()
    same = [b.declare(b.compare(b.create_template([text], []), b.load_string(text), O.Comparator.STRICT_EQUAL))
            for text in TEMPLATE_TEXTS + INTERESTING_STRINGS]
    b.call_method(b.create_array(same), Methods.ARRAY_JOIN, [])          # the program's completion value
    out = harness.run(lift(b.finish(), LiftOptions(comments=False)), modes=("interpreted", "compiled"), wall_ms=5000)
    for mode, result in out.results.items():
        assert result.status == "ok" and "true,true" in result.value and "false" not in result.value, (mode, result.value)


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
