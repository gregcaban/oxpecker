"""Regular expressions: literals drawn as pattern trees (`il.regexp`) and the calls that run them.

A regexp literal alone runs only the pattern compiler. The engine itself runs when a string is
matched against it, so each generator here builds the call and a subject string derived from the
pattern (`regexp.subjects`), which is what makes `exec` answer with a match and not with null.
In the campaign of 2026-11-17 a regexp literal appeared in 9 % of programs and reached a call
that runs it in 0.3 %."""

from __future__ import annotations

from hypothesis import strategies as st

from .. import regexp as rx
from ..builder import Builder
from ..environment import LEGACY_REGEXP_TEXTS, REGEXP, REGEXP_FEATURES, REGEXP_SYMBOL_METHODS, TEXTS, Builtins, Keys, Methods
from ..ops import LoadRegExp, Parameters, ProbeLabel, RegExpFlag
from ..program import Var
from ..strategies import generator, instance, instance_maker, maybe, pick, syntax_ok, variable
from ..types import ARRAY, FUNCTION, STRING, Key
from .calls import defining_op

FLAG_SETS: tuple[RegExpFlag, ...] = (
    RegExpFlag.NONE, RegExpFlag.NONE, RegExpFlag.GLOBAL, RegExpFlag.GLOBAL, RegExpFlag.IGNORE_CASE,
    RegExpFlag.GLOBAL | RegExpFlag.IGNORE_CASE, RegExpFlag.MULTILINE, RegExpFlag.STICKY, RegExpFlag.DOT_ALL,
    RegExpFlag.UNICODE, RegExpFlag.GLOBAL | RegExpFlag.UNICODE, RegExpFlag.GLOBAL | RegExpFlag.MULTILINE,
    RegExpFlag.STICKY | RegExpFlag.GLOBAL, RegExpFlag.UNICODE | RegExpFlag.IGNORE_CASE,
)
FLAG_LETTERS: tuple[tuple[RegExpFlag, str], ...] = (
    (RegExpFlag.GLOBAL, "g"), (RegExpFlag.IGNORE_CASE, "i"), (RegExpFlag.MULTILINE, "m"), (RegExpFlag.DOT_ALL, "s"),
    (RegExpFlag.UNICODE, "u"), (RegExpFlag.STICKY, "y"))
MATCH_KEYS = (Keys.INDEX, Keys.INPUT, Keys.GROUPS, Keys.LENGTH, Keys.INDEX_0, Keys.INDEX_1, Keys.INDEX_2)
REGEXP_KEYS = (Keys.SOURCE, Keys.FLAGS, Keys.GLOBAL, Keys.STICKY, Keys.UNICODE, Keys.IGNORE_CASE, Keys.MULTILINE,
               Keys.DOT_ALL, Keys.LAST_INDEX)
SYMBOL_METHOD_KEYS = (Keys.MATCH, Keys.REPLACE, Keys.SEARCH, Keys.SPLIT, Keys.MATCH_ALL)


def tree_of(b: Builder, v: Var):
    """The pattern tree behind `v` when it is a regexp literal drawn as one (through declarations)."""
    op = defining_op(b, v)
    return op.tree if isinstance(op, LoadRegExp) else None


@st.composite
def literal(draw, b: Builder, *, need: RegExpFlag = RegExpFlag.NONE) -> Var:
    return b.load_regexp_tree(draw(rx.trees(REGEXP_FEATURES)), draw(st.sampled_from(FLAG_SETS)) | need)


@st.composite
def subject(draw, b: Builder, re: Var) -> Var:
    """A string to match `re` against: derived from its pattern when that is known, else any string."""
    tree = tree_of(b, re)
    if tree is None or draw(maybe(0.1)):
        return draw(variable(b, STRING))
    return b.load_string(draw(rx.subjects(tree)))


@instance_maker(REGEXP)
@generator("regexp_tree", family="values", weight=8, produces=REGEXP)
@st.composite
def regexp_tree(draw, b: Builder) -> Var:
    """A regexp literal whose pattern is a drawn tree of alternations, groups, quantifiers, classes,
    assertions and backreferences, with drawn flags."""
    return draw(literal(b))


CHAIN = "optional-chaining"          # the reads of a match that may be null are `?.` where the target parses it


