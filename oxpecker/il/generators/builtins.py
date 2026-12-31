"""Builtins constructed and called with arguments that pass their first checks.

The general method-call generators reach a builtin's methods with arguments drawn by type, which
is enough for most of them. The generators here cover what a type alone does not give: a buffer
and a view of it that agree on sizes, a date from parts or from text, JSON text that parses,
percent-encoded text that decodes, number text in the shapes the parsers branch on, a generator
object driven through `next`, `return` and `throw`. The texts are data in pools, as the interesting
strings are; none of it is code."""

from __future__ import annotations

from hypothesis import strategies as st

from ..builder import Builder
from ..environment import (
    ARRAY_BUFFER,
    DATA_VIEW,
    DATE,
    DATE_TEXTS,
    ENCODED_TEXTS,
    GENERATOR_STEPS,
    INTERESTING_FLOATS,
    INTERESTING_INTEGERS,
    INTERESTING_STRINGS,
    JSON_TEXTS,
    MAP,
    NORMAL_FORMS,
    NUMBER_TEXTS,
    SET,
    TEXTS,
    TYPED_ARRAY,
    TYPED_ARRAY_CONSTRUCTORS,
    Builtins,
    Keys,
    Methods,
    methods_of,
)
from ..ops import Parameters, ProbeLabel, UnaryOperator
from ..program import Var
from ..strategies import generator, instance, instance_maker, known, maybe, nested, pick, variable
from ..types import ANY, ARRAY, FUNCTION, NUMBER, OBJECT, STRING, Key

NUMBER_ARRAYS = tuple(c for c in TYPED_ARRAY_CONSTRUCTORS if "Big" not in c.name)
ELEMENT_SIZE = {"Int8Array": 1, "Uint8Array": 1, "Uint8ClampedArray": 1, "Int16Array": 2, "Uint16Array": 2, "Float16Array": 2,
                "Int32Array": 4, "Uint32Array": 4, "Float32Array": 4, "Float64Array": 8, "BigInt64Array": 8, "BigUint64Array": 8}
YEARS = (1970, 2000, 2024, 1969, 1900, 1, 0, 99, 100, 9999, 10000, 275760, 275761, -1, -271821)
MONTHS = (0, 1, 11, 12, -1, 5)
DAYS = (1, 28, 29, 31, 0, 32, -1)
CLOCK = (0, 1, 23, 24, 59, 60, 999, 1000, -1)
EPOCH_MS = (0, 1, -1, 86400000, 1700000000000, 8.64e15, 8.64e15 + 1, -8.64e15, 951782400000, 1e21)
RADIXES = (2, 8, 10, 16, 36, 0, 1, 37, 3)
DIGITS = (0, 1, 2, 5, 10, 20, 21, 100, -1)

def _text(draw, b: Builder) -> Var:
    return b.load_string(draw(st.sampled_from(TEXTS + INTERESTING_STRINGS)))


def _number(b: Builder, v: float) -> Var:
    """A number literal for `v`: an integer or a float, negative through a unary minus."""
    lit = b.load_int(abs(v)) if isinstance(v, int) else b.load_float(abs(v))
    return b.unary(UnaryOperator.MINUS, lit) if v < 0 else lit


def _small(draw, b: Builder, *, signed: bool = True) -> Var:
    return _number(b, draw(st.integers(-4 if signed else 0, 12)))


# ------------------------------------------------------------------------------- buffers and views
@instance_maker(ARRAY_BUFFER)
@generator("array_buffer", family="api", weight=3, produces=ARRAY_BUFFER)
@st.composite
def array_buffer(draw, b: Builder) -> Var:
    """`new ArrayBuffer(n)`, sometimes sliced."""
    buf = b.construct(b.builtin(Builtins.ARRAY_BUFFER), [b.load_int(draw(st.sampled_from((16, 8, 0, 1, 24, 64, 7))))])
    if draw(maybe(0.2)):
        buf = b.call_method(buf, Methods.ARRAY_BUFFER_SLICE, [_small(draw, b), _small(draw, b)])
    return b.declare(buf)


