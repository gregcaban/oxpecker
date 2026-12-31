"""Language constructs the method-level coverage report showed were never run.

`oxpecker coverage RUN --methods ScriptRuntime,Interpreter,optimizer.BodyCodegen,CodeGenerator` on
the campaigns up to 2026-12-04 listed, as never entered: the increment of a property, an element
and a super reference (FuzzIL writes `o.k += 1`, another node in Rhino), tagged templates, array
and object literals with a spread (the operations existed and no generator emitted them), the
optional call of an element, the Function constructor, most of NativeProxy (symbol and index keys,
a function target, revocation), the arguments object changed by hand, and the catch of a Java
exception. Each generator here is one of those."""

from __future__ import annotations

from hypothesis import strategies as st

from ..builder import Builder
from ..environment import INTERESTING_STRINGS, TEMPLATE_TEXTS, Builtins, Keys, Methods, attr_name
from ..ops import INCREMENTS, Context, CreateNamedVariable, NamedVariableMode, Parameters, ProbeLabel, UnaryOperator
from ..program import Var
from ..strategies import generator, known, maybe, nested, operand, pick, variable
from ..types import ANY, ARRAY, FUNCTION, NUMBER, OBJECT, STRING, SYMBOL, Key
from .calls import not_callable
from .objects import INDEX_POOL, KEY_POOL, _scaffold, a_key

INCREMENT_OPS = tuple(sorted(INCREMENTS, key=lambda op: op.name))


# ------------------------------------------------------------------------------- increments
@generator("property_increment", family="properties", weight=10, inputs=(OBJECT,))
@st.composite
def property_increment(draw, b: Builder, obj: Var) -> Var:
    """`obj.key++`, `--obj[3]`, `obj[k]--`: prefix and postfix, on a named property, an index or a computed key."""
    op = draw(st.sampled_from(INCREMENT_OPS))
    form = draw(st.integers(0, 2))
    if form == 0:
        return b.increment_property(obj, draw(a_key(b, obj)), op)
    if form == 1:
        return b.increment_element(obj, max(0, draw(INDEX_POOL)), op)
    return b.increment_computed(obj, draw(variable(b)), op)


@generator("super_property_increment", family="objects", weight=6, context=Context.METHOD, scaffolds=True, block=True)
@st.composite
def super_property_increment(draw, b: Builder) -> None:
    """`super.key++` inside an object-literal method."""
    _scaffold(draw, b, lambda: b.increment_super_property(draw(KEY_POOL), draw(st.sampled_from(INCREMENT_OPS))))


# ------------------------------------------------------------------------------- templates and spreads
@generator("tagged_template", family="operations", weight=4, block=True, syntax="tagged-template")
@st.composite
def tagged_template(draw, b: Builder) -> Var:
    """A tagged template: the tag is `String.raw`, a visible function, or a function that probes
    the strings array (and its `raw` twin) and returns one of its arguments."""
    values = draw(st.lists(operand(b), max_size=3))
    parts = [draw(st.sampled_from(INTERESTING_STRINGS + TEMPLATE_TEXTS)) for _ in range(len(values) + 1)]
    kind = draw(st.integers(0, 3))
    if kind == 0:
        tag = b.declare(b.get_property(b.builtin(Builtins.STRING), Keys.RAW))
    elif kind == 1:
        tag = draw(variable(b, FUNCTION))
    else:
        n = draw(st.integers(1, 3))
        with b.plain_function(Parameters(n), types=[ARRAY] + [ANY] * (n - 1)) as (tag, args):
            b.declare(b.get_property(args[0], Keys.RAW))
            b.probe()
            b.do_return(pick(draw, args))
    return b.declare(b.call_tagged_template(tag, parts, values))


