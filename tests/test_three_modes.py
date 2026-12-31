"""Verdicts over three modes (the interpreter, the compiler, Rhino's second interpreter): a
finding says which mode stands alone. Two modes compare as they always did. No harness needed."""

from oxpecker import targets
from oxpecker.harness.client import Outcome, RunResult
from oxpecker.harness.compare import EQUAL, HARD, JAVA_TYPES, SKIP, SOFT, compare_run

V2 = "interpreted-v2"


def ok(mode: str, value: str = "1", **more) -> Outcome:
    return Outcome(mode=mode, status="ok", value=value, **more)


def threw(mode: str, name: str = "TypeError", message: str = "no") -> Outcome:
    return Outcome(mode=mode, status="throw", thrown={"name": name, "value": f"{name}: {message}", "message": message})


def run(*outcomes: Outcome) -> RunResult:
    return RunResult("t", {o.mode: o for o in outcomes})


def test_three_modes_that_agree_are_equal():
    assert compare_run(run(ok("interpreted"), ok("compiled"), ok(V2))).kind == EQUAL


def test_the_second_interpreter_alone_leads_the_signature():
    v = compare_run(run(ok("interpreted"), ok("compiled"), ok(V2, "2")))
    assert v.kind == HARD and v.reasons == ["interpreted-v2 alone: value 1 vs 2"]
    assert v.signature() == "hard:interpreted-v2 alone: diff # vs #"
    assert v.coarse_signature() == "hard:interpreted-v2 alone: value"
    crash = Outcome(mode=V2, status="crash", engineException={"clazz": "java.lang.NullPointerException", "message": "x is null\nmore"})
    v = compare_run(run(ok("interpreted"), ok("compiled"), crash))
    assert v.signature() == "hard:interpreted-v2 alone: interpreted-v2 crashed: java.lang.NullPointerException: x is null"
    assert v.coarse_signature() == "hard:interpreted-v2 alone: interpreted-v2 crashed: java.lang.NullPointerException"
    assert v.message_fault() == v.coarse_signature()
    v = compare_run(run(ok("interpreted"), ok("compiled"), threw(V2)))
    assert v.signature() == "hard:interpreted-v2 alone: status interpreted=ok vs interpreted-v2=throw (TypeError: no)"
    assert v.coarse_signature() == "hard:interpreted-v2 alone: status interpreted=ok vs interpreted-v2=throw"


def test_the_compiler_alone_keeps_the_signature_two_modes_give():
    two = compare_run(run(ok("interpreted"), ok("compiled", "2")))
    three = compare_run(run(ok("interpreted"), ok("compiled", "2"), ok(V2)))
    assert two.reasons == ["value 1 vs 2"]
    assert three.reasons == ["value 1 vs 2", "compiled alone (interpreted and interpreted-v2 agree)"]
    assert (three.kind, three.signature(), three.coarse_signature()) == (two.kind, two.signature(), two.coarse_signature())


def test_the_interpreter_alone_keeps_the_signature_two_modes_give():
    two = compare_run(run(threw("interpreted"), ok("compiled")))
    three = compare_run(run(threw("interpreted"), ok("compiled"), ok(V2)))
    assert three.reasons[-1] == "interpreted alone (compiled and interpreted-v2 agree)"
    assert three.reasons[:-1] == two.reasons
    assert (three.signature(), three.coarse_signature()) == (two.signature(), two.coarse_signature())


def test_three_modes_that_all_differ():
    v = compare_run(run(ok("interpreted"), ok("compiled", "2"), ok(V2, "3")))
    assert v.kind == HARD and v.reasons == ["all differ: value 1 vs 2", "all differ: value 1 vs 3"]
    assert v.signature() == "hard:all differ: diff # vs #" and v.coarse_signature() == "hard:all differ: value"


def crashed(mode: str, message: str = "x is null") -> Outcome:
    return Outcome(mode=mode, status="crash", engineException={"clazz": "java.lang.NullPointerException", "message": message})


def test_modes_that_crash_alike_agree():
    # all three: the finding two modes give, with the third's line, and no mode named alone
    two = compare_run(run(crashed("interpreted"), crashed("compiled")))
    three = compare_run(run(crashed("interpreted"), crashed("compiled"), crashed(V2)))
    assert three.kind == HARD and three.reasons == two.reasons + ["interpreted-v2 crashed: java.lang.NullPointerException: x is null"]
    assert three.signature() == two.signature()
    # the two older modes crash alike and the second interpreter runs: it stands alone
    v = compare_run(run(crashed("interpreted"), crashed("compiled"), ok(V2)))
    assert v.reasons[0] == "interpreted-v2 alone: interpreted crashed: java.lang.NullPointerException: x is null"
    # the second interpreter crashes as the interpreter does, compiled code runs: the compiler alone, as two modes say it
    v = compare_run(run(crashed("interpreted"), ok("compiled"), crashed(V2)))
    assert v.reasons == ["interpreted crashed: java.lang.NullPointerException: x is null", "compiled alone (interpreted and interpreted-v2 agree)"]
    # three crashes, one of another kind
    v = compare_run(run(crashed("interpreted"), crashed("compiled"), crashed(V2, "y is null")))
    assert v.reasons[0].startswith("interpreted-v2 alone: interpreted crashed")


