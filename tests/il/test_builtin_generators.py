"""The generators that reach the builtins (primitive receivers, typed overloads, regexps,
promises, constructors with arguments): what each emits, and with the harness that the programs
run. The counts in the docstrings of oxpecker/il/generators/{regexp,promises,builtins}.py say why
they exist: none of this appeared in the programs of the campaign of 2026-11-17."""

from __future__ import annotations

from collections import Counter

import pytest

import oxpecker.il.templates  # noqa: F401  (registration)
from oxpecker.il import environment as env
from oxpecker.il import ops as O
from oxpecker.il.analysis import analyse
from oxpecker.il.environment import Methods
from oxpecker.il.strategies import INSTANCE_MAKERS, REGISTRY, VALUE_MAKERS, generate, run_generator
from oxpecker.il.types import ANY, BIGINT, BOOLEAN, FUNCTION, INTEGER, NUMBER, STRING, SYMBOL, Type

SEEDS = range(40)
PRIMITIVE_GROUPS = ("String", "Number", "BigInt", "Boolean", "Symbol")


def emitted(name: str, seeds=SEEDS):
    for seed in seeds:
        yield run_generator(name, seed)


def calls(snippet, *, only_emitted: bool = True):
    code = snippet.emitted if only_emitted else snippet.code
    return [i.op.method for i in code if isinstance(i.op, (O.CallMethod, O.CallMethodWithSpread))]


# ------------------------------------------------------------------------------- the overlay
def test_a_method_can_have_several_parameter_lists():
    replace = Methods.STRING_REPLACE
    assert replace.overloads == ((env.REGEXP, STRING), (env.REGEXP, FUNCTION), (STRING, STRING), (STRING, FUNCTION))
    assert replace.params == replace.overloads[0] and replace.typed
    assert Methods.STRING_CHAR_CODE_AT.overloads == ((NUMBER,),)


def test_a_probed_method_that_takes_nothing_is_typed_as_taking_nothing():
    assert Methods.DATE_GET_TIME.overloads == ((),) and Methods.DATE_GET_TIME.typed
    assert Methods.STRING_TRIM.overloads == ((),)


def test_most_probed_methods_are_typed():
    probed = [m for m in Methods if m.receiver not in env.HAND_WRITTEN_RECEIVERS]
    typed = [m for m in probed if m.typed]
    assert len(typed) > 0.75 * len(probed), (len(typed), len(probed))
    for group in ("String", "Date", "DataView", "TypedArray", "Promise", "Map", "Set", "Array", "RegExp"):
        untyped = [m.name for m in env.methods_of(group) if not m.typed and m.name != "prefix"]
        assert not untyped, (group, untyped)


def test_receiver_group_of_primitives_and_objects():
    assert env.receiver_group(STRING) == "String" and env.receiver_group(INTEGER) == "Number"
    assert env.receiver_group(NUMBER) == "Number" and env.receiver_group(BIGINT) == "BigInt"
    assert env.receiver_group(BOOLEAN) == "Boolean" and env.receiver_group(SYMBOL) == "Symbol"
    assert env.receiver_group(Type.object("Map")) == "Map" and env.receiver_group(FUNCTION) == "Function"
    assert env.receiver_group(ANY) is None and env.receiver_group(STRING.join(NUMBER)) is None


def test_global_functions_carry_their_parameters():
    sig = env.Builtins.PARSE_INT.type.signature
    assert sig is not None and [p.type for p in sig.params] == [STRING, NUMBER] and sig.min_arguments == 1
    assert env.Builtins.DECODE_URI_COMPONENT.type.signature.params[0].type == STRING


def test_instance_makers_are_not_part_of_the_program_prefix():
    assert {env.REGEXP, env.PROMISE, env.DATE, env.DATA_VIEW, env.ARRAY_BUFFER, env.MAP, env.SET} <= set(INSTANCE_MAKERS)
    assert not set(INSTANCE_MAKERS.values()) & set(VALUE_MAKERS.values())
    assert not REGISTRY["promise_settled"].is_block          # usable at any nesting depth


# ------------------------------------------------------------------------------- what the generators emit
def test_primitive_method_call_has_a_primitive_receiver():
    groups: Counter[str] = Counter()
    for s in emitted("primitive_method_call", range(80)):
        an = analyse(s.code)
        for index, instr in enumerate(s.code):
            # (a value maker run for the receiver may call a static: `Symbol.for(s)`)
            if index >= s.start and isinstance(instr.op, O.CallMethod) and instr.op.method.receiver in PRIMITIVE_GROUPS:
                groups[instr.op.method.receiver] += 1
                assert an.type_at(index, instr.input(0)).group is None        # not an object
    assert groups["String"] > 25 and groups["Number"] > 3, groups


def test_typed_methods_get_arguments_of_an_overload():
    """A typed call passes as many arguments as one of the method's parameter lists (or fewer:
    trailing ones are optional), except for the tenth that draws any values."""
    fitting = total = 0
    for name in ("method_call", "api_method_call", "primitive_method_call"):
        for s in emitted(name, range(60)):
            for instr in s.emitted:
                if isinstance(instr.op, O.CallMethod) and instr.op.method.typed:
                    total += 1
                    fitting += instr.op.num_arguments <= max(len(p) for p in instr.op.method.overloads)
    assert total > 60 and fitting > 0.85 * total, (fitting, total)