@generator("array_spread", family="operations", weight=5, toggle="spread", syntax="spread-array")
@st.composite
def array_spread(draw, b: Builder) -> Var:
    """`[a, ...arr, ...s]`: an array literal with one or more spread elements (arrays and strings
    mostly: spreading what is not iterable throws)."""
    elements, spreads = [], []
    for kind in draw(st.lists(st.integers(0, 3), min_size=1, max_size=4)):
        if kind <= 1:
            elements.append(draw(variable(b, ARRAY if kind == 0 else STRING)))
            spreads.append(True)
        else:
            elements.append(draw(variable(b)))
            spreads.append(False)
    if not any(spreads):
        spreads[0] = True
        elements[0] = draw(variable(b, ARRAY))
    return b.declare(b.create_array_spread(elements, spreads, draw(holes(len(elements))) if draw(maybe(0.3)) else ()))


@st.composite
def holes(draw, elements: int) -> tuple[int, ...]:
    """One to three empty slots of an array literal with `elements` elements, anywhere in it."""
    n = draw(st.integers(1, 3))
    return tuple(sorted(draw(st.lists(st.integers(0, elements + n - 1), min_size=n, max_size=n, unique=True))))


@generator("array_holes", family="operations", weight=3)
@st.composite
def array_holes(draw, b: Builder) -> Var:
    """`[a, , b]`: an array literal with empty slots (the array is sparse, its length counts them)."""
    elements = [draw(variable(b)) for _ in range(draw(st.integers(0, 3)))]
    return b.declare(b.create_array(elements, draw(holes(len(elements)))))


@generator("object_spread", family="objects", weight=5, toggle="spread", syntax="object-spread", block=True)
@st.composite
def object_spread(draw, b: Builder) -> Var:
    """`{...o, k: v, ...p}`: an object literal copying the properties of others, before and after its own."""
    sources = [draw(variable(b, draw(st.sampled_from((OBJECT, OBJECT, ARRAY, STRING, ANY))))) for _ in range(draw(st.integers(1, 2)))]
    own = [(k, draw(variable(b))) for k in draw(st.lists(KEY_POOL, max_size=2, unique=True))]
    first = draw(st.booleans())
    with b.object_literal() as lit:
        if first:
            lit.copy_properties(sources[0])
        for key, value in own:
            if key not in lit.keys and key.kind.name != "PROTO":
                lit.add_property(key, value)
        for src in sources[1 if first else 0:]:
            lit.copy_properties(src)
    return lit.result


@generator("optional_element_call", family="calls", weight=3, inputs=(OBJECT,), syntax="optional-chaining")
@st.composite
def optional_element_call(draw, b: Builder, obj: Var) -> Var:
    """`obj?.[key](args)` and `obj[key]?.(args)`: the optional call of a computed member. In a
    try: Rhino throws "Cannot find function" where the member is undefined and the call should
    be skipped (tests/regressions/optional-call-of-computed-member-throws-both-modes.js)."""
    key = b.load_string(draw(a_key(b, obj)).name) if draw(maybe(0.7)) else draw(variable(b))
    receiver_optional = draw(st.booleans())
    args = draw(st.lists(variable(b), max_size=2))
    out = None
    with b.try_() as t:
        out = b.declare(b.call_computed_method(obj, key, args, receiver_optional=receiver_optional,
                                               call_optional=not receiver_optional or draw(st.booleans())))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out


# ------------------------------------------------------------------------------- functions
@generator("function_constructor", family="control", weight=3, block=True, toggle="eval")
@st.composite
def function_constructor(draw, b: Builder) -> Var:
    """`new Function(body)` or `Function(body)` from a generated program lifted to a string, then called."""
    with b.code_string() as cs:
        draw(nested(b, lo=1))
    ctor = b.builtin(Builtins.FUNCTION)
    f = b.declare(b.construct(ctor, [cs.result]) if draw(st.booleans()) else b.call_function(ctor, [cs.result]))
    return b.call_method(f, Methods.FUNCTION_CALL, [draw(variable(b)), *draw(st.lists(variable(b), max_size=2))])