def test_a_lesser_difference_in_one_mode_does_not_hide_who_stands_alone():
    # compiled code differs in a Java type only (a family of its own); the second interpreter in a value
    compiled = ok("compiled", valueJavaTypes="Integer")
    v = compare_run(run(ok("interpreted", valueJavaTypes="Double"), compiled, ok(V2, "2", valueJavaTypes="Double")))
    assert v.kind == HARD and v.reasons == ["interpreted-v2 alone: value 1 vs 2"]
    # and the Java type alone, in compiled code alone: as two modes say it
    v = compare_run(run(ok("interpreted", valueJavaTypes="Double"), compiled, ok(V2, valueJavaTypes="Double")))
    assert v.kind == JAVA_TYPES and v.signature() == "java-types:diff Double vs Integer"
    v = compare_run(run(ok("interpreted", valueJavaTypes="Double"), ok("compiled", valueJavaTypes="Double"), ok(V2, valueJavaTypes="Integer")))
    assert v.kind == JAVA_TYPES and v.signature() == "java-types:interpreted-v2 alone: diff Double vs Integer"


def test_continuations_in_three_modes_are_the_expected_difference_of_two():
    paused = ok("interpreted", continuations=['pause("x")', "end"])
    no = [Outcome(mode=m, status="unsupported", reason="continuations") for m in ("compiled", V2)]
    v = compare_run(run(paused, *no))
    assert v.signature() == "hard:status interpreted=ok vs compiled=unsupported(continuations)"     # tests/known_signatures.txt
    assert v.reasons == ["status interpreted=ok vs compiled=unsupported(continuations)",
                         "status interpreted=ok vs interpreted-v2=unsupported(continuations)"]
    # compiled code crashes in a program that pauses: the compiler alone, under its written-up signature
    crash = Outcome(mode="compiled", status="crash", engineException={"clazz": "java.lang.VerifyError", "message": "Bad type on operand stack\nmore"})
    v = compare_run(run(ok("interpreted"), crash, no[1]))
    assert v.signature() == "hard:compiled crashed: java.lang.VerifyError: Bad type on operand stack"
    assert v.reasons[-1] == "compiled alone (interpreted and interpreted-v2 agree)"
    # a refusal the program caught, in the second interpreter as in compiled code: not compared
    assert compare_run(run(paused, ok("compiled", "2"), ok(V2, "3"))).kind == SKIP


def test_a_timeout_in_the_second_interpreter_alone_is_soft_and_says_so():
    slow = Outcome(mode=V2, status="timeout", reason="instructions")
    v = compare_run(run(ok("interpreted"), ok("compiled"), slow))
    assert v.kind == SOFT and v.reasons == ["interpreted-v2 alone: interpreted-v2 timeout (instructions) while interpreted ok"]


def test_a_slow_interpreter_is_alone_though_the_other_two_differ_in_a_java_type():
    slow = Outcome(mode="interpreted", status="timeout", reason="instructions")
    v = compare_run(run(slow, ok("compiled", valueJavaTypes="Integer"), ok(V2, valueJavaTypes="Double")))
    assert v.kind == SOFT
    assert v.reasons == ["interpreted timeout (instructions) while compiled ok", "interpreted alone (compiled and interpreted-v2 agree)"]


def test_the_modes_of_a_target_come_from_the_registry():
    assert targets.modes("1.9.2") == ("interpreted", "compiled")
    assert targets.modes("master") == ("interpreted", "compiled", V2)


def test_a_java_type_signature_is_the_pairs_of_types_and_not_their_places():
    def signature(a: str, b: str, third: str | None = None) -> str:
        return compare_run(run(ok("interpreted", valueJavaTypes=a), ok("compiled", valueJavaTypes=b),
                               ok(V2, valueJavaTypes=third or a))).signature()

    one = "java-types:diff Double vs Integer"
    assert signature("Double", "Integer") == one
    assert signature("Double,Double,Integer,Double", "Integer,Double,Integer,Integer") == one
    assert signature("String,Double,Double", "String,Double,Integer") == one
    assert signature("Double,Integer", "Integer,Double") == "java-types:diff Double vs Integer, Integer vs Double"
    long = ",".join(["Double"] * 30)
    assert signature(long, long.replace("Double", "Integer")) == one                      # cut short for display
    assert signature("Double,Double", "Double,Double", "Double,Integer") == "java-types:interpreted-v2 alone: diff Double vs Integer"
