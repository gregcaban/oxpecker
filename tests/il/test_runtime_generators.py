"""The operations and generators for constructs the method-level coverage report showed were never
run (oxpecker/il/generators/runtime.py): increments of properties, elements and super references,
tagged templates, spreads in literals, the optional call of an element, the Function constructor,
proxies whose traps forward to Reflect, the arguments object changed by hand, Java exceptions."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import ops as O
from oxpecker.il.analysis import InvalidProgram, analyse, verify
from oxpecker.il.builder import Builder
from oxpecker.il.environment import Builtins, Keys
from oxpecker.il.lift import LiftOptions, lift
from oxpecker.il.ops import Parameters
from oxpecker.il.ops import UnaryOperator as U
from oxpecker.il.strategies import REGISTRY, generate, run_generator
from oxpecker.il.types import NUMERIC


def js(b: Builder) -> list[str]:
    return [ln.strip() for ln in lift(b.finish(), LiftOptions(probes=False, comments=False)).splitlines() if ln.strip()]


def test_increments_of_properties_and_elements_lift_in_place():
    b = Builder()
    with b.object_literal() as lit:
        pass
    o = b.declare(lit.result)
    k = b.declare(b.load_string("k"))
    b.declare(b.increment_property(o, Keys.A, U.POST_INC))
    b.declare(b.increment_element(o, 3, U.PRE_DEC))
    b.declare(b.increment_computed(o, k, U.POST_DEC))
    b.declare(b.increment_property(o, Keys.LENGTH, U.PRE_INC))
    text = "\n".join(js(b))
    for expected in ("= o1.a++;", "= --o1[3];", "= o1[s3]--;", "= ++o1.length;"):
        assert expected in text, (expected, text)


def test_an_increment_is_typed_numeric_and_adds_the_key():
    b = Builder()
    with b.object_literal() as lit:
        pass
    o = b.declare(lit.result)
    v = b.declare(b.increment_property(o, Keys.A, U.POST_INC))
    code = b.finish()
    an = analyse(code)
    assert an.type_at(len(code) - 1, v).Is(NUMERIC)
    assert Keys.A in an.type_at(len(code) - 1, o).props


def test_only_increments_are_accepted():
    with pytest.raises(ValueError):
        O.IncrementProperty(Keys.A, U.MINUS)
    with pytest.raises(ValueError):
        O.IncrementElement(0, U.LOGICAL_NOT)


def test_an_increment_of_a_nullish_receiver_does_not_verify():
    b = Builder()
    n = b.declare(b.load_null())
    b.increment_property(n, Keys.A, U.POST_INC)
    with pytest.raises(InvalidProgram):
        verify(b.finish())


def test_super_increment_lifts_inside_a_method():
    b = Builder()
    with b.object_literal() as lit:
        with lit.method(Keys.M, Parameters(0)):
            b.declare(b.increment_super_property(Keys.X, U.PRE_INC))
    text = "\n".join(js(b))
    assert "= ++super.x;" in text


def test_tagged_template_lifts_the_tag_and_the_parts():
    b = Builder()
    tag = b.declare(b.get_property(b.builtin(Builtins.STRING), Keys.RAW))
    x = b.declare(b.load_int(1))
    b.declare(b.call_tagged_template(tag, ["a`", "b${", ""], [x, x]))
    text = "\n".join(js(b))
    assert "= f2`a\\`${n4}b\\${${n4}`;" in text, text
    assert O.CallTaggedTemplate(("a", "b")).inputs() == 2
    with pytest.raises(ValueError):
        O.CallTaggedTemplate(())


def test_an_expression_statement_that_begins_with_an_object_literal_is_parenthesised():
    """`{ ...o } * v;` parses as a block and then fails: seed 2078 of the completion test, the
    first program in which an object literal was the left operand of an unused expression."""
    b = Builder()
    x = b.declare(b.load_int(1))
    with b.object_literal() as lit:
        lit.copy_properties(x)
    b.binary(lit.result, x, O.BinaryOperator.MUL)
    text = js(b)
    assert "({ ...n1 } * n1);" in text, text


EMITS = {
    "property_increment": (O.IncrementProperty, O.IncrementElement, O.IncrementComputedProperty),
    "super_property_increment": (O.IncrementSuperProperty,),
    "tagged_template": (O.CallTaggedTemplate,),
    "array_spread": (O.CreateArrayWithSpread,),
    "object_spread": (O.ObjectLiteralCopyProperties,),
    "optional_element_call": (O.CallComputedMethod,),
    "function_constructor": (O.BeginCodeString,),
    "proxy_operations": (O.BeginTry,),
    "java_exception": (O.BeginCatch,),
    "object_reflection": (O.CallMethod,),
}


@pytest.mark.parametrize("name", sorted(EMITS))
def test_generator_emits_its_operation(name):
    for seed in range(30):
        s = run_generator(name, seed)
        assert any(isinstance(i.op, EMITS[name]) for i in s.emitted), (name, seed, s.js)


def test_arguments_mutation_appears_inside_functions():
    """It needs a function around it, so it is looked for in whole programs."""
    assert "arguments_mutation" in REGISTRY
    seen = 0
    for seed in range(400):
        ops = [i.op for i in generate(seed).code]
        seen += any(isinstance(op, O.LoadArguments) for op in ops)
    assert seen >= 8, seen


def test_whole_programs_hold_the_new_constructs():
    seen: Counter[str] = Counter()
    n = 600           # 300 until the generators of the IL census took their share of the draws: a spread in a literal was in 1
    for seed in range(n):
        for op in {type(i.op) for i in generate(seed).code}:
            seen[op.__name__] += 1
    for name, least in (("IncrementProperty", 3), ("CallTaggedTemplate", 2), ("CreateArrayWithSpread", 2),
                        ("ObjectLiteralCopyProperties", 2)):
        assert seen[name] >= least, (name, seen[name])


RUN = ("property_increment", "super_property_increment", "tagged_template", "array_spread", "object_spread",
       "optional_element_call", "function_constructor", "proxy_operations", "java_exception", "object_reflection")


@pytest.mark.slow
@pytest.mark.parametrize("name", RUN)
def test_generator_runs_on_rhino(harness, name):
    statuses: Counter[str] = Counter()
    for seed in range(24):
        s = run_generator(name, seed)
        out = harness.run(s.js, modes=("interpreted",), wall_ms=3000).results["interpreted"]
        statuses[out.status] += 1
        assert out.status != "syntax", (out.thrown, s.js)
    assert statuses["timeout"] <= 1, statuses
    assert statuses["ok"] >= 18, statuses