@instance_maker(DATA_VIEW)
@generator("data_view", family="api", weight=8, produces=DATA_VIEW)
@st.composite
def data_view(draw, b: Builder) -> Var:
    """A DataView over a fresh 16- or 24-byte buffer (whole, or from an offset with a length),
    written and read back through accessors of drawn types and byte orders at offsets that
    mostly fit."""
    size = draw(st.sampled_from((16, 24)))
    buf = b.declare(b.construct(b.builtin(Builtins.ARRAY_BUFFER), [b.load_int(size)]))
    args = [buf]
    if draw(maybe(0.4)):
        args.append(b.load_int(draw(st.sampled_from((0, 1, 4, 8)))))
        if draw(maybe(0.5)):
            args.append(b.load_int(draw(st.sampled_from((0, 1, 4, 8)))))
    view = b.declare(b.construct(b.builtin(Builtins.DATA_VIEW), args))
    accessors = [m for m in methods_of("DataView") if m.name.startswith(("get", "set"))]
    for _ in range(draw(st.integers(0, 3))):
        m = pick(draw, accessors)
        offset = b.load_int(draw(st.sampled_from((0, 0, 1, 2, 4, 7, 8, 15, 16, 23, 24))))
        call = [offset]
        if m.name.startswith("set"):
            call.append(draw(variable(b, m.params[1])) if len(m.params) > 1 else draw(variable(b, NUMBER)))
        if draw(maybe(0.5)):
            call.append(b.load_bool(draw(st.booleans())))
        with b.try_() as t:
            b.declare(b.call_method(view, m, call))
            with t.catch():
                b.probe(ProbeLabel.CATCH)
    return view


@generator("typed_array_from", family="api", weight=8, produces=TYPED_ARRAY)
@st.composite
def typed_array_from(draw, b: Builder) -> Var:
    """A typed array from an array of numbers, from another typed array, from a set, or over a
    buffer with a byte offset and a length that fit its element size."""
    ctor = draw(st.sampled_from(NUMBER_ARRAYS))
    form = draw(st.integers(0, 6))
    if form >= 5:                       # the statics every typed array constructor inherits: Int8Array.from, .of
        if form == 5:
            args = [draw(variable(b, draw(st.sampled_from((ARRAY, SET, TYPED_ARRAY, STRING)))))]
            if draw(maybe(0.4)):
                args.append(draw(variable(b, FUNCTION)))
            return b.declare(b.call_computed_method(b.builtin(ctor), b.load_string(Keys.FROM.name), args))
        values = [_number(b, v) for v in draw(st.lists(st.integers(-300, 300), max_size=4))]
        return b.declare(b.call_computed_method(b.builtin(ctor), b.load_string(Keys.OF.name), values))
    if form <= 1:
        values = draw(st.lists(st.one_of(st.sampled_from(INTERESTING_INTEGERS), st.integers(-300, 300)), max_size=8))
        source = b.create_int_array(values) if values and draw(st.booleans()) else b.create_float_array(
            draw(st.lists(st.sampled_from(INTERESTING_FLOATS), min_size=1, max_size=6)))
        return b.declare(b.construct(b.builtin(ctor), [source]))
    if form == 2:
        return b.declare(b.construct(b.builtin(ctor), [draw(variable(b, TYPED_ARRAY))]))
    if form == 3:
        return b.declare(b.construct(b.builtin(ctor), [b.construct(b.builtin(Builtins.SET), [b.create_int_array(
            draw(st.lists(st.integers(0, 300), min_size=1, max_size=5)))])]))
    size = ELEMENT_SIZE.get(ctor.name, 1)
    buf = b.declare(b.construct(b.builtin(Builtins.ARRAY_BUFFER), [b.load_int(size * draw(st.integers(1, 4)) + (1 if draw(maybe(0.1)) else 0))]))
    args = [buf]
    if draw(maybe(0.6)):
        args.append(b.load_int(size * draw(st.integers(0, 2))))
        if draw(maybe(0.5)):
            args.append(b.load_int(draw(st.integers(0, 2))))
    ta = b.declare(b.construct(b.builtin(ctor), args))
    for key in draw(st.lists(st.sampled_from((Keys.BYTE_LENGTH, Keys.BYTE_OFFSET, Keys.LENGTH, Keys.BUFFER)), max_size=2)):
        b.declare(b.get_property(ta, key))
    return ta


# ------------------------------------------------------------------------------- dates
@instance_maker(DATE)
@generator("date_from_parts", family="api", weight=6, produces=DATE)
@st.composite
def date_from_parts(draw, b: Builder) -> Var:
    """`new Date(year, month, ...)` with two to seven parts, `new Date(milliseconds)`, or
    `new Date(Date.UTC(...))`. Never `new Date()`: the harness's clock is fixed, but a date that
    does not depend on it says more."""
    date = b.builtin(Builtins.DATE)
    form = draw(st.integers(0, 3))
    if form == 0:
        return b.declare(b.construct(date, [_number(b, draw(st.sampled_from(EPOCH_MS)))]))
    pools = (YEARS, MONTHS, DAYS, CLOCK, CLOCK, CLOCK, CLOCK)
    parts = [_number(b, draw(st.sampled_from(pool))) for pool in pools[:draw(st.integers(2, 7))]]
    if form == 1:
        return b.declare(b.construct(date, [b.call_method(date, Methods.DATE_CTOR_UTC, parts)]))
    return b.declare(b.construct(date, parts))


