"""Regular expression patterns as trees.

A pattern is a tree of the nodes below, never text: the generators draw a tree, the mutators
rewrite one node of it, and `render` is the only place that spells pattern syntax (called by the
builder, as the lifter is the only place that spells JavaScript). Validity comes from the
rendering, not from the drawing:

  * a backreference names "the n-th capturing group, counted modulo how many there are", so it
    always refers to a group that exists (with no group it renders as an empty group);
  * named groups are named by position (`g1`, `g2`, ...), so names are unique;
  * a named backreference refers to a named group that is not inside another group: Rhino
    rejects `((?<a>x))\\k<a>` as "Invalid named capture referenced" (1.9.2 and master 4c3d79b),
    which the specification allows; a reference before its group or inside it is accepted;
  * a quantifier over a term that holds a lookaround anywhere is left out: the `u` flag forbids
    one directly on a lookaround, and Rhino also rejects `(?:(?=a)b)*` under `u` and
    `(?:(?<=a)b)+` under any flags ("Invalid quantifier");
  * every character outside printable ASCII is written as a `\\uXXXX` escape, so a pattern never
    holds a line terminator or a lone surrogate.

`required_flags` gives the flags a tree needs (`\\p{..}` and `\\u{..}` need `u`), `matching` derives
a subject string the pattern accepts (so `exec` does not answer null for every random string),
and `backtracking_safe` is the guard against exponential backtracking: Rhino's regexp engine is
not stopped by the harness's instruction budget, so a runaway match costs the whole time limit."""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum

from hypothesis import strategies as st

from .ops import RegExpFlag


# ------------------------------------------------------------------------------- nodes
class ClassKind(Enum):
    DIGIT = "d"
    NOT_DIGIT = "D"
    WORD = "w"
    NOT_WORD = "W"
    SPACE = "s"
    NOT_SPACE = "S"


class GroupKind(Enum):
    CAPTURE = "capture"
    NAMED = "named"
    NON_CAPTURE = "non-capture"
    LOOKAHEAD = "lookahead"
    NEGATIVE_LOOKAHEAD = "negative-lookahead"
    LOOKBEHIND = "lookbehind"
    NEGATIVE_LOOKBEHIND = "negative-lookbehind"


class AssertKind(Enum):
    START = "start"
    END = "end"
    WORD_BOUNDARY = "word-boundary"
    NOT_WORD_BOUNDARY = "not-word-boundary"


@dataclass(frozen=True, slots=True)
class Char:
    char: str                               # one UTF-16 code unit or one astral character


@dataclass(frozen=True, slots=True)
class AnyChar:
    pass


@dataclass(frozen=True, slots=True)
class ClassEscape:
    kind: ClassKind


@dataclass(frozen=True, slots=True)
class Property:
    name: str                               # one of UNICODE_PROPERTIES
    negated: bool = False


@dataclass(frozen=True, slots=True)
class CodePoint:
    value: int                              # written \\u{...}: needs the u flag


@dataclass(frozen=True, slots=True)
class Range:
    lo: str
    hi: str


@dataclass(frozen=True, slots=True)
class CharSet:
    items: tuple                            # Char, Range, ClassEscape
    negated: bool = False


@dataclass(frozen=True, slots=True)
class Assertion:
    kind: AssertKind


@dataclass(frozen=True, slots=True)
class Backreference:
    number: int                             # counted modulo the number of capturing groups
    named: bool = False                     # \\k<name>, of the named groups


@dataclass(frozen=True, slots=True)
class Group:
    body: object
    kind: GroupKind = GroupKind.CAPTURE


@dataclass(frozen=True, slots=True)
class Quantified:
    body: object
    lo: int = 0
    hi: int | None = None                   # None: unbounded
    lazy: bool = False


@dataclass(frozen=True, slots=True)
class Sequence:
    items: tuple


@dataclass(frozen=True, slots=True)
class Alternation:
    options: tuple