@generator("regexp_constructor", family="api", weight=4, produces=REGEXP)
@st.composite
def regexp_constructor(draw, b: Builder) -> Var:
    """`new RegExp(pattern, flags)` from strings, `RegExp(re)`, `new RegExp(re, flags)`: the
    constructor's own paths (a pattern compiled at run time, flags parsed from a string, copying)."""
    ctor = b.builtin(Builtins.REG_EXP)
    form = draw(st.integers(0, 3))
    flags = draw(st.sampled_from(FLAG_SETS))
    if form <= 1:
        tree = draw(rx.trees(REGEXP_FEATURES))
        flags = rx.flags_for(tree, flags, REGEXP_FEATURES)
        letters = "".join(ch for f, ch in FLAG_LETTERS if f in flags)
        args = [b.load_string(rx.render(tree))] + ([b.load_string(letters)] if letters or form == 1 else [])
        re = b.construct(ctor, args) if draw(st.booleans()) else b.call_function(ctor, args)
        b.declare(b.call_method(re, Methods.REG_EXP_EXEC, [b.load_string(draw(rx.subjects(tree)))]))
        return re
    source = draw(variable(b, REGEXP))
    if form == 2:
        return b.call_function(ctor, [source])
    letters = "".join(ch for f, ch in FLAG_LETTERS if f in flags and f is not RegExpFlag.UNICODE)
    return b.construct(ctor, [source, b.load_string(letters)])


@generator("regexp_exec", family="api", weight=10, inputs=(REGEXP,))
@st.composite
def regexp_exec(draw, b: Builder, re: Var) -> Var:
    """`re.exec(s)` or `re.test(s)` on a subject made for the pattern, then what the match holds:
    its index, its captures, its named groups."""
    re = draw(instance(b, re, REGEXP))
    s = draw(subject(b, re))
    if draw(maybe(0.25)):
        return b.declare(b.call_method(re, Methods.REG_EXP_TEST, [s]))
    m = b.declare(b.call_method(re, Methods.REG_EXP_EXEC, [s]))
    for key in draw(st.lists(st.sampled_from(MATCH_KEYS), max_size=3)):
        v = b.get_property(m, key, optional=syntax_ok(CHAIN))
        if key is Keys.GROUPS and REGEXP_FEATURES.named_groups and draw(st.booleans()):
            v = b.get_property(v, draw(st.sampled_from((Keys.G1, Keys.G2))), optional=syntax_ok(CHAIN))
        b.declare(v)
    return m


@generator("regexp_exec_loop", family="api", weight=5, block=True)
@st.composite
def regexp_exec_loop(draw, b: Builder) -> None:
    """A global or sticky regexp run several times over one subject: `lastIndex` advancing,
    resetting at the end, assigned by hand. The loop is counted, since a pattern that matches the
    empty string never moves `lastIndex` and a `while (re.exec(s))` would not end."""
    re = b.declare(draw(literal(b, need=draw(st.sampled_from((RegExpFlag.GLOBAL, RegExpFlag.STICKY))))))
    s = b.declare(draw(subject(b, re)))
    found = b.declare(b.create_array([]))
    with b.repeat(draw(st.integers(2, 5))):
        m = b.call_method(re, Methods.REG_EXP_EXEC, [s])
        b.call_method(found, Methods.ARRAY_PUSH, [b.get_property(m, Keys.INDEX_0, optional=syntax_ok(CHAIN)), b.get_property(re, Keys.LAST_INDEX)])
        if draw(maybe(0.2)):
            b.set_property(re, Keys.LAST_INDEX, draw(variable(b)))
    b.probe()


@generator("string_match", family="api", weight=8, inputs=(REGEXP,))
@st.composite
def string_match(draw, b: Builder, re: Var) -> Var:
    """`s.match(re)`, `s.search(re)`, or `s.matchAll(re)` collected into an array."""
    re = draw(instance(b, re, REGEXP))
    s = draw(subject(b, re))
    form = draw(st.integers(0, 3))
    if form <= 1:
        return b.declare(b.call_method(s, Methods.STRING_MATCH, [re]))
    if form == 2:
        return b.declare(b.call_method(s, Methods.STRING_SEARCH, [re]))
    it = b.call_method(s, Methods.STRING_MATCH_ALL, [draw(literal(b, need=RegExpFlag.GLOBAL)) if draw(maybe(0.9)) else re])
    return b.declare(b.call_method(b.builtin(Builtins.ARRAY), Methods.ARRAY_CTOR_FROM, [it]))


