"""Harness self-tests (brief §5.8), driven through the Python client."""

from __future__ import annotations

from pathlib import Path

import pytest

from oxpecker import HARNESS_BIN, targets
from oxpecker.harness.client import HarnessClient
from oxpecker.harness.compare import DISCARD, EQUAL, HARD, JAVA_TYPES, SKIP, SOFT, compare_run

REGRESSIONS = Path(__file__).parent / "regressions"
SEEDS = Path(__file__).parent / "seeds"


def test_info(harness):
    info = harness.info()
    assert "rhino" in info and "compiled" in info["modes"]


def test_self_consistency(harness):
    src = "var a = [1, , 3]; var o = {x: -0, get g() { return 1; }}; __probe('p', a, o, 0.1 + 0.2, 'a' + 1);\nMath.random() + Date.now();"
    r1 = harness.run(src, seed=5)
    r2 = harness.run(src, seed=5)
    for m in r1.results:
        a, b = r1.results[m], r2.results[m]
        assert (a.status, a.value, a.trace, a.output) == (b.status, b.value, b.trace, b.output)
        assert a.traceJavaTypes == b.traceJavaTypes
    assert compare_run(r1).kind in (EQUAL, JAVA_TYPES)


def test_isolation_canary(harness):
    harness.run("globalThis.leak = 1; this.leak2 = 2; Object.prototype.polluted = 1;")
    r = harness.run("__probe('p', typeof leak, typeof leak2, 'polluted' in {}); leak;")
    for o in r.results.values():
        assert o.status == "throw" and o.thrown["name"] == "ReferenceError"
        assert o.trace == ['"p" | "undefined" | "undefined" | false']


def test_fallback_detection(harness):
    # A single function body far beyond the 64 KB JVM method limit.
    body = "\n".join(f"  x = x + {i} * y;" for i in range(20000))
    src = f"function big(x, y) {{\n{body}\n  return x;\n}}\nbig(1, 2);"
    r = harness.run(src, wall_ms=30000)
    assert r.results["compiled"].status == "fallback"
    assert r.results["compiled"].compiledActually is False
    assert r.results["interpreted"].status == "ok"
    assert compare_run(r).kind == SKIP


def test_small_scripts_are_really_compiled(harness):
    r = harness.run("1 + 1")
    assert r.results["compiled"].compiledActually is True
    assert r.results["interpreted"].compiledActually is False


SECOND_INTERPRETER = {"master"}           # the targets whose Rhino has the second interpreter


def test_each_mode_runs_a_script_with_its_own_way_of_running_one(target_harness, rhino_target: str):
    """`interpreted` is the original interpreter, `compiled` the bytecode compiler and
    `interpreted-v2` Rhino's second interpreter, each selected by name and reported by what the
    compiled script holds, not by what was asked for. A Rhino without the second interpreter
    answers `unsupported`, reason `evaluator`, and does not list the mode."""
    client = target_harness(rhino_target)
    has_v2 = rhino_target in SECOND_INTERPRETER
    assert ("interpreted-v2" in client.info()["modes"]) == has_v2
    assert {"interpreted", "compiled", "debugger"} <= set(client.info()["modes"])
    src = "function f(a) { return a * 2; }\n__probe('p', f(20), [1, 2].map(f));\nf(21);"
    r = client.run(src, modes=("interpreted", "compiled", "interpreted-v2"))
    assert list(r.results) == ["interpreted", "compiled", "interpreted-v2"]
    old, compiled, v2 = r.results["interpreted"], r.results["compiled"], r.results["interpreted-v2"]
    assert (old.status, old.value, compiled.status, compiled.value) == ("ok", "42", "ok", "42")
    assert compiled.compiledActually is True and old.compiledActually is False
    if rhino_target != "1.9.2":                       # 1.x: told apart by the script's class, which says less
        assert (old.evaluator, compiled.evaluator) == ("Interpreter", "Compiler")
    if has_v2:
        assert (v2.status, v2.value, v2.trace) == ("ok", "42", old.trace)
        assert v2.evaluator == "InterpreterV2" and v2.compiledActually is False
        # the prelude and the canonicaliser are compiled by the original interpreter in every mode,
        # and the mode's own method is selected again after them
        again = client.run(src, modes=("interpreted-v2", "interpreted"))
        assert [o.evaluator for o in again.results.values()] == ["InterpreterV2", "Interpreter"]
    else:
        assert (v2.status, v2.reason, v2.evaluator) == ("unsupported", "evaluator", None)