CAPTURING = (GroupKind.CAPTURE, GroupKind.NAMED)
LOOKAROUND = (GroupKind.LOOKAHEAD, GroupKind.NEGATIVE_LOOKAHEAD, GroupKind.LOOKBEHIND, GroupKind.NEGATIVE_LOOKBEHIND)
UNICODE_PROPERTIES: tuple[str, ...] = ("L", "Lu", "Ll", "N", "Nd", "P", "S", "Z", "Alphabetic", "Uppercase", "Lowercase",
                                       "White_Space", "ASCII", "Script=Latin", "Script=Greek", "sc=Cyrillic",
                                       "General_Category=Letter")
LITERAL_CHARS: tuple[str, ...] = ("a", "b", "c", "x", "0", "1", "A", "Z", " ", "-", "_", ".", "*", "(", "[", "{", "$", "^",
                                  "/", "\\", "\n", "\t", "é", "ß", "İ", "ſ", "K", "\u2028", "\ud800", "😀", "\x00")
RANGES: tuple[tuple[str, str], ...] = (("a", "z"), ("A", "Z"), ("0", "9"), ("a", "c"), ("\x00", "\x7f"), ("À", "ÿ"),
                                       ("α", "ω"), ("\ud800", "\udfff"), ("a", "a"))
MAX_REPEAT = 4
MAX_DEPTH = 3
MAX_SUBJECT = 64


# ------------------------------------------------------------------------------- walking
def children(node) -> tuple:
    if isinstance(node, (Group, Quantified)):
        return (node.body,)
    if isinstance(node, Sequence):
        return node.items
    if isinstance(node, Alternation):
        return node.options
    return ()


def with_children(node, kids: tuple):
    if isinstance(node, (Group, Quantified)):
        return replace(node, body=kids[0])
    if isinstance(node, Sequence):
        return Sequence(tuple(kids))
    if isinstance(node, Alternation):
        return Alternation(tuple(kids))
    return node


def walk(node, path: tuple[int, ...] = ()):
    """Every node with its path (child indexes from the root), parents first."""
    yield path, node
    for i, kid in enumerate(children(node)):
        yield from walk(kid, path + (i,))


def replace_at(node, path: tuple[int, ...], new):
    if not path:
        return new
    kids = list(children(node))
    kids[path[0]] = replace_at(kids[path[0]], path[1:], new)
    return with_children(node, tuple(kids))


def groups(tree) -> tuple[int, int]:
    """(capturing groups, named groups) in the tree."""
    capturing = named = 0
    for _, n in walk(tree):
        if isinstance(n, Group) and n.kind in CAPTURING:
            capturing += 1
            named += n.kind is GroupKind.NAMED
    return capturing, named


def top_level_named(tree) -> list[int]:
    """The numbers (1-based, among named groups, in pattern order) of the named groups that are
    not inside another group."""
    out: list[int] = []
    seen = [0]

    def go(n, inside: bool) -> None:
        if isinstance(n, Group):
            if n.kind is GroupKind.NAMED:
                seen[0] += 1
                if not inside:
                    out.append(seen[0])
            go(n.body, True)
            return
        for kid in children(n):
            go(kid, inside)

    go(tree, False)
    return out


def has_lookaround(tree) -> bool:
    return any(isinstance(n, Group) and n.kind in LOOKAROUND for _, n in walk(tree))


def required_flags(tree) -> RegExpFlag:
    for _, n in walk(tree):
        if isinstance(n, (Property, CodePoint)):
            return RegExpFlag.UNICODE
    return RegExpFlag.NONE


def depth(node) -> int:
    return 1 + max((depth(k) for k in children(node)), default=0)


def size(tree) -> int:
    return sum(1 for _ in walk(tree))


