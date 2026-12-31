# Translated from Fuzzilli (Copyright 2019-2025 Google LLC, Apache License 2.0),
# Sources/Fuzzilli/CodeGen/CodeGenerators.swift at commit be2811d00282320381fc8007d64873745772011d
# (functions 1673-1805, calls 2268-2455, ThisGenerator 788, ArgumentsAccessGenerator 792,
# FunctionWithArgumentsAccessGenerator 796, LoadNewTargetGenerator 3599, Api*CallGenerator 3604-3631).
# Weights from CodeGeneratorWeights.swift. See THIRD_PARTY_NOTICES.md and docs/licenses/Apache-2.0.txt.
"""Functions and calls."""

from __future__ import annotations

from hypothesis import strategies as st

from ..builder import Builder
from ..environment import methods_of, receiver_group
from ..ops import ArrayPattern, Context, Declare, LoadBuiltin, Parameters
from ..program import Var
from ..strategies import arguments_for, binding_pattern, generator, known, maybe, method_arguments, nested, pick, syntax_ok, variable
from ..types import ANY, ARRAY, BIGINT, BOOLEAN, FUNCTION, NUMBER, OBJECT, STRING, SYMBOL, Type


@st.composite
def parameters(draw, b: Builder, simple: bool = False, arrow: bool = False) -> tuple[Parameters, list[Type], list[Var]]:
    """A parameter list sized by the visible variables (ProgramBuilder.swift:635-701), its
    parameters' types drawn from what is visible, and the inputs of the function's begin. Beyond
    plain names: a rest parameter, default values (visible variables; a call may then leave the
    last ones out) and destructuring patterns, with default values inside them and for the whole
    parameter. `simple` forbids all of these: a function with a "use strict" directive must have a
    simple parameter list. `arrow` asks the capability table separately: Rhino 1.9.2 parses
    `function (a, ...r)` but not `(a, ...r) =>`."""
    n_visible = len(b.visible())
    count = 0 if n_visible <= 1 else draw(st.integers(1, 2)) if n_visible <= 5 else draw(st.integers(2, 4))
    rest_ok = syntax_ok("arrow-rest") if arrow else syntax_ok("rest-params")
    has_rest = count > 0 and not simple and rest_ok and draw(maybe(0.2))
    candidates = [NUMBER, STRING, OBJECT, FUNCTION, ARRAY]
    types = [ANY if draw(maybe(0.2)) else draw(st.sampled_from(candidates)) for _ in range(count)]
    if simple or count == 0:
        return Parameters(count, has_rest=has_rest), types, []
    defaults_ok = n_visible > 0 and syntax_ok("arrow-default" if arrow else "default-params")
    patterns_ok = "destructuring" in b.options.toggles and syntax_ok("arrow-destructure" if arrow else "param-destructure")
    default_indices, patterns, inputs = [], [], []
    for k in range(count - (1 if has_rest else 0)):
        if patterns_ok and draw(maybe(0.08)):
            # An object pattern takes any argument but null and undefined; an array pattern only an
            # iterable, and a function is also called by whoever it is handed to. So mostly object
            # patterns, mostly with a default for the whole parameter, and an array pattern only with one.
            whole_ok = syntax_ok("arrow-destructure-default" if arrow else "param-destructure-default")
            array = whole_ok and draw(maybe(0.1))
            pattern, extra = draw(binding_pattern(b, array=array, extras=syntax_ok("param-pattern-default")))
            patterns.append((k, pattern))
            inputs.extend(extra)
            types[k] = ARRAY if array else OBJECT
            if whole_ok and (array or draw(maybe(0.7))):
                default_indices.append(k)
                inputs.append(draw(known(b, types[k])))
        elif defaults_ok and draw(maybe(0.12)):
            default_indices.append(k)
            inputs.append(draw(variable(b, types[k])))
    return Parameters(count, has_rest=has_rest, default_indices=tuple(default_indices), destructuring=tuple(patterns)), types, inputs


@generator("plain_function", family="calls", weight=15, block=True, produces=FUNCTION, source="CodeGenerators.swift:1673")
@st.composite
def plain_function(draw, b: Builder) -> Var:
    """A function with drawn parameters and a generated body that returns a value; then a call."""
    params, types, defaults = draw(parameters(b))
    with b.plain_function(params, named=draw(maybe(0.5)), types=types, defaults=defaults) as (f, args):
        draw(nested(b))
        if b.visible():
            b.do_return(pick(draw, b.visible()))
    b.call_function(f, draw(arguments_for(b, f)))
    return f


@generator("strict_function", family="calls", weight=3, block=True, produces=FUNCTION, source="CodeGenerators.swift:1703")
@st.composite
def strict_function(draw, b: Builder) -> Var:
    """A strict-mode function with a generated body, then a call."""
    params, types, defaults = draw(parameters(b, simple=True))
    with b.plain_function(params, named=draw(maybe(0.5)), strict=True, types=types, defaults=defaults) as (f, args):
        draw(nested(b))
        if b.visible():
            b.do_return(pick(draw, b.visible()))
    b.call_function(f, draw(arguments_for(b, f)))
    return f