@generator("date_from_string", family="api", weight=6)
@st.composite
def date_from_string(draw, b: Builder) -> Var:
    """`new Date(text)` or `Date.parse(text)` over ISO forms, the legacy forms and things that are not dates."""
    date = b.builtin(Builtins.DATE)
    text = b.load_string(draw(st.sampled_from(DATE_TEXTS)))
    if draw(st.booleans()):
        return b.declare(b.call_method(date, Methods.DATE_CTOR_PARSE, [text]))
    d = b.declare(b.construct(date, [text]))
    b.declare(b.call_method(d, Methods.DATE_GET_TIME, []))
    return d


@generator("date_fields", family="api", weight=6, inputs=(DATE,))
@st.composite
def date_fields(draw, b: Builder, d: Var) -> Var:
    """A setter with values near the field's limits, then a getter or a formatter that does not
    throw for an invalid date."""
    d = draw(instance(b, d, DATE))
    setters = [m for m in methods_of("Date") if m.name.startswith("set")]
    readers = [m for m in methods_of("Date") if m.name.startswith(("get", "to")) and m.name not in ("toISOString", "toJSON")]
    if setters and draw(maybe(0.7)):
        m = pick(draw, setters)
        pool = YEARS if "Year" in m.name else MONTHS if "Month" in m.name else DAYS if "Date" in m.name else \
            EPOCH_MS if "Time" in m.name else CLOCK
        n = draw(st.integers(1, max(1, len(m.overloads[-1]) if m.overloads else 1)))
        args = []
        for _ in range(n):
            args.append(_number(b, draw(st.sampled_from(pool))))
            pool = CLOCK if pool is not YEARS else MONTHS
        b.declare(b.call_method(d, m, args))
    return b.declare(b.call_method(d, pick(draw, readers), []))


# ------------------------------------------------------------------------------- collections
@instance_maker(MAP)
@generator("map_from_entries", family="api", weight=3, produces=MAP)
@st.composite
def map_from_entries(draw, b: Builder) -> Var:
    """`new Map([[k, v], ...])`, or a WeakMap from object keys."""
    weak = draw(maybe(0.2))
    entries = [b.create_array([draw(variable(b, OBJECT if weak else ANY)), draw(variable(b))])
               for _ in range(draw(st.integers(0, 4)))]
    return b.declare(b.construct(b.builtin(Builtins.WEAK_MAP if weak else Builtins.MAP), [b.create_array(entries)]))


@instance_maker(SET)
@generator("set_from_values", family="api", weight=3, produces=SET)
@st.composite
def set_from_values(draw, b: Builder) -> Var:
    """`new Set(iterable)` from an array, a string or another set."""
    form = draw(st.integers(0, 3))
    if form == 0:
        source = b.create_int_array(draw(st.lists(st.integers(0, 6), max_size=8)))
    elif form == 1:
        source = b.create_array(draw(st.lists(variable(b), max_size=5)))
    elif form == 2:
        source = _text(draw, b)
    else:
        source = draw(variable(b, SET))
    return b.declare(b.construct(b.builtin(Builtins.SET), [source]))


# ------------------------------------------------------------------------------- text formats
@generator("json_text", family="api", weight=6, block=True)
@st.composite
def json_text(draw, b: Builder) -> Var:
    """`JSON.parse(text)` over texts that parse and texts that do not, with or without a reviver;
    `JSON.stringify(value, replacer, indent)` with a function or an array of keys as the replacer."""
    json = b.builtin(Builtins.JSON)
    if draw(st.booleans()):
        args = [b.load_string(draw(st.sampled_from(JSON_TEXTS)))]
        if draw(maybe(0.4)):
            with b.plain_function(Parameters(2), types=[STRING, ANY]) as (reviver, (k, v)):
                b.probe()
                kind = draw(st.integers(0, 3))
                if kind <= 1:
                    b.do_return(v)
                elif kind == 2:
                    b.do_return(b.this())
            args.append(reviver)
        with b.try_() as t:
            b.declare(b.call_method(json, Methods.JSON_PARSE, args))
            with t.catch():
                b.probe(ProbeLabel.CATCH)
        return json
    args = [draw(variable(b, draw(st.sampled_from((OBJECT, ARRAY, ANY)))))]
    kind = draw(st.integers(0, 3))
    if kind == 1:
        with b.plain_function(Parameters(2), types=[STRING, ANY]) as (replacer, (k, v)):
            b.do_return(v if draw(maybe(0.7)) else k)
        args.append(replacer)
    elif kind == 2:
        args.append(b.create_array([b.load_string(k.name) for k in draw(st.lists(st.sampled_from((Keys.A, Keys.B, Keys.X, Keys.LENGTH)), max_size=3))]))
    elif kind == 3:
        args.append(b.load_null())
    if kind and draw(maybe(0.6)):
        if len(args) == 1:
            args.append(b.load_null())
        args.append(b.load_int(draw(st.sampled_from((0, 1, 2, 10, 11)))) if draw(st.booleans())
                    else b.load_string(draw(st.sampled_from(TEXTS))))
    return b.declare(b.call_method(json, Methods.JSON_STRINGIFY, args))