def backtracking_safe(node, inside_unbounded: bool = False) -> bool:
    """No unbounded quantifier inside another (`(a+)+`), no bound above MAX_REPEAT, and the tree
    small enough that the bounded repetitions cannot multiply into a long match either."""
    if isinstance(node, Quantified):
        unbounded = node.hi is None
        if unbounded and inside_unbounded:
            return False
        if node.lo > MAX_REPEAT or (node.hi is not None and node.hi > MAX_REPEAT):
            return False
        return backtracking_safe(node.body, inside_unbounded or unbounded or (node.hi or 0) > 1)
    return all(backtracking_safe(k, inside_unbounded) for k in children(node))


def acceptable(tree) -> bool:
    return backtracking_safe(tree) and depth(tree) <= 2 * MAX_DEPTH + 4 and size(tree) <= 40


# ------------------------------------------------------------------------------- rendering
_SYNTAX = frozenset("^$\\.*+?()[]{}|/")


def _escape(c: str, in_set: bool) -> str:
    out = []
    units = c.encode("utf-16-be", "surrogatepass")
    if len(units) == 2:
        cp = ord(c)
        special = "\\]^-" if in_set else _SYNTAX
        if 0x20 <= cp < 0x7F:
            return ("\\" + c) if c in special else c
        if c == "\n":
            return "\\n"
        if c == "\t":
            return "\\t"
        return f"\\u{cp:04X}"
    for i in range(0, len(units), 2):
        out.append(f"\\u{int.from_bytes(units[i:i + 2], 'big'):04X}")
    return "".join(out)


def render(tree) -> str:
    """The pattern text of a tree (what goes between the slashes, or into `new RegExp(text)`)."""
    capturing, named = groups(tree)
    named_seen = [0]
    usable = top_level_named(tree)          # the named groups a \k may refer to

    def go(n, top: bool = False) -> str:
        if isinstance(n, Char):
            return _escape(n.char, False)
        if isinstance(n, AnyChar):
            return "."
        if isinstance(n, ClassEscape):
            return "\\" + n.kind.value
        if isinstance(n, Property):
            return ("\\P{" if n.negated else "\\p{") + n.name + "}"
        if isinstance(n, CodePoint):
            return f"\\u{{{n.value:X}}}"
        if isinstance(n, CharSet):
            body = []
            for item in n.items:
                if isinstance(item, Range):
                    body.append(_escape(item.lo, True) + "-" + _escape(item.hi, True))
                elif isinstance(item, ClassEscape):
                    body.append("\\" + item.kind.value)
                else:
                    body.append(_escape(item.char, True))
            return "[" + ("^" if n.negated else "") + "".join(body) + "]"
        if isinstance(n, Assertion):
            return {AssertKind.START: "^", AssertKind.END: "$", AssertKind.WORD_BOUNDARY: "\\b",
                    AssertKind.NOT_WORD_BOUNDARY: "\\B"}[n.kind]
        if isinstance(n, Backreference):
            if n.named:
                return f"\\k<g{usable[n.number % len(usable)]}>" if usable else "(?:)"
            return f"(?:\\{n.number % capturing + 1})" if capturing else "(?:)"
        if isinstance(n, Group):
            mine = 0
            if n.kind is GroupKind.NAMED:
                named_seen[0] += 1
                mine = named_seen[0]
            opener = {GroupKind.CAPTURE: "(", GroupKind.NAMED: f"(?<g{mine}>",
                      GroupKind.NON_CAPTURE: "(?:", GroupKind.LOOKAHEAD: "(?=", GroupKind.NEGATIVE_LOOKAHEAD: "(?!",
                      GroupKind.LOOKBEHIND: "(?<=", GroupKind.NEGATIVE_LOOKBEHIND: "(?<!"}[n.kind]
            return opener + go(n.body, True) + ")"
        if isinstance(n, Quantified):
            body = go(n.body)
            if has_lookaround(n.body):
                return body if isinstance(n.body, Group) else "(?:" + body + ")"
            atom = isinstance(n.body, (Char, AnyChar, ClassEscape, Property, CodePoint, CharSet)) \
                or (isinstance(n.body, Group) and n.body.kind not in LOOKAROUND)
            if isinstance(n.body, Char) and len(body) > 6:          # an astral character: two escapes
                atom = False
            if not atom:
                body = "(?:" + body + ")"
            if (n.lo, n.hi) == (0, None):
                q = "*"
            elif (n.lo, n.hi) == (1, None):
                q = "+"
            elif (n.lo, n.hi) == (0, 1):
                q = "?"
            elif n.hi is None:
                q = f"{{{n.lo},}}"
            elif n.hi <= n.lo:
                q = f"{{{n.lo}}}"
            else:
                q = f"{{{n.lo},{n.hi}}}"
            return body + q + ("?" if n.lazy else "")
        if isinstance(n, Sequence):
            return "".join(go(k) if not isinstance(k, Alternation) else "(?:" + go(k) + ")" for k in n.items)
        if isinstance(n, Alternation):
            return "|".join(go(k) for k in n.options)
        raise TypeError(f"not a pattern node: {n!r}")

    text = go(tree, True)
    return text or "(?:)"