@st.composite
def replacement(draw, b: Builder) -> Var:
    """What to replace a match with: a string of `$` patterns and text, or a function that sees
    the match, its captures, the offset and the subject."""
    if draw(maybe(0.65)):
        return b.load_string("".join(draw(st.lists(st.sampled_from(rx.REPLACEMENT_PARTS), min_size=0, max_size=4))))
    if draw(maybe(0.3)):
        return draw(variable(b, FUNCTION))
    n = draw(st.integers(0, 4))
    with b.plain_function(Parameters(n), types=[STRING] * n) as (f, args):
        b.probe()
        if args and draw(maybe(0.8)):
            b.do_return(pick(draw, args))
        elif draw(st.booleans()):
            b.do_return(b.arguments())
    return f


@generator("string_replace", family="api", weight=10, inputs=(REGEXP,), block=True)
@st.composite
def string_replace(draw, b: Builder, re: Var) -> Var:
    """`s.replace(re, replacement)` or `s.replaceAll(re, replacement)` (the latter with a global regexp)."""
    re = draw(instance(b, re, REGEXP))
    s = draw(subject(b, re))
    if draw(maybe(0.3)):
        if draw(maybe(0.9)):
            re = draw(literal(b, need=RegExpFlag.GLOBAL))
            s = draw(subject(b, re))
        return b.declare(b.call_method(s, Methods.STRING_REPLACE_ALL, [re, draw(replacement(b))]))
    return b.declare(b.call_method(s, Methods.STRING_REPLACE, [re, draw(replacement(b))]))


@generator("string_split", family="api", weight=6, inputs=(REGEXP,))
@st.composite
def string_split(draw, b: Builder, re: Var) -> Var:
    """`s.split(re)` with or without a limit."""
    re = draw(instance(b, re, REGEXP))
    s = draw(subject(b, re))
    args = [re] + ([b.load_int(draw(st.sampled_from((0, 1, 2, 3, 10, 2 ** 32 - 1, 2 ** 32))))] if draw(maybe(0.4)) else [])
    return b.declare(b.call_method(s, Methods.STRING_SPLIT, args))


@generator("regexp_properties", family="api", weight=6, inputs=(REGEXP,), block=True)
@st.composite
def regexp_properties(draw, b: Builder, re: Var) -> Var:
    """A regexp's own surface: `source`, `flags` and the flag getters, `lastIndex` read and written,
    `toString`, and the symbol-named methods strings delegate to (`re[Symbol.replace](s, r)`)."""
    re = draw(instance(b, re, REGEXP))
    form = draw(st.integers(0, 5))
    if form <= 1:
        return b.declare(b.get_property(re, draw(st.sampled_from(REGEXP_KEYS))))
    if form == 5:
        # an own `exec` sends replace, split and match down their general paths (RegExpBuiltinExec is skipped)
        # a global regexp is matched until exec answers null: one that always answers an array would not end
        made = defining_op(b, re)
        loops = not isinstance(made, LoadRegExp) or bool(made.flags & (RegExpFlag.GLOBAL | RegExpFlag.STICKY))
        answer = b.load_null() if loops or draw(st.booleans()) else draw(variable(b, ARRAY))
        with b.plain_function(Parameters(1), types=[STRING]) as (exec_, _):
            b.probe()
            b.do_return(answer)
        b.set_property(re, Keys.EXEC, exec_)
        s = draw(subject(b, re))
        m = draw(st.sampled_from((Methods.STRING_REPLACE, Methods.STRING_SPLIT, Methods.STRING_MATCH, Methods.STRING_SEARCH)))
        out = None
        with b.try_() as t:
            out = b.declare(b.call_method(s, m, [re, b.load_string("-")] if m is Methods.STRING_REPLACE else [re]))
            with t.catch():
                b.probe(ProbeLabel.CATCH)
        return out
    if form == 2:
        b.set_property(re, Keys.LAST_INDEX, draw(variable(b)))
        return b.declare(b.call_method(re, Methods.REG_EXP_TEST, [draw(subject(b, re))]))
    if form == 3 or not REGEXP_SYMBOL_METHODS:
        return b.declare(b.call_method(re, Methods.REG_EXP_TO_STRING, []))
    key = draw(st.sampled_from(SYMBOL_METHOD_KEYS))
    name = b.get_property(b.builtin(Builtins.SYMBOL), key)
    args = [draw(subject(b, re))]
    if key is Keys.REPLACE:
        args.append(b.load_string("".join(draw(st.lists(st.sampled_from(rx.REPLACEMENT_PARTS), max_size=3)))))
    result = b.call_computed_method(re, name, args)
    if key is Keys.MATCH_ALL:
        result = b.call_method(b.builtin(Builtins.ARRAY), Methods.ARRAY_CTOR_FROM, [result])
    return b.declare(result)


