"""What a verdict's signature keeps of a message: a crash is its exception class and the first line
of the message, a status difference names what was thrown, and neither depends on the names the
generators or Rhino's compiler gave things."""

from pathlib import Path

import pytest

from oxpecker.harness.client import Outcome
from oxpecker.harness.compare import HARD, compare, compare_run

REGRESSIONS = sorted((Path(__file__).parent / "regressions").glob("*.js"))

VERIFY = """Bad type on operand stack
Exception Details:
  Location:
    org/mozilla/javascript/gen/%s._c_%s(Lorg/mozilla/javascript/gen/%s;)Ljava/lang/Object; @123: aastore
  Reason:
    Type 'java/lang/Double' (current frame, stack[5]) is not assignable to 'java/lang/Object'
  Current Frame:
    bci: @123
  Bytecode:
    0000000: 2a2b 2c2d"""


def crash(mode: str, clazz: str, message: str | None) -> Outcome:
    return Outcome(mode=mode, status="crash", engineException={"clazz": clazz, "message": message})


def ok(mode: str = "interpreted") -> Outcome:
    return Outcome(mode=mode, status="ok", value="1")


def threw(mode: str, name: str, message: str) -> Outcome:
    return Outcome(mode=mode, status="throw", thrown={"name": name, "value": f"{name}: {message}", "message": message})


def test_a_verifier_crash_is_one_signature_whatever_the_class_and_method_are_called():
    a = compare(ok(), crash("compiled", "java.lang.VerifyError", VERIFY % ("case_js_17", "f2_1", "case_js_17")))
    b = compare(ok(), crash("compiled", "java.lang.VerifyError", VERIFY % ("some_regression_js", "anonymous_3", "some_regression_js")))
    assert a.kind == HARD
    assert a.reasons == ["compiled crashed: java.lang.VerifyError: Bad type on operand stack"]
    assert a.signature() == b.signature() == "hard:compiled crashed: java.lang.VerifyError: Bad type on operand stack"
    assert a.coarse_signature() == "hard:compiled crashed: java.lang.VerifyError"


def test_a_crash_message_loses_its_digits_and_the_generated_class():
    cast = "class org.mozilla.javascript.gen.%s cannot be cast to class org.mozilla.javascript.NativeCall"
    a = compare(crash("interpreted", "java.lang.ClassCastException", cast % "case_js_17"), ok("compiled"))
    b = compare(crash("interpreted", "java.lang.ClassCastException", cast % "a_regression_js"), ok("compiled"))
    assert a.signature() == b.signature()
    assert "org.mozilla.javascript.gen.# cannot be cast" in a.signature()
    index = compare(crash("interpreted", "java.lang.ArrayIndexOutOfBoundsException", "Index 0 out of bounds for length 0"), ok("compiled"))
    assert index.signature() == "hard:interpreted crashed: java.lang.ArrayIndexOutOfBoundsException: Index # out of bounds for length #"
    assert index.reasons[0].endswith("Index 0 out of bounds for length 0")          # the reason is as Rhino said it


def test_a_crash_without_a_message_and_two_crashes():
    v = compare(crash("interpreted", "java.lang.ClassCastException", None), crash("compiled", "java.lang.VerifyError", "Bad\nmore"))
    assert v.reasons == ["interpreted crashed: java.lang.ClassCastException: None", "compiled crashed: java.lang.VerifyError: Bad"]
    assert compare(ok(), crash("compiled", "java.lang.Error", "\n\n")).reasons == ["compiled crashed: java.lang.Error: "]


def test_a_status_difference_names_what_was_thrown():
    a = compare(threw("interpreted", "TypeError", "The object is not a string"), ok("compiled"))
    b = compare(threw("interpreted", "ReferenceError", '"v12" is not defined'), ok("compiled"))
    c = compare(threw("interpreted", "ReferenceError", '"v7" is not defined'), ok("compiled"))
    assert a.signature() == "hard:status interpreted=throw vs compiled=ok (TypeError: The object is not a string)"
    assert b.signature() == c.signature() == 'hard:status interpreted=throw vs compiled=ok (ReferenceError: "v#" is not defined)'
    assert a.reasons[1] == "thrown TypeError vs None"
    # the kind of difference a shrinker holds on to is the statuses alone
    assert a.coarse_signature() == b.coarse_signature() == "hard:status interpreted=throw vs compiled=ok"


def test_a_status_difference_beside_unsupported_stays_as_the_known_list_spells_it():
    paused = Outcome(mode="compiled", status="unsupported", reason="continuations")
    v = compare(threw("interpreted", "TypeError", "x"), paused)
    assert v.signature() == "hard:status interpreted=throw vs compiled=unsupported(continuations)"
    assert v.message_fault() is None


def test_only_verdicts_with_a_message_in_the_signature_name_a_fault_to_cap():
    assert compare(ok(), crash("compiled", "java.lang.VerifyError", VERIFY % ("a", "b", "a"))).message_fault() \
        == "hard:compiled crashed: java.lang.VerifyError"
    assert compare(threw("interpreted", "TypeError", "x"), ok("compiled")).message_fault() == "hard:status interpreted=throw vs compiled=ok"
    assert compare(ok(), Outcome(mode="compiled", status="ok", value="2")).message_fault() is None
    assert compare(ok(), Outcome(mode="compiled", status="syntax")).message_fault() is None


@pytest.mark.slow
def test_a_regressions_signature_does_not_depend_on_what_its_file_is_called(harness):
    """The loop knows a fault that is written up by the signature its regression gives when run
    (related.known_index), and the loop's programs are called `case.js`: Rhino names the class it
    compiles a script to after the source, and that name is in some crashes' messages."""
    differing = []
    for path in REGRESSIONS:
        source = path.read_text(encoding="utf-8")
        own = compare_run(harness.run(source, source_name=path.name))
        other = compare_run(harness.run(source, source_name="case.js"))
        if own.signature() != other.signature():
            # Not the name's doing when the program does not run the same twice under one name: a
            # regression that exhausts memory (a string doubled until Rhino overflows) ended another
            # way in one mode of one run on CI's smaller machine (2026-12-23, three modes).
            again = compare_run(harness.run(source, source_name=path.name))
            if again.signature() == own.signature():
                differing.append((path.name, own.signature(), other.signature()))
        for v in (own, other):
            assert "\n" not in v.signature() and "javascript/gen/" not in v.signature(), (path.name, v.signature())
    assert not differing, differing