@generator("uri_coding", family="api", weight=4)
@st.composite
def uri_coding(draw, b: Builder) -> None:
    """`encodeURI`, `decodeURIComponent`, `escape`, `unescape` and the others over text with
    reserved characters, multi-byte sequences, and broken or truncated escapes."""
    f = draw(st.sampled_from((Builtins.ENCODE_URI, Builtins.ENCODE_URI_COMPONENT, Builtins.DECODE_URI,
                              Builtins.DECODE_URI_COMPONENT, Builtins.ESCAPE, Builtins.UNESCAPE)))
    text = b.load_string(draw(st.sampled_from(ENCODED_TEXTS)))
    with b.try_() as t:
        once = b.call_function(b.builtin(f), [text])
        if draw(maybe(0.3)):
            once = b.call_function(b.builtin(draw(st.sampled_from((Builtins.DECODE_URI_COMPONENT, Builtins.UNESCAPE, Builtins.ENCODE_URI)))), [once])
        b.declare(once)
        with t.catch():
            b.probe(ProbeLabel.CATCH)


@generator("number_text", family="api", weight=6)
@st.composite
def number_text(draw, b: Builder) -> Var:
    """Numbers to and from text: `parseInt(text, radix)`, `parseFloat`, `Number(text)`, and
    `toString(radix)`, `toFixed`, `toPrecision`, `toExponential` with digit counts at and past
    their limits (those past throw a RangeError, caught)."""
    form = draw(st.integers(0, 5))
    text = b.load_string(draw(st.sampled_from(NUMBER_TEXTS)))
    if form == 0:
        args = [text] + ([b.load_int(draw(st.sampled_from(RADIXES)))] if draw(maybe(0.6)) else [])
        return b.declare(b.call_function(b.builtin(Builtins.PARSE_INT), args))
    if form == 1:
        return b.declare(b.call_function(b.builtin(Builtins.PARSE_FLOAT), [text]))
    if form == 2:
        return b.declare(b.call_function(b.builtin(Builtins.NUMBER), [text]))
    n = draw(variable(b, NUMBER))
    m, pool = draw(st.sampled_from(((Methods.NUMBER_TO_STRING, RADIXES), (Methods.NUMBER_TO_FIXED, DIGITS),
                                    (Methods.NUMBER_TO_PRECISION, DIGITS), (Methods.NUMBER_TO_EXPONENTIAL, DIGITS))))
    arg = _number(b, draw(st.sampled_from(pool)))
    out = None
    with b.try_() as t:
        out = b.declare(b.call_method(n, m, [arg]))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out