LEGACY_FLAGS = ("", "", "i", "g", "u", "iu", "y", "m")


@generator("regexp_legacy_text", family="api", weight=5)
@st.composite
def regexp_legacy_text(draw, b: Builder) -> Var | None:
    """`new RegExp(text, flags)` over pattern text of the legacy grammar, which the pattern tree
    does not draw: octal escapes, a backreference past the last group, control and hex escapes,
    a named backreference with no named group, a brace that is no quantifier. With `u` most of
    them are a SyntaxError, caught; the others are matched against a string."""
    text = b.load_string(draw(st.sampled_from(LEGACY_REGEXP_TEXTS)))
    flags = b.load_string(draw(st.sampled_from(LEGACY_FLAGS)))
    subject_text = b.load_string(draw(st.sampled_from(TEXTS + LEGACY_REGEXP_TEXTS)))
    out = None
    with b.try_() as t:
        re = b.declare(b.construct(b.builtin(Builtins.REG_EXP), [text, flags]))
        out = b.declare(b.call_method(re, Methods.REG_EXP_EXEC, [subject_text]))
        b.declare(b.get_property(re, Keys.SOURCE))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out


@generator("regexp_own_exec", family="api", weight=4, block=True)
@st.composite
def regexp_own_exec(draw, b: Builder) -> Var | None:
    """A regexp with an `exec` of its own (which calls the builtin one), then `split`, `replace`
    or `match` of a string with it: the string methods may not use their fast paths over a
    regexp whose `exec` is not the builtin, and run the loop the specification writes. For
    `split` the regexp's constructor is half the time an object whose `Symbol.species` answers
    with the regexp itself, so the splitter is the one with the `exec`."""
    re = draw(literal(b))
    s = draw(subject(b, re))
    prototype = b.get_property(b.builtin(Builtins.REG_EXP), Keys.PROTOTYPE)
    builtin_exec = b.declare(b.get_property(prototype, Keys.EXEC))
    with b.plain_function(Parameters(1), types=[STRING]) as (own, args):
        b.probe()
        b.do_return(b.call_method(builtin_exec, Methods.FUNCTION_CALL, [b.this(), args[0]]))
    b.set_property(re, Keys.EXEC, own)
    form = draw(st.integers(0, 3))
    if form <= 1 and draw(st.booleans()):
        with b.plain_function(Parameters(2)) as (species, _):
            b.do_return(re)
        symbol = b.get_property(b.builtin(Builtins.SYMBOL), Keys.SPECIES)
        with b.object_literal() as constructor:
            constructor.add_computed(symbol, species)
        b.set_property(re, Key("constructor"), constructor.result)
    out = None
    with b.try_() as t:
        if form <= 1:
            limit = [b.load_int(draw(st.integers(0, 3)))] if draw(maybe(0.3)) else []
            out = b.declare(b.call_method(s, Methods.STRING_SPLIT, [re, *limit]))
        elif form == 2:
            out = b.declare(b.call_method(s, Methods.STRING_REPLACE, [re, b.load_string(draw(st.sampled_from(TEXTS)))]))
        else:
            out = b.declare(b.call_method(s, Methods.STRING_MATCH, [re]))
        with t.catch():
            b.probe(ProbeLabel.CATCH)
    return out
