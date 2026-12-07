"""Pattern trees (oxpecker/il/regexp.py): what `render` guarantees, the backtracking guard, the
mutator, and (with the harness) that Rhino compiles every drawn pattern."""

from __future__ import annotations

import json

import pytest

from oxpecker.il import regexp as rx
from oxpecker.il.environment import REGEXP_FEATURES
from oxpecker.il.ops import RegExpFlag
from oxpecker.il.regexp import (
    Alternation,
    AnyChar,
    Assertion,
    AssertKind,
    Backreference,
    Char,
    CharSet,
    ClassEscape,
    ClassKind,
    CodePoint,
    Group,
    GroupKind,
    Property,
    Quantified,
    Range,
    Sequence,
)
from oxpecker.il.strategies import draw


def test_render_spells_each_node():
    tree = Sequence((Assertion(AssertKind.START), Group(Alternation((Char("a"), ClassEscape(ClassKind.DIGIT)))),
                     Quantified(CharSet((Range("a", "z"), Char("-")), negated=True), 1, 3, lazy=True),
                     Quantified(AnyChar(), 0, None), Assertion(AssertKind.END)))
    assert rx.render(tree) == r"^(a|\d)[^a-z\-]{1,3}?.*$"


def test_syntax_characters_and_non_ascii_are_escaped():
    escapes = "".join("\\u%04X" % unit for unit in (0xE9, 0xD83D, 0xDE00, 0xD800))
    assert rx.render(Sequence((Char("/"), Char("("), Char("\n"), Char(chr(0xE9)), Char(chr(0x1F600)), Char(chr(0xD800))))) \
        == "\\/\\(\\n" + escapes
    assert rx.render(Quantified(Char(chr(0x1F600)), 1, None)) == "(?:" + "".join("\\u%04X" % u for u in (0xD83D, 0xDE00)) + ")+"   # two escapes are not one atom


def test_a_backreference_always_names_a_group_that_exists():
    assert rx.render(Backreference(3)) == "(?:)"                                  # no group at all
    assert rx.render(Sequence((Group(Char("a")), Group(Char("b")), Backreference(3)))) == r"(a)(b)(?:\2)"
    named = Group(Char("a"), GroupKind.NAMED)
    assert rx.render(Sequence((named, Backreference(0, named=True)))) == r"(?<g1>a)\k<g1>"
    # a reference before its group or inside it is fine; Rhino rejects one to a group nested in another
    assert rx.render(Sequence((Backreference(0, named=True), named))) == r"\k<g1>(?<g1>a)"
    assert rx.render(Sequence((Group(named), Backreference(0, named=True)))) == "((?<g1>a))(?:)"
    both = Sequence((Group(named), Group(Char("b"), GroupKind.NAMED), Backreference(0, named=True)))
    assert rx.render(both) == r"((?<g1>a))(?<g2>b)\k<g2>"


def test_named_groups_are_named_by_position():
    tree = Sequence((Group(Char("a"), GroupKind.NAMED), Group(Char("b")), Group(Char("c"), GroupKind.NAMED)))
    assert rx.render(tree) == "(?<g1>a)(b)(?<g2>c)"
    assert rx.groups(tree) == (3, 2)


def test_no_quantifier_over_a_lookaround():
    look = Group(Char("a"), GroupKind.LOOKAHEAD)
    assert rx.render(Quantified(look, 0, None)) == "(?=a)"
    assert rx.render(Quantified(Sequence((look, Char("b"))), 1, None)) == "(?:(?=a)b)"
    assert rx.render(Quantified(Assertion(AssertKind.WORD_BOUNDARY), 1, None)) == r"(?:\b)+"


def test_required_flags_and_the_flags_a_target_takes():
    assert rx.required_flags(Char("a")) is RegExpFlag.NONE
    assert rx.required_flags(Sequence((Char("a"), Property("Lu")))) is RegExpFlag.UNICODE
    assert rx.required_flags(Group(CodePoint(0x1F600))) is RegExpFlag.UNICODE
    old = rx.Features(unicode_ignore_case=False)
    assert rx.flags_for(Property("L"), RegExpFlag.IGNORE_CASE | RegExpFlag.GLOBAL, old) == RegExpFlag.UNICODE | RegExpFlag.GLOBAL
    assert rx.flags_for(Char("a"), RegExpFlag.IGNORE_CASE, old) == RegExpFlag.IGNORE_CASE