@generator("string_text", family="api", weight=10)
@st.composite
def string_text(draw, b: Builder) -> Var:
    """String methods on text with something in it (accents that compose, astral characters, lone
    surrogates, padding) and arguments in range: `padStart(12, "ab")`, `repeat(3)`,
    `normalize("NFD")`, `at(-1)`, `substr(-3, 2)`, `String.fromCodePoint`, `String.raw`."""
    s = _text(draw, b) if draw(maybe(0.7)) else draw(variable(b, STRING))
    form = draw(st.integers(0, 11))
    get = Methods.get
    if form == 0:
        pad = draw(st.sampled_from((Methods.STRING_PAD_START, Methods.STRING_PAD_END)))
        args = [b.load_int(draw(st.integers(0, 24)))] + ([_text(draw, b)] if draw(maybe(0.6)) else [])
        return b.declare(b.call_method(s, pad, args))
    if form == 1:
        return b.declare(b.call_method(s, Methods.STRING_REPEAT, [b.load_int(draw(st.integers(0, 5)))]))
    if form == 2:
        with b.try_() as t:
            b.declare(b.call_method(s, Methods.STRING_NORMALIZE, [b.load_string(draw(st.sampled_from(NORMAL_FORMS)))]))
            with t.catch():
                b.probe(ProbeLabel.CATCH)
        return s
    if form == 3:
        m = draw(st.sampled_from((Methods.STRING_AT, Methods.STRING_CODE_POINT_AT, Methods.STRING_CHAR_AT, Methods.STRING_CHAR_CODE_AT)))
        return b.declare(b.call_method(s, m, [_small(draw, b)]))
    if form == 4:
        m = draw(st.sampled_from((Methods.STRING_SUBSTR, Methods.STRING_SUBSTRING, Methods.STRING_SLICE)))
        return b.declare(b.call_method(s, m, [_small(draw, b)] + ([_small(draw, b)] if draw(maybe(0.7)) else [])))
    if form == 5:
        m = draw(st.sampled_from((Methods.STRING_STARTS_WITH, Methods.STRING_ENDS_WITH, Methods.STRING_INCLUDES,
                                  Methods.STRING_INDEX_OF, Methods.STRING_LAST_INDEX_OF)))
        return b.declare(b.call_method(s, m, [_text(draw, b)] + ([_small(draw, b)] if draw(maybe(0.5)) else [])))
    if form == 6:
        names = ("STRING_TRIM", "STRING_TRIM_START", "STRING_TRIM_END", "STRING_TRIM_LEFT", "STRING_TRIM_RIGHT",
                 "STRING_TO_LOCALE_LOWER_CASE", "STRING_TO_LOCALE_UPPER_CASE", "STRING_TO_LOWER_CASE", "STRING_TO_UPPER_CASE",
                 "STRING_IS_WELL_FORMED", "STRING_TO_WELL_FORMED")
        ms = [get(n) for n in names if get(n) is not None]
        return b.declare(b.call_method(s, pick(draw, ms), []))
    if form == 7:
        return b.declare(b.call_method(s, Methods.STRING_LOCALE_COMPARE, [_text(draw, b)]))
    if form == 8:
        return b.declare(b.call_method(s, Methods.STRING_CONCAT, [draw(variable(b)) for _ in range(draw(st.integers(1, 3)))]))
    if form == 9:
        points = [b.load_int(v) for v in draw(st.lists(st.sampled_from((0x41, 0xE9, 0xFFFF, 0x10000, 0x1F600, 0x10FFFF, 0xD800)), min_size=1, max_size=3))]
        m = draw(st.sampled_from((Methods.STRING_CTOR_FROM_CODE_POINT, Methods.STRING_CTOR_FROM_CHAR_CODE)))
        return b.declare(b.call_method(b.builtin(Builtins.STRING), m, points))
    if form == 10:
        raw = b.create_array([_text(draw, b) for _ in range(draw(st.integers(0, 3)))])
        with b.object_literal() as lit:
            lit.add_property(Keys.RAW, raw)
        subs = [draw(variable(b)) for _ in range(draw(st.integers(0, 3)))]
        return b.declare(b.call_method(b.builtin(Builtins.STRING), Methods.STRING_CTOR_RAW, [lit.result, *subs]))
    return b.declare(b.call_method(s, Methods.STRING_SPLIT, [_text(draw, b)] + ([_small(draw, b, signed=False)] if draw(maybe(0.3)) else [])))


# ------------------------------------------------------------------------------- arrays and reflection
@generator("array_from", family="api", weight=6, block=True)
@st.composite
def array_from(draw, b: Builder) -> Var:
    """`Array.from` over an array, a string, a set, a map or an array-like object, with or without
    a mapping function; `Array.of`."""
    arr = b.builtin(Builtins.ARRAY)
    form = draw(st.integers(0, 5))
    if form == 0:
        return b.declare(b.call_method(arr, Methods.ARRAY_CTOR_OF, [draw(variable(b)) for _ in range(draw(st.integers(0, 4)))]))
    if form == 1:
        source = _text(draw, b)
    elif form == 2:
        source = draw(variable(b, draw(st.sampled_from((SET, MAP, TYPED_ARRAY)))))
    elif form == 3:
        length = b.load_int(draw(st.integers(0, 4)))
        elements = [(i, draw(variable(b))) for i in draw(st.lists(st.integers(0, 4), max_size=3, unique=True))]
        with b.object_literal() as lit:
            lit.add_property(Keys.LENGTH, length)
            for i, v in elements:
                lit.add_element(i, v)
        source = lit.result
    else:
        source = draw(variable(b, ARRAY))
    args = [source]
    if draw(maybe(0.4)):
        with b.plain_function(Parameters(2), types=[ANY, NUMBER]) as (f, (v, i)):
            b.do_return(v if draw(st.booleans()) else i)
        args.append(f)
    return b.declare(b.call_method(arr, Methods.ARRAY_CTOR_FROM, args))