def test_regexp_literals_are_drawn_as_trees_and_matched_against_their_subject():
    trees = subjects = 0
    for s in emitted("regexp_exec"):
        loads = [i.op for i in s.code if isinstance(i.op, O.LoadRegExp)]
        trees += any(op.tree is not None for op in loads)
        assert Methods.REG_EXP_EXEC in calls(s) or Methods.REG_EXP_TEST in calls(s)
        subjects += any(isinstance(i.op, O.LoadString) for i in s.emitted)
    assert trees > 30 and subjects > 30, (trees, subjects)


@pytest.mark.parametrize("name, methods", [
    ("string_match", ("STRING_MATCH", "STRING_MATCH_ALL", "STRING_SEARCH")),
    ("string_replace", ("STRING_REPLACE", "STRING_REPLACE_ALL")),
    ("string_split", ("STRING_SPLIT",)),
    ("regexp_exec_loop", ("REG_EXP_EXEC",)),
    ("promise_then", ("PROMISE_THEN", "PROMISE_CATCH", "PROMISE_FINALLY")),
    ("promise_chain", ("PROMISE_THEN", "PROMISE_CATCH", "PROMISE_FINALLY")),
    ("thenable", ("PROMISE_CTOR_RESOLVE",)),
    ("date_from_string", ("DATE_CTOR_PARSE", "DATE_GET_TIME")),
    ("json_text", ("JSON_PARSE", "JSON_STRINGIFY")),
])
def test_generator_calls_what_it_is_for(name, methods):
    wanted = {Methods[m] for m in methods}
    hits = sum(bool(wanted & set(calls(s))) for s in emitted(name))
    assert hits == len(SEEDS), (name, hits)


def test_matchall_and_replaceall_mostly_get_a_global_regexp():
    """Both throw a TypeError for a regexp without the g flag, which would end the program."""
    with_g = total = 0
    for name, method in (("string_match", Methods.STRING_MATCH_ALL), ("string_replace", Methods.STRING_REPLACE_ALL)):
        for s in emitted(name, range(120)):
            if method in calls(s):
                total += 1
                with_g += any(isinstance(i.op, O.LoadRegExp) and O.RegExpFlag.GLOBAL in i.op.flags for i in s.emitted)
    assert total > 20 and with_g >= 0.8 * total, (with_g, total)


def test_constructors_get_arguments():
    for name, builtin in (("data_view", "DataView"), ("typed_array_from", None), ("date_from_parts", "Date"),
                          ("map_from_entries", None), ("set_from_values", "Set"), ("regexp_constructor", "RegExp")):
        with_args = 0
        for s in emitted(name):
            # (a typed array also comes from the statics its constructor inherits: Int8Array.from(x), .of(1, 2))
            constructs = [i for i in s.emitted if isinstance(i.op, (O.Construct, O.CallFunction, O.CallComputedMethod))]
            with_args += any(i.op.num_arguments >= 1 for i in constructs)
            if builtin is not None:
                assert any(isinstance(i.op, O.LoadBuiltin) and i.op.builtin.name == builtin for i in s.emitted), (name, s.js)
        assert with_args >= 0.85 * len(SEEDS), (name, with_args)


def test_whole_programs_now_contain_these_features():
    """The census of the proposal (docs/findings-explained.md, the campaign of 2026-11-17: no promise
    in 1,372 programs, 5 string receivers), on programs drawn the way the loop draws its first ones."""
    seen: Counter[str] = Counter()
    n = 150
    for seed in range(n):
        ops = [i.op for i in generate(seed).code]
        methods = [op.method for op in ops if isinstance(op, O.CallMethod)]
        seen["regexp tree"] += any(isinstance(op, O.LoadRegExp) and op.tree is not None for op in ops)
        seen["regexp run"] += any(m.receiver == "RegExp" or m.name in ("match", "matchAll", "replace", "replaceAll", "search", "split")
                                  for m in methods)
        seen["promise"] += any(m.receiver in ("Promise", "PromiseCtor") for m in methods)
        seen["string receiver"] += any(m.receiver == "String" for m in methods)
        seen["date"] += any(m.receiver in ("Date", "DateCtor") for m in methods)
    assert seen["regexp run"] >= 0.08 * n and seen["promise"] >= 0.05 * n, seen
    assert seen["string receiver"] >= 0.15 * n and seen["date"] >= 0.03 * n and seen["regexp tree"] >= 0.1 * n, seen


# ------------------------------------------------------------------------------- on Rhino
NEW_GENERATORS = ("primitive_method_call", "regexp_tree", "regexp_constructor", "regexp_exec", "regexp_exec_loop",
                  "string_match", "string_replace", "string_split", "regexp_properties", "promise_settled", "promise",
                  "promise_then", "promise_chain", "thenable", "promise_combinator", "array_buffer", "data_view",
                  "typed_array_from", "date_from_parts", "date_from_string", "date_fields", "map_from_entries",
                  "set_from_values", "json_text", "uri_coding", "number_text", "string_text", "array_from", "reflect_call",
                  "generator_protocol", "object_reflection")


def test_the_list_of_new_generators_is_registered():
    assert not [n for n in NEW_GENERATORS if n not in REGISTRY]


@pytest.mark.slow
@pytest.mark.parametrize("name", NEW_GENERATORS)
def test_generator_runs_on_rhino(harness, name):
    """Run alone, each generator's programs parse (a syntax error is a generator or lifter bug),
    do not run past the time limit, and at least three in four complete without throwing."""
    statuses: Counter[str] = Counter()
    for s in emitted(name, range(24)):
        out = harness.run(s.js, modes=("interpreted",), wall_ms=3000).results["interpreted"]
        statuses[out.status] += 1
        assert out.status != "syntax", (out.thrown, s.js)
    assert statuses["timeout"] <= 1, statuses
    assert statuses["ok"] >= 18, statuses