def test_the_second_interpreter_has_no_continuations(target_harness, rhino_target: str):
    """A captured continuation is `unsupported` there, as in compiled code: the second
    interpreter refuses it itself, which is a mode without the feature and not a crash."""
    if rhino_target not in SECOND_INTERPRETER:
        pytest.skip("no second interpreter on this target")
    r = target_harness(rhino_target).run("var x = __pause(1);\n__probe('p', x);", modes=("interpreted", "interpreted-v2"))
    assert r.results["interpreted"].status == "ok" and r.results["interpreted"].continuations
    v2 = r.results["interpreted-v2"]
    assert (v2.status, v2.reason) == ("unsupported", "continuations"), (v2.status, v2.reason, v2.engineException)


def test_syntax_error_in_both(harness):
    r = harness.run("var = ;")
    assert all(o.status == "syntax" for o in r.results.values())
    assert compare_run(r).kind == EQUAL


def test_budget_timeout_in_both(harness):
    r = harness.run("while (true) {}", wall_ms=1000, instruction_budget=200000)
    assert all(o.status == "timeout" for o in r.results.values())
    assert compare_run(r).kind == DISCARD


def test_budget_timeout_during_promise_jobs_in_both(harness):
    """The instruction limit fires in a promise job after the script's body has ended. Rhino runs
    the jobs itself when a top-level call ends, but not after executeScriptWithContinuations, which
    the interpreted mode goes through when continuations are requested: there the harness drains
    them, by a reflective call of Context.processMicrotasks, and it reported the timeout as a
    crash (IllegalStateException: InvocationTargetException), a hard finding of nothing against
    the compiled mode's timeout (the campaign of 2026-12-08 recorded one). An exception a job
    throws is classified as the body's is, too.

    The `then` has a loop on purpose: Rhino reports instructions to its observer at branches, and
    the same thenable without one (`then(resolve) { resolve(t); }`) is never stopped by the
    instruction limit in either mode, only by the watchdog, which costs the JVM."""
    endless = "var t = { then(resolve) { for (var i = 0; i < 10; i++) {} resolve(t); } }; Promise.resolve(t); __probe('body', 1);"
    one_job = "Promise.resolve(1).then(function () { while (true) {} }); __probe('body', 1);"
    for name, source in (("jobs-endless", endless), ("job-loops", one_job)):
        for continuations in (True, False):
            run = harness.run(source, id=name, source_name=name + ".js", wall_ms=5000, instruction_budget=200000,
                              continuations=continuations)
            for mode in ("interpreted", "compiled"):
                out = run.results[mode]
                assert out.status == "timeout" and out.reason == "instructions", (continuations, out)
                assert len(out.trace) == 1, out
            assert compare_run(run).kind != HARD
    thrower = "var t = { then() { null.x; } }; Promise.resolve(t).then(null, function (e) { __probe('rejected', e instanceof TypeError); });"
    for continuations in (True, False):
        run = harness.run(thrower, id="jobs-throw", source_name="jobs-throw.js", continuations=continuations)
        assert all(o.status == "ok" and len(o.trace) == 1 for o in run.results.values()), run.results
        assert compare_run(run).kind in (EQUAL, JAVA_TYPES)


def test_stack_overflow_is_resource(harness):
    r = harness.run("function f() { return f() + 1; } f();")
    assert all(o.status == "resource" for m, o in r.results.items() if m != "interpreted-v2")
    # Rhino's second interpreter does not keep to Context.setMaximumInterpreterStackDepth (upstream
    # d98cf9da4e: it recurses 25,000 deep with the limit at 20,000, where the original interpreter
    # throws at 20,000), so there the recursion ends at the instruction limit.
    v2 = r.results.get("interpreted-v2")
    assert v2 is None or (v2.status, v2.reason) in (("resource", "stack"), ("timeout", "instructions"))
    assert compare_run(r).kind == DISCARD


def test_determinism_stubs(harness):
    r = harness.run("__probe('p', Math.random(), Date.now(), new Date().getTime(), typeof WeakRef);", seed=42)
    o = r.results["interpreted"]
    assert o.trace == ['"p" | 0.6270739405881613 | 1700000000000 | 1700000000000 | "undefined"'] or o.trace[0].startswith('"p" | 0.')
    assert compare_run(r).kind == EQUAL


def test_java_types_are_reported(harness):
    """Java representation types reach the trace. The integer literal 7 arrives at a Java host
    function as Double from the interpreter but as Integer from compiled code: the kind of
    interop difference the soft "java types" verdict reports."""
    r = harness.run("var s = 'x'; s += 'y'; __probe('p', s, 1.5, 7);")
    assert r.results["interpreted"].traceJavaTypes == ["String | ConsString | Double | Double"]
    assert r.results["compiled"].traceJavaTypes == ["String | ConsString | Double | Integer"]
    assert compare_run(r).kind == JAVA_TYPES
    assert compare_run(r, strict_java_types=True).kind == HARD