@generator("reflect_call", family="api", weight=5, inputs=(OBJECT,), block=True)
@st.composite
def reflect_call(draw, b: Builder, obj: Var) -> Var:
    """`Reflect.set` with a receiver, `Reflect.defineProperty` with a descriptor,
    `Reflect.getOwnPropertyDescriptor`, `Reflect.deleteProperty`, `Reflect.construct` with a
    new target, `Reflect.ownKeys`."""
    reflect = b.builtin(Builtins.REFLECT)
    key = b.load_string(draw(st.sampled_from((Keys.A, Keys.B, Keys.X, Keys.LENGTH, Keys.INDEX_0, Keys.PROTOTYPE))).name)
    form = draw(st.integers(0, 9))
    if form == 6:
        args = [obj, key] + ([draw(variable(b, OBJECT))] if draw(st.booleans()) else [])
        return b.declare(b.call_method(reflect, Methods.REFLECT_GET, args))
    if form == 7:
        return b.declare(b.call_method(reflect, Methods.REFLECT_HAS, [obj, key]))
    if form == 8:
        proto = draw(variable(b, OBJECT)) if draw(maybe(0.7)) else b.load_null()
        return b.declare(b.call_method(reflect, Methods.REFLECT_SET_PROTOTYPE_OF, [obj, proto]))
    if form == 9:
        f = draw(variable(b, FUNCTION))
        return b.declare(b.call_method(reflect, Methods.REFLECT_APPLY, [f, obj, b.create_array(draw(st.lists(variable(b), max_size=3)))]))
    if form == 0:
        args = [obj, key, draw(variable(b))] + ([draw(variable(b, OBJECT))] if draw(st.booleans()) else [])
        return b.declare(b.call_method(reflect, Methods.REFLECT_SET, args))
    if form == 1:
        data = draw(st.booleans())
        value = draw(variable(b)) if data else draw(variable(b, FUNCTION))
        flags = [(k, b.load_bool(draw(st.booleans()))) for k in draw(st.lists(st.sampled_from(
            (Keys.ENUMERABLE, Keys.CONFIGURABLE) + ((Keys.WRITABLE,) if data else ())), max_size=3, unique=True))]
        with b.object_literal() as lit:
            lit.add_property(Keys.VALUE if data else Keys.GET, value)
            for k, flag in flags:
                lit.add_property(k, flag)
        return b.declare(b.call_method(reflect, Methods.REFLECT_DEFINE_PROPERTY, [obj, key, lit.result]))
    if form == 2:
        return b.declare(b.call_method(reflect, Methods.REFLECT_GET_OWN_PROPERTY_DESCRIPTOR, [obj, key]))
    if form == 3:
        return b.declare(b.call_method(reflect, Methods.REFLECT_DELETE_PROPERTY, [obj, key]))
    if form == 4:
        with b.plain_function(Parameters(1), types=[ANY]) as (ctor, (x,)):
            b.set_property(b.this(), Keys.X, x)
        args = [ctor, b.create_array([draw(variable(b))])] + ([b.builtin(draw(st.sampled_from((Builtins.OBJECT, Builtins.ARRAY, Builtins.MAP))))] if draw(st.booleans()) else [])
        return b.declare(b.call_method(reflect, Methods.REFLECT_CONSTRUCT, args))
    return b.declare(b.call_method(reflect, Methods.REFLECT_OWN_KEYS, [obj]))


@st.composite
def descriptor(draw, b: Builder) -> Var:
    """A property descriptor object: a data one with a value, or an accessor one with a getter."""
    data = draw(st.booleans())
    value = draw(variable(b)) if data else draw(variable(b, FUNCTION))
    flags = [(k, b.load_bool(draw(st.booleans()))) for k in draw(st.lists(st.sampled_from(
        (Keys.ENUMERABLE, Keys.CONFIGURABLE) + ((Keys.WRITABLE,) if data else ())), max_size=3, unique=True))]
    with b.object_literal() as lit:
        lit.add_property(Keys.VALUE if data else Keys.GET, value)
        for k, flag in flags:
            lit.add_property(k, flag)
    return lit.result