# ------------------------------------------------------------------------------- drawing
@dataclass(frozen=True)
class Features:
    """What the target's engine parses (from the capability table's `syntax` keys)."""
    named_groups: bool = True
    lookbehind: bool = True
    unicode: bool = True
    properties: bool = True
    unicode_ignore_case: bool = True        # Rhino 1.9.2 rejects the flags u and i together

    def group_kinds(self) -> tuple[GroupKind, ...]:
        kinds = [GroupKind.CAPTURE, GroupKind.CAPTURE, GroupKind.NON_CAPTURE, GroupKind.LOOKAHEAD, GroupKind.NEGATIVE_LOOKAHEAD]
        if self.named_groups:
            kinds.append(GroupKind.NAMED)
        if self.lookbehind:
            kinds += [GroupKind.LOOKBEHIND, GroupKind.NEGATIVE_LOOKBEHIND]
        return tuple(kinds)


QUANTIFIERS: tuple[tuple[int, int | None], ...] = ((0, None), (1, None), (0, 1), (2, 2), (1, 3), (2, None), (0, 0), (0, 4))


@st.composite
def set_items(draw) -> tuple:
    out = []
    for kind in draw(st.lists(st.integers(0, 2), min_size=1, max_size=4)):
        if kind == 0:
            out.append(Char(draw(st.sampled_from(LITERAL_CHARS))))
        elif kind == 1:
            out.append(Range(*draw(st.sampled_from(RANGES))))
        else:
            out.append(ClassEscape(draw(st.sampled_from(ClassKind))))
    return tuple(out)


@st.composite
def atoms(draw, features: Features = Features()):
    """A term without sub-terms."""
    kind = draw(st.integers(0, 9))
    if kind <= 3:
        return Char(draw(st.sampled_from(LITERAL_CHARS)))
    if kind == 4:
        return AnyChar()
    if kind == 5:
        return ClassEscape(draw(st.sampled_from(ClassKind)))
    if kind == 6:
        return CharSet(draw(set_items()), draw(st.booleans()))
    if kind == 7:
        return Assertion(draw(st.sampled_from(AssertKind)))
    if kind == 8:
        return Backreference(draw(st.integers(0, 3)), features.named_groups and draw(st.booleans()))
    if features.unicode and features.properties and draw(st.booleans()):
        return Property(draw(st.sampled_from(UNICODE_PROPERTIES)), draw(st.booleans()))
    if features.unicode:
        return CodePoint(draw(st.sampled_from((0x41, 0xE9, 0x1F600, 0x10FFFF, 0xD800))))
    return Char(draw(st.sampled_from(LITERAL_CHARS)))