@generator("arrow_function", family="calls", weight=3, block=True, produces=FUNCTION, source="CodeGenerators.swift:1736")
@st.composite
def arrow_function(draw, b: Builder) -> Var:
    """An arrow function with a generated body (no call: arrows are mostly used as arguments)."""
    params, types, defaults = draw(parameters(b, arrow=True))
    with b.arrow_function(params, types=types, defaults=defaults) as (f, args):
        draw(nested(b))
        if b.visible():
            b.do_return(pick(draw, b.visible()))
    return f


@generator("generator_function", family="calls", weight=5, block=True, toggle="generators", produces=FUNCTION,
           source="CodeGenerators.swift:1765")
@st.composite
def generator_function(draw, b: Builder) -> Var:
    """A generator function yielding values, then called; one in three is strict (at one in
    five, 600 programs and their lineages held none on 2026-12-30)."""
    strict = draw(maybe(0.35))
    params, types, defaults = draw(parameters(b, simple=strict))        # "use strict" needs a simple parameter list
    with b.generator_function(params, named=draw(maybe(0.5)), strict=strict, types=types, defaults=defaults) as (f, args):
        draw(nested(b))
        if draw(st.booleans()):
            b.yield_(None if draw(maybe(0.35)) else draw(variable(b)))     # one in three a bare `yield`
        else:
            b.yield_each(b.create_array(draw(st.lists(variable(b), min_size=1, max_size=5))))
        if b.visible():
            b.do_return(pick(draw, b.visible()))
    b.call_function(f, draw(arguments_for(b, f)))
    return f


@generator("function_call", family="calls", weight=30, inputs=(FUNCTION,), source="CodeGenerators.swift:2342")
@st.composite
def function_call(draw, b: Builder, f: Var) -> Var | None:
    """Call a function with arguments drawn for its signature; a builtin constructor the registry
    knows is not callable without `new` (Set, Map, Promise, ...) is skipped."""
    if not b.type_of(f).MayBe(FUNCTION) or not_callable(b, f):
        return None
    return b.call_function(f, draw(arguments_for(b, f)), optional=draw(maybe(0.05)) and syntax_ok("optional-chaining"))


def defining_op(b: Builder, v: Var):
    """The operation that made the value of `v`, looking through `let f = WeakMap`-style
    declarations; None when it is not known."""
    seen = 0
    while v in b.defs and seen < 8:
        op = b.code[b.defs[v]].op
        if isinstance(op, Declare):
            v = b.code[b.defs[v]].input(0)
            seen += 1
            continue
        return op
    return None


def defining_builtin(b: Builder, v: Var):
    """The `Builtin` behind `v` when it is a builtin (possibly through declarations); None otherwise."""
    op = defining_op(b, v)
    return op.builtin if isinstance(op, LoadBuiltin) else None


def not_callable(b: Builder, f: Var) -> bool:
    builtin = defining_builtin(b, f)
    return builtin is not None and builtin.calls is None and builtin.constructs is not None


@generator("constructor_call", family="calls", weight=20, inputs=(FUNCTION,), source="CodeGenerators.swift:2347")
@st.composite
def constructor_call(draw, b: Builder, c: Var) -> Var | None:
    """`new C(args)`; a builtin the registry knows is not constructible (Symbol, BigInt) is skipped."""
    if not b.type_of(c).MayBe(FUNCTION):
        return None
    builtin = defining_builtin(b, c)
    if builtin is not None and builtin.constructs is None and builtin.calls is not None:
        return None
    return b.construct(c, draw(arguments_for(b, c)))


@generator("method_call", family="calls", weight=30, inputs=(OBJECT,), source="CodeGenerators.swift:2268")
@st.composite
def method_call(draw, b: Builder, obj: Var) -> Var | None:
    """Call a method the receiver's type is known to have, with arguments drawn for its parameters."""
    methods = methods_of(receiver_group(b.type_of(obj)))
    if not methods:
        return None
    m = pick(draw, methods)
    # `obj?.m(args)` and `obj.m?.(args)`, the optional call of a method: where the optional call of a
    # computed member turned out wrong in both modes (optional_element_call)
    optional = syntax_ok("optional-chaining")
    return b.call_method(obj, m, draw(method_arguments(b, m)), receiver_optional=optional and draw(maybe(0.05)),
                         call_optional=optional and draw(maybe(0.05)))


@generator("computed_method_call", family="calls", weight=10, inputs=(OBJECT,), source="CodeGenerators.swift:2305")
@st.composite
def computed_method_call(draw, b: Builder, obj: Var) -> Var | None:
    """`obj[name](args)` for a method name of the receiver's type."""
    methods = methods_of(receiver_group(b.type_of(obj)))
    if not methods:
        return None
    m = pick(draw, methods)
    key = b.load_string(m.name)
    return b.call_computed_method(obj, key, draw(method_arguments(b, m)))