@generator("object_reflection", family="api", weight=6, inputs=(OBJECT,), block=True)
@st.composite
def object_reflection(draw, b: Builder, obj: Var) -> Var:
    """`Object.create(proto, descriptors)`, `Object.defineProperties`, one property defined twice
    (the second definition is validated against the first), `Object.getOwnPropertyDescriptors`,
    `Object.fromEntries`, `Object.groupBy` and `Map.groupBy` where the target has them."""
    o = b.builtin(Builtins.OBJECT)
    form = draw(st.integers(0, 5))
    get = Methods.get
    if form <= 1:
        keys = draw(st.lists(st.sampled_from((Keys.A, Keys.B, Keys.X, Keys.LENGTH)), min_size=1, max_size=2, unique=True))
        descs = [(k, draw(descriptor(b))) for k in keys]
        with b.object_literal() as lit:
            for k, d in descs:
                lit.add_property(k, d)
        out = None
        with b.try_() as t:
            if form == 0:
                proto = obj if draw(maybe(0.7)) else b.load_null()
                out = b.declare(b.call_method(o, Methods.OBJECT_CTOR_CREATE, [proto, lit.result]))
            else:
                out = b.declare(b.call_method(o, Methods.OBJECT_CTOR_DEFINE_PROPERTIES, [obj, lit.result]))
            with t.catch():
                b.probe(ProbeLabel.CATCH)
        return out
    if form == 2:
        key = b.load_string(draw(st.sampled_from((Keys.A, Keys.B, Keys.X))).name)
        first, second = draw(descriptor(b)), draw(descriptor(b))
        with b.try_() as t:
            b.call_method(o, Methods.OBJECT_CTOR_DEFINE_PROPERTY, [obj, key, first])
            b.call_method(o, Methods.OBJECT_CTOR_DEFINE_PROPERTY, [obj, key, second])
            with t.catch():
                b.probe(ProbeLabel.CATCH)
        return b.declare(b.call_method(o, Methods.OBJECT_CTOR_GET_OWN_PROPERTY_DESCRIPTOR, [obj, key]))
    if form == 3:
        m = get("OBJECT_CTOR_GET_OWN_PROPERTY_DESCRIPTORS") or Methods.OBJECT_CTOR_GET_OWN_PROPERTY_NAMES
        return b.declare(b.call_method(o, m if draw(st.booleans()) else Methods.OBJECT_CTOR_GET_OWN_PROPERTY_SYMBOLS, [obj]))
    if form == 4:
        pairs = [b.create_array([draw(variable(b, STRING)), draw(variable(b))]) for _ in range(draw(st.integers(0, 3)))]
        source = b.create_array(pairs) if draw(maybe(0.7)) else draw(variable(b, MAP))
        return b.declare(b.call_method(o, Methods.OBJECT_CTOR_FROM_ENTRIES, [source]))
    group = [m for m in (get("OBJECT_CTOR_GROUP_BY"), get("MAP_CTOR_GROUP_BY")) if m is not None]
    if not group:
        return b.declare(b.call_method(o, Methods.OBJECT_CTOR_ENTRIES, [obj]))
    m = pick(draw, group)
    with b.plain_function(Parameters(2), types=[ANY, NUMBER]) as (f, (v, i)):
        b.do_return(v if draw(st.booleans()) else b.typeof(v))
    receiver = o if m.receiver == Methods.OBJECT_CTOR_CREATE.receiver else b.builtin(Builtins.MAP)
    return b.declare(b.call_method(receiver, m, [draw(variable(b, ARRAY)), f]))


# ------------------------------------------------------------------------------- generator objects
@generator("generator_protocol", family="api", weight=5, block=True, toggle="generators")
@st.composite
def generator_protocol(draw, b: Builder) -> None:
    """A generator object driven by hand: `next(value)` feeding the `yield`s, then `return(value)`
    or `throw(value)` while it is suspended inside a `try` with a `finally` (which may itself
    yield) or inside a `yield*` over another generator."""
    with b.generator_function(Parameters(0)) as (inner, _):
        b.yield_(draw(variable(b)))
        b.yield_(draw(variable(b)) if draw(maybe(0.7)) else None)      # a bare `yield` three times in ten
    with b.generator_function(Parameters(1), types=[ANY]) as (outer, (a,)):
        with b.try_() as t:
            got = b.declare(b.yield_(a))
            b.probe()
            if draw(st.booleans()):
                b.yield_each(b.call_function(inner, []))
            draw(nested(b))
            b.yield_(got)
            if draw(st.booleans()):
                with t.catch() as e:
                    b.probe(ProbeLabel.CATCH)
                    if draw(st.booleans()):
                        b.yield_(e)
            with t.finally_():
                b.probe()
                if draw(maybe(0.4)):
                    b.yield_(draw(variable(b)))
        b.do_return(a)
    g = b.declare(b.call_function(outer, [draw(variable(b))]))
    steps = draw(st.lists(st.sampled_from(GENERATOR_STEPS), min_size=1, max_size=5))
    with b.try_() as t:
        for step in steps:
            b.declare(b.call_computed_method(g, b.load_string(step), [draw(variable(b))] if draw(maybe(0.8)) else []))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    b.probe()


# ------------------------------------------------------------------------------- arrays that are not dense
ARRAY_WALKERS = ("SPLICE", "UNSHIFT", "JOIN", "INDEX_OF", "LAST_INDEX_OF")        # registry names of the methods called