@generator("arguments_mutation", family="calls", weight=3, context=Context.SUBROUTINE)
@st.composite
def arguments_mutation(draw, b: Builder) -> Var:
    """The arguments object changed by hand: an element written, deleted or redefined, its length set."""
    args = b.arguments()
    index = draw(st.integers(0, 3))
    form = draw(st.integers(0, 3))
    if form == 0:
        b.set_element(args, index, draw(variable(b)))
    elif form == 1:
        b.declare(b.delete_element(args, index))
    elif form == 2:
        b.set_property(args, Keys.LENGTH, b.load_int(draw(st.integers(0, 5))))
    else:
        value = draw(variable(b))
        with b.object_literal() as lit:
            lit.add_property(Keys.VALUE, value)
        b.declare(b.call_method(b.builtin(Builtins.REFLECT), Methods.REFLECT_DEFINE_PROPERTY,
                                [args, b.load_string(str(index)), lit.result]))
    return b.declare(b.get_element(args, index))


# ------------------------------------------------------------------------------- names found dynamically
# What a named variable may be called: plain names, which are also keys the object generators
# use, so an object met in a `with` often has one of them. No name of the global object's own.
DYNAMIC_NAMES = tuple(Key(n) for n in ("a", "b", "c", "x", "y", "foo"))
NAMED_MODES = (NamedVariableMode.GLOBAL, NamedVariableMode.VAR, NamedVariableMode.VAR, NamedVariableMode.LET, NamedVariableMode.CONST)


@st.composite
def a_callable(draw, b: Builder) -> Var:
    """A function that can be called without `new`: a known one, or where that is a builtin
    constructor that cannot (Map, Set), a new function that says what its receiver is."""
    f = draw(known(b, FUNCTION))
    if not not_callable(b, f):
        return f
    with b.plain_function(Parameters(0)) as (made, _):
        b.do_return(b.typeof(b.this()))
    return made


@generator("dynamic_name_call", family="calls", weight=5, block=True, sloppy_only=True, toggle="with")
@st.composite
def dynamic_name_call(draw, b: Builder) -> Var | None:
    """A variable with a chosen name (`var a = f;`, a bare `a = f;`, `let` or `const` where the
    program has not used the name), then the name used where only the run can say what it
    means: inside `with (o)` where `o` has a member of that name (called, so the member is the
    callee and `o` the receiver; read; assigned), or in a function after an `eval` declared a
    variable of that name, with a function made inside the evaluated code so that it is the same
    whether the eval turns out direct (a local of the function) or not (the global one). The
    name cannot be resolved when the code is compiled, which is another path through the
    runtime than a variable in a slot."""
    named = {i.op.identifier: i.op.mode for i in b.code if isinstance(i.op, CreateNamedVariable)
             and i.op.mode in (NamedVariableMode.LET, NamedVariableMode.CONST)}
    free = [n for n in DYNAMIC_NAMES if n not in named]            # a name `let` or `const` declared is not named again
    if not free:
        return None
    name = draw(st.sampled_from(free))
    taken = any(isinstance(i.op, CreateNamedVariable) and i.op.identifier == name for i in b.code)
    mode = draw(st.sampled_from(NAMED_MODES[:3] if taken else NAMED_MODES))
    lexical = mode in (NamedVariableMode.LET, NamedVariableMode.CONST)
    outer = b.named_variable(name, mode, draw(a_callable(b)))
    args = draw(st.lists(variable(b), max_size=2))
    if lexical or draw(st.booleans()):                   # an evaluated `var` of a name that `let` declared is a SyntaxError
        member = draw(a_callable(b))
        with b.object_literal() as lit:
            if draw(maybe(0.8)):                         # one time in five the object does not have it: the outer one is found
                lit.add_property(name, member)
        with b.with_(lit.result):
            result = b.declare(b.call_function(outer, args))
            b.declare(b.typeof(outer))
            if mode is not NamedVariableMode.CONST and draw(maybe(0.3)):
                b.reassign(outer, draw(a_callable(b)))
                b.declare(b.call_function(outer, args))
            draw(nested(b))
        return result
    with b.plain_function(Parameters(0)) as (f, _):
        with b.code_string() as cs:
            with b.plain_function(Parameters(0)) as (local, _):
                b.do_return(b.typeof(b.this()))
            b.named_variable(name, NamedVariableMode.VAR, local)
        b.call_function(b.builtin(Builtins.EVAL), [cs.result])
        b.declare(b.typeof(outer))
        b.do_return(b.call_function(outer, args))
    return b.declare(b.call_function(f, []))


