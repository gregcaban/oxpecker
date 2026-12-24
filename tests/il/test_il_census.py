"""What no generator draws (scripts/il_census.py): every operation class, every value of a boolean
field or of an enum that is not an operator, and every kind of pattern target must be seen in 300
generated programs and their lineages, or be on the list below with the reason it is not. The
list is where "we do not draw this, on purpose" and "nobody draws this yet" are written down."""

from __future__ import annotations

import re
import sys

import pytest

from oxpecker import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import il_census  # noqa: E402

OFF = "switched off where the target's capability table says Rhino crashes on a spread call (both modes)"
NO_NEW_TARGET = "Rhino 1.9.2 has no new.target (its capability table); drawn on the other targets"
BY_TARGET = (OFF, NO_NEW_TARGET)         # depends on the target: such an entry is not stale where it is drawn
NOT_YET = "the IL can say it and no generator draws it yet (the census's first findings, 2026-12-24)"

# pattern (matched whole against a zero's name) -> why it is accepted
ACCEPTED: dict[str, str] = {
    r"(CallFunction|CallMethod|CallComputedMethod|Construct)WithSpread": OFF,
    r"LoadNewTarget": NO_NEW_TARGET,
    r"Probe\.label=(JAVA|PAUSE)": "labels no code writes: the Java and the continuation generators probe with STEP",
    r"BeginRepeatLoop\.declaration=CONST|BeginForLoopCondition\.declaration=CONST": "the loop's own afterthought assigns the variable",
    r"BeginRepeatLoop\.exposes_counter=False": NOT_YET,
    r"BeginForEachLoop\.declaration=CONST": NOT_YET,
    r"(Begin|End)ObjectLiteralComputed(Getter|Setter|Method)|ObjectLiteralAddComputedProperty": NOT_YET,
    r"BeginObjectLiteralMethod\.generator=True|BeginGeneratorFunction\.strict=True": NOT_YET,
    r"ConfigureComputedProperty|ConfigureElement|ConfigureProperty\.flags=WRITABLE": NOT_YET,
    r"CallMethod\.call_optional=True|(GetElement|GetComputedProperty)\.receiver_optional=True": NOT_YET,
    r"Delete(Property|Element|ComputedProperty)\.receiver_optional=True": NOT_YET,
    r"Return\.has_value=False|Yield\.has_value=False": NOT_YET,
    r"pattern:Destruct/(PropertyTarget|ElementTarget|ComputedTarget)": "a declaration binds names only: member targets are for assignments",
    r"pattern:DestructAndReassign/(PropertyTarget|ElementTarget|ComputedTarget|ObjectPattern|ArrayPattern)": NOT_YET,
    r"CreateNamedVariable|Directive": "built, lifted and mutated, and emitted by no generator; to be wired or deleted",
}
# An operator of a compound assignment or an update is sampled evenly from its enum: with a dozen
# values and an operation drawn a few dozen times, a zero there is sampling and says nothing (and
# an update's enum also holds the unary operators that are not updates, which the verifier refuses).
OPERATOR = re.compile(r"\w+\.op=\w+")


@pytest.fixture(scope="module")
def counted():
    return il_census.census(300)


@pytest.mark.slow
def test_everything_the_il_can_say_is_drawn_or_accounted_for(counted):
    zeros = [z for z in il_census.zeros(counted) if not OPERATOR.fullmatch(z)]
    unexplained = [z for z in zeros if not any(re.fullmatch(p, z) for p in ACCEPTED)]
    assert not unexplained, f"never drawn and not on the list: {unexplained}"


@pytest.mark.slow
def test_the_list_holds_nothing_that_is_drawn_after_all(counted):
    """An entry whose every match is drawn is stale: take it off, so the list stays what is true."""
    names = [*counted["classes"], *counted["fields"], *(f"pattern:{k}" for k in counted["pattern_targets"])]
    count = {**counted["classes"], **counted["fields"], **{f"pattern:{k}": n for k, n in counted["pattern_targets"].items()}}
    stale = [p for p, why in ACCEPTED.items() if why not in BY_TARGET
             and all(count[n] > 0 for n in names if re.fullmatch(p, n))]
    assert not stale, stale


@pytest.mark.slow
def test_jumps_are_drawn_where_a_loop_or_a_switch_is_open(counted):
    """`break` and `continue` were 15 entries of a pool of 1,400 and no program had one; inside a loop
    or a switch case one statement in twelve is now a generator that needs it (strategies.one_statement)."""
    assert counted["classes"]["LoopBreak"] >= 5 and counted["classes"]["LoopContinue"] >= 3
    assert counted["classes"]["SwitchBreak"] >= 1
    assert counted["classes"]["BeginBlockStatement"] >= 3 and counted["classes"]["BlockBreak"] >= 1


def test_the_census_knows_every_operation_and_the_domains_of_its_fields():
    names = [c.__name__ for c in il_census.operation_classes()]
    assert "LoopBreak" in names and "Operation" not in names and len(names) > 100
    assert il_census._domain("bool") == [False, True]
    assert il_census._domain("DeclarationKind") and il_census._domain("int") is None
    c = {"classes": {"A": 0, "B": 2}, "fields": {"A.f=True": 0, "B.g=True": 0, "B.g=False": 2}, "pattern_targets": {"Destruct/Binding": 0}}
    assert il_census.zeros(c) == ["A", "B.g=True", "pattern:Destruct/Binding"]