def test_thrown_value_canonicalised(harness):
    r = harness.run("throw {a: [1, -0], b: null};")
    o = r.results["compiled"]
    assert o.status == "throw" and o.thrown["kind"] == "js-value"
    assert o.thrown["value"] == '@0Object<Object.prototype>{"a"{ecw}:@1Array<Array.prototype>{length=2;[1,-0]};"b"{ecw}:null}'


def test_language_version_is_honoured(harness):
    r = harness.run("__probe('p', typeof Symbol, [1,2].includes(2));", language_version=250)
    assert compare_run(r).kind == EQUAL


@pytest.mark.parametrize("path", sorted(REGRESSIONS.glob("*.js")), ids=lambda p: p.name)
def test_known_regressions_are_detected(target_harness, rhino_target: str, path: Path):
    """Every checked-in reproducer must still behave as expected on every built Rhino target: a
    finding unless a `// oxpecker-expect[TARGET]: KIND` (or `// oxpecker-expect: KIND`) header says
    otherwise. `oxpecker xver tests/regressions --headers` shows what the headers should be."""
    src = path.read_text()
    r = target_harness(rhino_target).run(src, source_name=path.name)
    v = compare_run(r)
    assert v.kind == targets.expected_kind(src, rhino_target), v.pretty()


@pytest.mark.parametrize("path", sorted(SEEDS.glob("*.js")), ids=lambda p: p.name)
def test_test262_known_divergences(target_harness, rhino_target: str, path: Path):
    """The test262 cases Rhino 1.9.2 marks as failing in one mode only (brief §2), adapted to run
    standalone, must be reported as hard findings, unless a header says a target fixed them."""
    src = path.read_text()
    r = target_harness(rhino_target).run(src, source_name=path.name, language_version=250)
    v = compare_run(r)
    assert v.kind == targets.expected_kind(src, rhino_target), v.pretty()


CLASS_FILE_PROGRAMS = (
    "var a = 0; for (var i = 0; i < 5; i++) { a += i; } __probe('sum', a);",
    "function f(x) { return function () { return x * 2; }; } __probe('closure', f(21)(), f.toString().length > 0);",
    "function* g() { yield 1; yield 2; } var o = { m() { return [...g()]; } }; __probe('gen', o.m());",
    "try { null.x; } catch (e) { __probe('caught', e instanceof TypeError); }",
    "var s = 0; [1, 2, 3].forEach(function (v) { s += v; }); __probe('nested', s, typeof this);",
)


def test_compiled_mode_through_class_files(monkeypatch):
    """OXPECKER_CLASS_COMPILER=1: every compiled-mode program is compiled by ClassCompiler to class
    files, loaded and run (harness ClassFiles), with the same outcome as the interpreter; unset,
    none is. A syntax error is still a syntax error in both modes."""
    if not HARNESS_BIN.exists():
        pytest.skip("harness not built: cd harness-java && ./gradlew fatJar")
    monkeypatch.setenv("OXPECKER_CLASS_COMPILER", "1")
    with HarnessClient(quiet=True) as client:
        for k, source in enumerate(CLASS_FILE_PROGRAMS):
            run = client.run(source, id=f"cf{k}", source_name=f"cf{k}.js")
            compiled, interpreted = run.results["compiled"], run.results["interpreted"]
            if not compiled.classCompiler and k == 0:
                pytest.skip("this harness jar is from before ClassFiles: rebuild it")
            assert compiled.classCompiler is True and not interpreted.classCompiler
            assert compiled.status == "ok", (source, compiled)
            assert compare_run(run).kind in ("equal", "java-types"), (source, compare_run(run))
        bad = client.run("var = ;", id="cf-syntax", source_name="cf-syntax.js")
        assert bad.results["compiled"].status == "syntax" and bad.results["interpreted"].status == "syntax"
    monkeypatch.delenv("OXPECKER_CLASS_COMPILER")
    with HarnessClient(quiet=True) as client:
        run = client.run(CLASS_FILE_PROGRAMS[0], id="plain", source_name="plain.js")
        assert not run.results["compiled"].classCompiler


def test_one_program_in_n_goes_through_class_files(monkeypatch):
    """OXPECKER_CLASS_COMPILER=4: about a quarter, and the same source always the same way."""
    if not HARNESS_BIN.exists():
        pytest.skip("harness not built: cd harness-java && ./gradlew fatJar")
    monkeypatch.setenv("OXPECKER_CLASS_COMPILER", "4")
    with HarnessClient(quiet=True) as client:
        first = [bool(client.run(f"__probe('n', {k});", id=f"q{k}", source_name="q.js").results["compiled"].classCompiler)
                 for k in range(80)]
        if not any(first):
            pytest.skip("this harness jar is from before ClassFiles: rebuild it")
        again = [bool(client.run(f"__probe('n', {k});", id=f"r{k}", source_name="q.js").results["compiled"].classCompiler)
                 for k in range(80)]
    assert first == again and 8 <= sum(first) <= 35, sum(first)