def test_the_backtracking_guard():
    plus = Quantified(Char("a"), 1, None)
    assert rx.backtracking_safe(plus)
    assert not rx.backtracking_safe(Quantified(Group(plus), 1, None))             # (a+)+
    assert not rx.backtracking_safe(Quantified(Group(plus), 2, 3))                # (a+){2,3} under... a repeat of a repeat
    assert not rx.backtracking_safe(Quantified(Char("a"), 0, rx.MAX_REPEAT + 1))
    assert rx.backtracking_safe(Sequence((plus, Quantified(Char("b"), 0, None))))  # a+b*: side by side is fine


def test_drawn_trees_and_their_mutations_stay_acceptable():
    for seed in range(300):
        tree = draw(rx.trees(REGEXP_FEATURES), seed)
        assert rx.acceptable(tree), rx.render(tree)
        changed = draw(rx.mutated(tree, REGEXP_FEATURES), seed)
        assert rx.acceptable(changed), rx.render(changed)
        assert rx.render(changed)                                                 # never empty: // would be a comment
        assert len(draw(rx.subjects(tree), seed)) <= rx.MAX_SUBJECT


def test_mutation_changes_most_trees():
    changed = sum(draw(rx.mutated(draw(rx.trees(REGEXP_FEATURES), s), REGEXP_FEATURES), s) != draw(rx.trees(REGEXP_FEATURES), s)
                  for s in range(100))
    assert changed > 70


def test_a_subject_is_built_from_the_pattern():
    tree = Sequence((Char("a"), Quantified(Char("b"), 2, 2), Group(Char("c")), Backreference(0)))
    assert draw(rx.matching(tree), 0) == "abbcc"


FLAG_LETTERS = ((RegExpFlag.GLOBAL, "g"), (RegExpFlag.IGNORE_CASE, "i"), (RegExpFlag.UNICODE, "u"), (RegExpFlag.STICKY, "y"))


@pytest.mark.slow
def test_rhino_compiles_every_drawn_pattern_and_most_match_their_subject(harness):
    """The guarantee the generators rest on: a drawn tree, with the flags `flags_for` gives it, is
    a pattern this Rhino accepts; and the derived subject is matched by most of them."""
    cases = []
    for seed in range(600):
        tree = draw(rx.trees(REGEXP_FEATURES), seed)
        wanted = (RegExpFlag.UNICODE if seed % 3 == 0 else RegExpFlag.NONE) | (RegExpFlag.GLOBAL if seed % 2 else RegExpFlag.NONE) \
            | (RegExpFlag.IGNORE_CASE if seed % 5 == 0 else RegExpFlag.NONE)
        flags = rx.flags_for(tree, wanted, REGEXP_FEATURES)
        cases.append((rx.render(tree), "".join(ch for f, ch in FLAG_LETTERS if f in flags), draw(rx.subjects(tree), seed)))
    rejected, matched, ran = [], 0, 0
    for start in range(0, len(cases), 10):
        chunk = cases[start:start + 10]
        source = ("var cases = " + json.dumps(chunk) + ";\n"
                  "for (var i = 0; i < cases.length; i++) { var c = cases[i]; var r;\n"
                  "  try { r = new RegExp(c[0], c[1]); } catch (e) { __probe('bad', i, String(e)); continue; }\n"
                  "  __probe('m', i, r.exec(c[2]) !== null); }\n")
        out = harness.run(source, modes=("interpreted",), wall_ms=5000).results["interpreted"]
        if out.status != "ok":
            continue                                    # a chunk past the time limit says nothing about syntax
        for line in out.trace:
            ran += 1
            if line.startswith('"bad"'):
                rejected.append((chunk[int(line.split(" | ")[1])][:2], line))
            elif line.endswith("true"):
                matched += 1
    assert not rejected, rejected[:5]
    assert ran > 500 and matched > 0.7 * ran, (ran, matched)