@generator("array_like_method", family="api", weight=6)
@st.composite
def array_like_method(draw, b: Builder) -> Var | None:
    """`splice`, `unshift`, `join`, `indexOf` or `lastIndexOf` on a receiver that takes the
    method off its fast path over a dense array: an object with a `length` and some index
    members (through `Array.prototype.m.call`), an array written far past its end, an array
    literal with empty slots, or an array whose `length` is not writable (the methods that
    change it throw, caught)."""
    form = draw(st.integers(0, 3))
    values = draw(st.lists(variable(b), min_size=1, max_size=4))
    if form == 0:
        length = b.load_int(draw(st.sampled_from((0, 2, 3, 5, 9))))
        with b.object_literal() as lit:
            lit.add_property(Keys.LENGTH, length)
            for i, value in zip(draw(st.lists(st.integers(0, 5), min_size=len(values), max_size=len(values), unique=True)), values):
                lit.add_element(i, value)
        receiver = lit.result
    elif form == 1:
        receiver = b.declare(b.create_array(values))
        b.set_element(receiver, draw(st.sampled_from((20, 100, 5000))), draw(variable(b)))
    elif form == 2:
        receiver = b.declare(b.create_array(values + values, [draw(st.integers(0, len(values)))]))
    else:
        receiver = b.declare(b.create_array(values))
        no = b.load_bool(False)
        with b.object_literal() as fixed:
            fixed.add_property(Key("writable"), no)
        b.call_method(b.builtin(Builtins.OBJECT), Methods.OBJECT_CTOR_DEFINE_PROPERTY, [receiver, b.load_string(Keys.LENGTH.name), fixed.result])
    name = draw(st.sampled_from(ARRAY_WALKERS))
    if name == "SPLICE":
        args = [b.load_int(draw(st.integers(0, 3))), b.load_int(draw(st.integers(0, 3))), *draw(st.lists(variable(b), max_size=2))]
    elif name == "UNSHIFT":
        args = draw(st.lists(variable(b), min_size=1, max_size=2))
    elif name == "JOIN":
        args = [_text(draw, b)] if draw(st.booleans()) else []
    else:
        args = [pick(draw, values)]
    out = None
    with b.try_() as t:
        if form == 0:
            prototype = b.get_property(b.builtin(Builtins.ARRAY), Keys.PROTOTYPE)
            out = b.declare(b.call_method(b.get_property(prototype, Keys.get(name)), Methods.FUNCTION_CALL, [receiver, *args]))
        else:
            out = b.declare(b.call_method(receiver, Methods.get("ARRAY_" + name), args))
        b.declare(b.get_property(receiver, Keys.LENGTH))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out


@generator("typed_array_copy", family="api", weight=5)
@st.composite
def typed_array_copy(draw, b: Builder) -> Var | None:
    """`ta.set(source, offset)` from an array, from another typed array, from a part of itself and
    from a view of another element size over the same buffer, and `ta.subarray(begin, end)`; the
    offsets mostly fit, and one that does not is a RangeError, caught."""
    ta = draw(known(b, TYPED_ARRAY))
    if not b.type_of(ta).Is(TYPED_ARRAY):
        ta = b.declare(b.construct(b.builtin(draw(st.sampled_from(NUMBER_ARRAYS))), [b.load_int(draw(st.sampled_from((8, 4, 16, 0))))]))
    form = draw(st.integers(0, 4))
    offset = [_small(draw, b)] if draw(maybe(0.7)) else []
    out = None
    with b.try_() as t:
        if form == 0:
            source = b.create_int_array(draw(st.lists(st.integers(-300, 300), min_size=1, max_size=4)))
            out = b.declare(b.call_method(ta, Methods.TYPED_ARRAY_SET, [source, *offset]))
        elif form == 1:
            out = b.declare(b.call_method(ta, Methods.TYPED_ARRAY_SET, [draw(variable(b, draw(st.sampled_from((TYPED_ARRAY, STRING, ARRAY))))), *offset]))
        elif form == 2:
            part = b.declare(b.call_method(ta, Methods.TYPED_ARRAY_SUBARRAY, [_small(draw, b), _small(draw, b)]))
            out = b.declare(b.call_method(ta, Methods.TYPED_ARRAY_SET, [part, *offset]))
        elif form == 3:
            other = b.declare(b.construct(b.builtin(draw(st.sampled_from(NUMBER_ARRAYS))), [b.get_property(ta, Keys.BUFFER)]))
            out = b.declare(b.call_method(other, Methods.TYPED_ARRAY_SET, [ta, *offset]))
        else:
            out = b.declare(b.call_method(ta, Methods.TYPED_ARRAY_SUBARRAY, [_small(draw, b) for _ in range(draw(st.integers(0, 2)))]))
            b.declare(b.get_property(out, Keys.LENGTH))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out