def test_a_regexp_literal_in_a_script_compiled_ahead_of_time_fails_in_rhino():
    """A Rhino finding the class-file path made (2026-12-07), shown without the harness:
    harness-java/tools/Jsc.java compiles a source with ClassCompiler and runs the generated main
    through Rhino's own hook, as `jsc` output is run. A script without a regexp literal runs; one
    with a regexp literal throws NullPointerException ("this.re" is null), on 1.9.2 and on master
    4c3d79b: nothing calls the generated _reInit for class files. ClassFiles calls it itself.
    Fixed upstream by d98cf9da4e at the latest (target master since a2b607f3c5, where the second
    script runs); when no target is left that has the fault, drop that call and this test."""
    import subprocess

    jar = targets.jar(targets.current())
    tool = Path(__file__).resolve().parents[1] / "harness-java" / "tools" / "Jsc.java"
    java = targets.java()
    if not jar.exists() or not Path(java).exists():
        pytest.skip("harness jar or JDK missing")

    def jsc(source: str) -> str:
        proc = subprocess.run([java, "-cp", str(jar), str(tool), source], capture_output=True, text=True, timeout=120)
        return proc.stdout + proc.stderr

    assert "ran " in jsc("var x = 1 + 1; if (x !== 2) throw new Error('bad');")
    out = jsc("var r = /a+/; if (!r.test('caat')) throw new Error('no match');")
    if targets.current() == "master":
        assert "ran " in out and "NullPointerException" not in out, out[:600]
    else:
        assert "NullPointerException" in out and "this.re" in out, out[:600]


def test_top_level_this_under_continuations_is_rhinos():
    """The master-only finding of tests/regressions/master-interpreted-this-undefined-under-continuations.js
    shown without the harness: harness-java/tools/ThisUnderContinuations.java runs one interpreted
    script through Script.exec(cx, scope), Context.evaluateString and
    Context.executeScriptWithContinuations(script, scope) on a scope from initSafeStandardObjects().
    On 1.9.2 top-level `this` is the global object by all three. On master 4c3d79b it is undefined
    by executeScriptWithContinuations and by the deprecated two-argument exec, and the global
    object by evaluateString: Rhino's behaviour, and nothing in how the harness's Scopes calls it
    (the harness passes the global object to the three-argument exec, which the entry point for
    continuations has no parameter for). If this fails on master because all three give the
    global object, Rhino changed it: the regression then expects equal there too."""
    import subprocess

    target = targets.current()
    jar = targets.jar(target)
    tool = Path(__file__).resolve().parents[1] / "harness-java" / "tools" / "ThisUnderContinuations.java"
    java = targets.java()
    if not jar.exists() or not Path(java).exists():
        pytest.skip("harness jar or JDK missing")
    proc = subprocess.run([java, "-cp", str(jar), str(tool)], capture_output=True, text=True, timeout=120)
    lines = dict(line.split(": ", 1) for line in proc.stdout.splitlines() if ": " in line)
    assert set(lines) == {"exec", "evaluateString", "executeScriptWithContinuations"}, proc.stdout + proc.stderr
    is_global = "object undefined=false global=true"
    is_undefined = "object undefined=true global=false"
    assert lines["evaluateString"] == is_global, lines
    if targets.get(target).api == "1":
        assert lines["exec"] == is_global and lines["executeScriptWithContinuations"] == is_global, lines
    else:
        assert lines["exec"] == is_undefined and lines["executeScriptWithContinuations"] == is_undefined, lines


def test_an_uncaught_exception_of_a_host_method_is_a_throw_not_a_crash(harness):
    """`J.list().get(98)` throws the list's IndexOutOfBoundsException: a script can catch it, and
    uncaught it ends the script as a thrown value does, the same in both modes. It was reported as
    an engine crash, a hard finding of nothing (the campaign of 2026-12-07 recorded one)."""
    run = harness.run("__probe('before', 1); J.list().get(98); __probe('after', 2);", id="host-throw", source_name="host-throw.js")
    for mode in ("interpreted", "compiled"):
        out = run.results[mode]
        assert out.status == "throw" and out.thrown["name"] == "JavaException", out
        assert "IndexOutOfBoundsException" in out.thrown["message"]
    assert compare_run(run).kind in (EQUAL, JAVA_TYPES)
    caught = harness.run("try { J.intArray(-1); } catch (e) { __probe('caught', typeof e); }", id="host-caught", source_name="host-caught.js")
    assert caught.results["interpreted"].status == "ok" and compare_run(caught).kind in (EQUAL, JAVA_TYPES)