@generator("return", family="calls", weight=3, inputs=(ANY,), context=Context.SUBROUTINE, source="CodeGenerators.swift:2429")
@st.composite
def return_(draw, b: Builder, x: Var) -> None:
    """`return x`, or one time in four a bare `return`."""
    b.do_return(x if draw(maybe(0.75)) else None)


@generator("yield", family="calls", weight=5, inputs=(ANY,), context=Context.GENERATOR_FUNCTION, toggle="generators",
           source="CodeGenerators.swift:2439")
@st.composite
def yield_(draw, b: Builder, x: Var) -> Var:
    """`yield x`, or one time in four a bare `yield`."""
    return b.yield_(x if draw(maybe(0.75)) else None)


@generator("yield_each", family="calls", weight=5, required=(ARRAY,), context=Context.GENERATOR_FUNCTION, toggle="generators",
           source="CodeGenerators.swift:2448")
def yield_each(b: Builder, arr: Var) -> None:
    """`yield* iterable`."""
    b.yield_each(arr)


@generator("this", family="calls", weight=3, source="CodeGenerators.swift:788")
def this(b: Builder) -> Var:
    """`this`."""
    return b.this()


@generator("arguments_access", family="calls", weight=3, context=Context.SUBROUTINE, source="CodeGenerators.swift:792")
def arguments_access(b: Builder) -> Var:
    """`arguments` (forces an activation in Rhino)."""
    return b.arguments()


@generator("function_with_arguments_access", family="calls", weight=2, block=True, produces=FUNCTION, source="CodeGenerators.swift:796")
@st.composite
def function_with_arguments_access(draw, b: Builder) -> Var:
    """A function reading `arguments`, called with a drawn number of arguments."""
    params, types, defaults = draw(parameters(b))
    with b.plain_function(params, types=types, defaults=defaults) as (f, args):
        a = b.arguments()
        draw(nested(b))
        b.do_return(pick(draw, b.visible()))
    b.call_function(f, draw(st.lists(variable(b), max_size=5)))
    return f


@generator("new_target", family="calls", weight=8, context=Context.SUBROUTINE, source="CodeGenerators.swift:3599",
           syntax="new-target")
def new_target(b: Builder) -> Var:
    """`new.target`."""
    return b.new_target()


@generator("unbound_function_call", family="calls", weight=10, inputs=(FUNCTION,), source="CodeGenerators.swift:2381")
@st.composite
def unbound_function_call(draw, b: Builder, f: Var) -> Var:
    """`f.call(receiver, args)`, `f.apply(receiver, [args])` or `f.bind(receiver, args)`."""
    from ..environment import Methods
    receiver = draw(variable(b, OBJECT))
    args = draw(arguments_for(b, f))
    kind = draw(st.integers(0, 2))
    if kind == 0:
        return b.call_method(f, Methods.FUNCTION_CALL, [receiver, *args])
    if kind == 1:
        return b.call_method(f, Methods.FUNCTION_APPLY, [receiver, b.create_array(args)])
    return b.call_method(f, Methods.FUNCTION_BIND, [receiver, *args[: draw(st.integers(0, len(args)))]])


@generator("api_method_call", family="api", weight=15, inputs=(OBJECT,), source="CodeGenerators.swift:3617")
@st.composite
def api_method_call(draw, b: Builder, obj: Var) -> Var | None:
    """Call a probed method of a builtin receiver with arguments of its declared types, or any values."""
    methods = methods_of(receiver_group(b.type_of(obj)))
    if not methods:
        return None
    m = pick(draw, methods)
    return b.call_method(obj, m, draw(method_arguments(b, m)))


# The receivers `primitive_method_call` draws, by weight: strings have by far the most methods.
PRIMITIVE_RECEIVERS: tuple[Type, ...] = (STRING,) * 6 + (NUMBER,) * 2 + (BIGINT, BOOLEAN, SYMBOL)


@generator("primitive_method_call", family="calls", weight=25)
@st.composite
def primitive_method_call(draw, b: Builder) -> Var | None:
    """Call a method on a string, a number, a bigint, a boolean or a symbol: `s.padEnd(n, t)`,
    `n.toFixed(2)`. The other method-call generators ask for an object receiver, so a primitive
    was a receiver in 5 calls of 1,372 sampled programs (the campaign of 2026-11-17)."""
    obj = draw(variable(b, draw(st.sampled_from(PRIMITIVE_RECEIVERS))))
    methods = methods_of(receiver_group(b.type_of(obj)))
    if not methods:
        return None
    m = pick(draw, methods)
    args = draw(method_arguments(b, m))
    if draw(maybe(0.1)):
        return b.call_computed_method(obj, b.load_string(m.name), args)
    return b.call_method(obj, m, args)


@generator("api_function_call", family="api", weight=15, inputs=(FUNCTION,), source="CodeGenerators.swift:3631")
@st.composite
def api_function_call(draw, b: Builder, f: Var) -> Var | None:
    """Call a builtin function with drawn arguments (not a constructor that needs `new`)."""
    if not b.type_of(f).MayBe(FUNCTION) or not_callable(b, f):
        return None
    return b.call_function(f, draw(arguments_for(b, f)))