# ------------------------------------------------------------------------------- proxies
# trap name -> how many arguments the trap receives (and Reflect's method of the same name takes)
TRAPS: tuple[tuple[str, int], ...] = (
    ("get", 3), ("set", 4), ("has", 2), ("deleteProperty", 2), ("ownKeys", 1), ("getOwnPropertyDescriptor", 2),
    ("defineProperty", 3), ("getPrototypeOf", 1), ("setPrototypeOf", 2), ("isExtensible", 1), ("preventExtensions", 1),
    ("apply", 3), ("construct", 3))


DESCRIPTOR_FLAGS = (Key("writable"), Key("enumerable"), Key("configurable"))


@st.composite
def descriptor(draw, b: Builder) -> Var:
    """A data descriptor: `{value: v, writable: ..., enumerable: ..., configurable: ...}` with
    some of the flags left out."""
    value = draw(variable(b))
    flags = [(k, b.load_bool(draw(st.booleans()))) for k in DESCRIPTOR_FLAGS if draw(maybe(0.6))]
    with b.object_literal() as lit:
        lit.add_property(Key("value"), value)
        for k, flag in flags:
            lit.add_property(k, flag)
    return lit.result


@generator("proxy_operations", family="objects", weight=8, block=True)
@st.composite
def proxy_operations(draw, b: Builder) -> Var:
    """A proxy whose traps probe and forward to `Reflect`, over an object or a function, then
    operations that reach the traps with string, index and symbol keys: read, write (an
    assignment or `Reflect.set`), `in`, `delete`, the key list, a descriptor read or defined,
    the prototype read or set, a call or a construction; or
    `Proxy.revocable`, revoked before use. In a try: a trap that breaks an invariant throws."""
    reflect = b.builtin(Builtins.REFLECT)
    callable_target = draw(maybe(0.3))
    target = draw(variable(b, FUNCTION if callable_target else OBJECT))
    chosen = draw(st.lists(st.sampled_from(TRAPS), max_size=5, unique=True))
    handlers = []
    for name, n in chosen:
        method = Methods.get("REFLECT_" + attr_name(name))
        if method is None:
            continue
        with b.plain_function(Parameters(n), types=[ANY] * n) as (f, args):
            b.probe()
            if method is Methods.REFLECT_GET_OWN_PROPERTY_DESCRIPTOR and draw(maybe(0.4)):
                b.do_return(draw(descriptor(b)))          # a descriptor of the trap's own, which the target may not have
            elif draw(maybe(0.85)):
                # `set` forwards without its receiver most of the time: with it, upstream Rhino
                # (a2b607f3c5) calls the trap again from Reflect.set until the stack is gone
                forwarded = args[:3] if method is Methods.REFLECT_SET and draw(maybe(0.85)) else args
                b.do_return(b.call_method(reflect, method, list(forwarded)))
            else:
                b.do_return(draw(variable(b)))
        handlers.append((Key(name), f))          # the trap's own name: the registry's key SET is the constructor `Set`
    with b.object_literal() as handler:
        for key, f in handlers:
            if key is not None:
                handler.add_property(key, f)
    proxy_ctor = b.builtin(Builtins.PROXY)
    revocable = draw(maybe(0.15))
    if revocable:
        record = b.declare(b.call_computed_method(proxy_ctor, b.load_string(Keys.REVOCABLE.name), [target, handler.result]))
        p = b.declare(b.get_property(record, Keys.PROXY))
        if draw(st.booleans()):
            b.call_function(b.get_property(record, Keys.REVOKE), [])
    else:
        p = b.declare(b.construct(proxy_ctor, [target, handler.result]))
    with b.try_() as t:
        forms = (*range(10), 12, 13, 14, 1, 5) + ((10, 11) if callable_target else ())
        for form in draw(st.lists(st.sampled_from(forms), min_size=1, max_size=4)):
            key = draw(variable(b, draw(st.sampled_from((STRING, SYMBOL, NUMBER)))))
            if form == 0:
                b.declare(b.get_computed(p, key))
            elif form == 1:
                b.set_computed(p, key, draw(variable(b)))
            elif form == 2:
                b.declare(b.test_in(key, p))
            elif form == 3:
                b.declare(b.delete_computed(p, key))
            elif form == 4:
                b.declare(b.get_element(p, draw(st.integers(0, 3))))
            elif form == 5:
                b.set_element(p, draw(st.integers(0, 3)), draw(variable(b)))
            elif form == 6:
                b.declare(b.delete_element(p, draw(st.integers(0, 3))))
            elif form == 7:
                b.declare(b.call_method(reflect, Methods.REFLECT_OWN_KEYS, [p]))
            elif form == 8:
                b.declare(b.call_method(reflect, Methods.REFLECT_GET_OWN_PROPERTY_DESCRIPTOR, [p, key]))
            elif form == 9:
                proto = Methods.REFLECT_GET_PROTOTYPE_OF if draw(st.booleans()) else Methods.REFLECT_PREVENT_EXTENSIONS
                b.declare(b.call_method(reflect, proto, [p]))
            elif form == 12:
                b.declare(b.call_method(reflect, Methods.REFLECT_SET, [p, key, draw(variable(b))]))
            elif form == 13:
                b.declare(b.call_method(reflect, Methods.REFLECT_DEFINE_PROPERTY, [p, key, draw(descriptor(b))]))
            elif form == 14:
                # null or a new object, never a visible one: Rhino does not refuse a cycle made
                # through a proxy (the target as its own prototype), and the next lookup never ends
                proto = b.load_null() if draw(maybe(0.3)) else b.construct(b.builtin(Builtins.OBJECT), [])
                b.declare(b.call_method(reflect, Methods.REFLECT_SET_PROTOTYPE_OF, [p, proto]))
            elif form == 10:        # through Reflect: the proxy's static type is an object, and a call of one does not verify
                b.declare(b.call_method(reflect, Methods.REFLECT_APPLY, [p, draw(variable(b)), b.create_array(draw(st.lists(variable(b), max_size=2)))]))
            else:
                b.declare(b.call_method(reflect, Methods.REFLECT_CONSTRUCT, [p, b.create_array(draw(st.lists(variable(b), max_size=2)))]))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return p


# ------------------------------------------------------------------------------- Java exceptions
@generator("java_exception", family="java-interop", weight=3)
@st.composite
def java_exception(draw, b: Builder) -> None:
    """A Java exception thrown by a host method (an array of negative size, a list index out of
    range) and caught in script: the catch scope is built from a Throwable that is not a
    JavaScript error."""
    j = b.builtin(Builtins.J)
    with b.try_() as t:
        if draw(st.booleans()):
            size = b.unary(UnaryOperator.MINUS, b.load_int(draw(st.integers(1, 5))))
            b.declare(b.call_method(j, draw(st.sampled_from((Methods.J_INT_ARRAY, Methods.J_DOUBLE_ARRAY, Methods.J_OBJECT_ARRAY))), [size]))
        else:
            b.declare(b.call_computed_method(b.call_method(j, Methods.J_LIST, []), b.load_string(Keys.GET.name),
                                             [b.load_int(draw(st.integers(50, 99)))]))
        with t.catch() as e:
            b.declare(b.typeof(e))
            b.probe(ProbeLabel.CATCH)