@st.composite
def terms(draw, features: Features = Features(), levels: int = MAX_DEPTH, quantified: bool = False):
    """An atom, a group, or one of them under a quantifier."""
    kind = draw(st.integers(0, 5)) if levels > 0 else 0
    if kind <= 2:
        node = draw(atoms(features))
    elif kind <= 4:
        node = Group(draw(alternations(features, levels - 1, quantified)), draw(st.sampled_from(features.group_kinds())))
    else:
        lo, hi = draw(st.sampled_from(QUANTIFIERS))
        if quantified and hi is None:
            hi = lo + 1
        return Quantified(draw(terms(features, levels - 1, quantified or hi is None or hi > 1)), lo, hi, draw(st.booleans()))
    return node


@st.composite
def sequences(draw, features: Features = Features(), levels: int = MAX_DEPTH, quantified: bool = False):
    items = draw(st.lists(terms(features, levels, quantified), min_size=1, max_size=4))
    return items[0] if len(items) == 1 else Sequence(tuple(items))


@st.composite
def alternations(draw, features: Features = Features(), levels: int = MAX_DEPTH, quantified: bool = False):
    options = draw(st.lists(sequences(features, levels, quantified), min_size=1, max_size=3))
    return options[0] if len(options) == 1 else Alternation(tuple(options))


@st.composite
def trees(draw, features: Features = Features()):
    """A whole pattern; always `acceptable`."""
    tree = draw(alternations(features))
    return tree if acceptable(tree) else Char("a")


def flags_for(tree, flags: RegExpFlag, features: Features = Features()) -> RegExpFlag:
    """`flags` made valid for the tree on this target: what the tree needs added, `i` dropped
    where it cannot go with `u`."""
    flags |= required_flags(tree)
    if RegExpFlag.UNICODE in flags and not features.unicode_ignore_case:
        flags &= ~RegExpFlag.IGNORE_CASE
    return flags


# ------------------------------------------------------------------------------- mutation
@st.composite
def mutated(draw, tree, features: Features = Features()):
    """The tree with one node changed: replaced by a fresh term, wrapped in a group, put under a
    quantifier (or its quantifier changed), given an alternative, a sibling added or removed, its
    group kind changed. Returns the tree itself when the change would not be `acceptable`."""
    nodes = list(walk(tree))
    path, node = nodes[draw(st.integers(0, len(nodes) - 1))]
    kind = draw(st.integers(0, 6))
    if kind == 0:
        new = draw(terms(features, 1))
    elif kind == 1:
        new = Group(node, draw(st.sampled_from(features.group_kinds())))
    elif kind == 2:
        lo, hi = draw(st.sampled_from(QUANTIFIERS))
        lazy = draw(st.booleans())
        new = replace(node, lo=lo, hi=hi, lazy=lazy) if isinstance(node, Quantified) else Quantified(node, lo, hi, lazy)
    elif kind == 3:
        other = draw(terms(features, 1))
        new = Alternation(node.options + (other,)) if isinstance(node, Alternation) else Alternation((node, other))
    elif kind == 4:
        other = draw(terms(features, 1))
        before = draw(st.booleans())
        if isinstance(node, Sequence):
            new = Sequence((other,) + node.items if before else node.items + (other,))
        else:
            new = Sequence((other, node) if before else (node, other))
    elif kind == 5:
        if isinstance(node, (Sequence, Alternation)) and len(children(node)) > 1:
            kids = list(children(node))
            del kids[draw(st.integers(0, len(kids) - 1))]
            new = kids[0] if len(kids) == 1 else with_children(node, tuple(kids))
        elif isinstance(node, (Group, Quantified)):
            new = node.body
        else:
            new = draw(atoms(features))
    else:
        if isinstance(node, Group):
            new = replace(node, kind=draw(st.sampled_from(features.group_kinds())))
        elif isinstance(node, CharSet):
            new = replace(node, negated=not node.negated)
        elif isinstance(node, Quantified):
            new = replace(node, lazy=not node.lazy)
        else:
            new = draw(atoms(features))
    out = replace_at(tree, path, new)
    return out if acceptable(out) else tree


# ------------------------------------------------------------------------------- subjects
_CLASS_SAMPLES = {ClassKind.DIGIT: "0759", ClassKind.NOT_DIGIT: "a_ ", ClassKind.WORD: "a_Z9", ClassKind.NOT_WORD: " -.",
                  ClassKind.SPACE: " \t\n", ClassKind.NOT_SPACE: "a1-"}
_PROPERTY_SAMPLES = {"L": "aé", "Lu": "AÉ", "Ll": "aé", "N": "1٣", "Nd": "1٣", "P": ".!", "S": "+$", "Z": " ",
                     "Alphabetic": "aB", "Uppercase": "AZ", "Lowercase": "az", "White_Space": " \t", "ASCII": "a1",
                     "Any": "a😀", "Script=Latin": "aZ", "Script=Greek": "αΩ", "sc=Cyrillic": "жЯ",
                     "General_Category=Letter": "aé", "Emoji": "😀1"}


@st.composite
def matching(draw, tree) -> str:
    """A string the pattern is likely to accept: one character per atom, a drawn option of every
    alternation, quantified terms repeated a drawn small number of times, a backreference repeating
    what its group produced. Lookarounds and assertions are not solved for (they contribute
    nothing), so this is a good guess and not a proof; a miss is as useful to run as a match."""
    captures: list[str] = []
    named: list[str] = []

    def item(i) -> str:
        if isinstance(i, Range):
            return i.lo if draw(st.booleans()) else i.hi
        if isinstance(i, ClassEscape):
            return draw(st.sampled_from(_CLASS_SAMPLES[i.kind]))
        return i.char

    def go(n) -> str:
        if isinstance(n, Char):
            return n.char
        if isinstance(n, AnyChar):
            return draw(st.sampled_from(("a", "x", "é", "\n", "😀")))
        if isinstance(n, ClassEscape):
            return draw(st.sampled_from(_CLASS_SAMPLES[n.kind]))
        if isinstance(n, Property):
            return "\x00" if n.negated else draw(st.sampled_from(_PROPERTY_SAMPLES.get(n.name, "a")))
        if isinstance(n, CodePoint):
            return chr(n.value)
        if isinstance(n, CharSet):
            return "~" if n.negated else item(n.items[draw(st.integers(0, len(n.items) - 1))])
        if isinstance(n, Assertion):
            return ""
        if isinstance(n, Backreference):
            pool = named if n.named else captures
            return pool[n.number % len(pool)] if pool else ""
        if isinstance(n, Group):
            if n.kind in LOOKAROUND:
                return ""
            text = go(n.body)
            if n.kind in CAPTURING:
                captures.append(text)
                if n.kind is GroupKind.NAMED:
                    named.append(text)
            return text
        if isinstance(n, Quantified):
            hi = n.lo + 2 if n.hi is None else n.hi
            return "".join(go(n.body) for _ in range(draw(st.integers(n.lo, max(n.lo, min(hi, MAX_REPEAT))))))
        if isinstance(n, Sequence):
            return "".join(go(k) for k in n.items)
        if isinstance(n, Alternation):
            return go(n.options[draw(st.integers(0, len(n.options) - 1))])
        raise TypeError(f"not a pattern node: {n!r}")

    return go(tree)[:MAX_SUBJECT]


@st.composite
def subjects(draw, tree) -> str:
    """A subject for matching `tree` against: one or more matching strings with other text
    between them (so a global match finds several), or a near miss (a match cut short)."""
    parts = []
    for _ in range(draw(st.integers(1, 3))):
        text = draw(matching(tree))
        if text and draw(st.sampled_from((False, False, False, True))):
            text = text[:-1]
        parts.append(text)
        parts.append(draw(st.sampled_from(("", "", " ", "x", "-", "\n", "0"))))
    lead = draw(st.sampled_from(("", "", "x", " ", "ab")))
    return (lead + "".join(parts))[:MAX_SUBJECT]


REPLACEMENT_PARTS: tuple[str, ...] = ("$1", "$2", "$&", "$`", "$'", "$$", "$<g1>", "$<g2>", "$0", "$10", "$<", "$", "x", "-", "[", "]")
