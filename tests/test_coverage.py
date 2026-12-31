"""What a fuzzing run reports about coverage (oxpecker/coverage.py): JaCoCo's counters for the
Rhino jar, the coverage curve, and whether the run had plateaued."""

from __future__ import annotations

import json
import re
import math

import pytest

from oxpecker import coverage
from oxpecker.fuzz import fuzz
from oxpecker.harness.client import HarnessClient
from oxpecker.il.options import GenOptions


def curve(f, minutes: int = 60, every_s: int = 30) -> list[dict]:
    return [{"t": float(t), "runs": t, "corpus": 0, "covered": round(f(t)), "findings": 0}
            for t in range(0, minutes * 60 + 1, every_s)]


def test_a_logarithmic_curve_predicts_what_doubling_the_run_adds():
    s = coverage.saturation(curve(lambda t: 10_000 + 800 * math.log(max(t, 1))))
    assert abs(s["doubling_adds"] - 800 * math.log(2)) < 5
    assert s["verdict"].startswith("slowing down")          # ~555 of ~16.5k: 3.4 %


def test_a_flat_curve_has_plateaued_and_a_steep_one_is_still_growing():
    assert coverage.saturation(curve(lambda t: 20_000 + min(t, 600)))["verdict"].startswith("plateaued")
    assert coverage.saturation(curve(lambda t: 1_000 + 2 * t))["verdict"].startswith("still growing")
    assert coverage.saturation(curve(lambda t: t, minutes=1))["verdict"] == "too short to tell"


def test_jar_coverage_sums_packages_and_leaves_the_unreachable_out_of_reachable():
    report = {"coveredProbes": 7, "buckets": {"*cumulative*": {"packages": {
        "org.mozilla.javascript": [5, 10, 4, 8, 50, 100],
        "org.mozilla.javascript.commonjs.module": [0, 4, 0, 2, 0, 20]}}}}
    c = coverage.jar_coverage(report)
    assert c["lines"] == [50, 120] and c["branches"] == [4, 10] and c["methods"] == [5, 14]
    assert c["reachable"]["lines"] == [50, 100]
    assert "lines  41.7% (50/120)" in coverage.format_summary(coverage.summarize(report, []))


def test_a_resumed_corpus_reads_back_only_the_latest_runs_curve(tmp_path):
    for start in (True, False, True, False):
        coverage.append_row(tmp_path, 0.0, 1, 1, 5, 0, start=start)
    assert len(coverage.read_curve(tmp_path)) == 2


def test_a_curve_is_rebuilt_from_an_old_fuzz_log(tmp_path):
    log = tmp_path / "fuzz.log"
    log.write_text("     79 runs   7.8/s  corpus 36  new probes 2401  findings 0  equal=35\n"
                   "    158 runs   7.9/s  corpus 60  new probes 3090  findings 1  equal=56\n"
                   "     10 runs   5.0/s  corpus 3  new probes 100  findings 0\n"      # a later run, appended
                   "     20 runs   5.0/s  corpus 5  new probes 150  findings 0\n")
    rows = coverage.curve_from_log(log)
    assert [r["covered"] for r in rows] == [0, 100, 150] and rows[-1]["t"] == 4.0


@pytest.fixture()
def cov_client():
    with HarnessClient(quiet=True, coverage=True) as c:
        if not c.info().get("coverage"):
            pytest.skip("coverage agent not attached")
        yield c


def test_a_harness_run_records_a_curve_and_the_jars_coverage(cov_client, tmp_path, monkeypatch):
    monkeypatch.setattr(coverage, "CURVE_EVERY_S", 0.0)       # a row every iteration
    summary = fuzz(corpus_dir=tmp_path / "corpus", options=GenOptions(), iterations=6, seed=3, client=cov_client,
                   findings_dir=tmp_path / "findings", shrink_budget=2, source_shrink_budget=0, quiet=True)
    rows = coverage.read_curve(tmp_path / "corpus")
    assert rows[0].get("start") and len(rows) >= 7
    assert [r["covered"] for r in rows] == sorted(r["covered"] for r in rows)      # never shrinks
    assert rows[-1]["covered"] == summary["coveredProbes"] == cov_client.coverage_count()
    cov = summary["coverage"]
    assert 0 < cov["lines"][0] < cov["lines"][1] and "org.mozilla.javascript.optimizer" in cov["packages"]
    assert cov["missed"] and all(l_cov < l_tot for _, l_cov, l_tot, _, _ in cov["missed"])
    # every class with a line never run is kept (40 were, until 2026-12-30), and those never entered are totalled
    assert len(cov["missed"]) > 100 and sum(l_tot - l_cov for _, l_cov, l_tot, _, _ in cov["missed"]) == cov["lines"][1] - cov["lines"][0]
    text = coverage.format_summary(cov, missed=5)
    assert "classes never entered: " in text and len(re.findall(r"(?m)^ +\d+ of +\d+ lines  ", text)) == 5, text
    assert json.loads((tmp_path / "corpus" / "last-run.json").read_text())["coverage"]["lines"] == cov["lines"]


def test_methods_are_listed_by_lines_missed_with_never_entered_marked():
    text = "\n".join(["org.mozilla.javascript.Foo\ta\t(Lorg/mozilla/javascript/Context;[Ljava/lang/Object;I)V\t10\t6\t9\t1",
                      "org.mozilla.javascript.Foo\tb\t()V\t30\t4\t4\t0",
                      "org.mozilla.javascript.Foo$In\tc\t()V\t40\t1\t5\t1",
                      "org.mozilla.javascript.Foobar\td\t()V\t50\t9\t9\t0"])
    out = coverage.format_methods(coverage.parse_methods(text), ["Foo"], min_missed=3).splitlines()
    assert out[0].startswith("Foo: 11 of 18 lines never run in 3 methods; 2 with >= 3 missed")
    assert out[1].split() == ["6", "of", "9", "line", "10", "a(Context,Object[],int)"]
    assert out[2].split() == ["4", "of", "4", "never", "line", "30", "b()"]
    assert len(out) == 3 and coverage.rhino_class("regexp.NativeRegExp") == "org.mozilla.javascript.regexp.NativeRegExp"


def test_a_harness_runs_checkpoint_gives_per_method_counters(cov_client, tmp_path):
    cov_client.run("var a = [3, 1, 2].sort(); a.length;")
    exec_file = tmp_path / "coverage.exec"
    cov_client.coverage_save(str(exec_file))
    methods = coverage.method_coverage(exec_file, ["NativeArray", "ScriptRuntime"])
    assert {m["class"].split("$")[0] for m in methods} == {"org.mozilla.javascript.NativeArray", "org.mozilla.javascript.ScriptRuntime"}
    assert any(m["entered"] for m in methods) and any(not m["entered"] and m["missed"] for m in methods)
    assert coverage.format_methods(methods, ["NativeArray"], min_missed=1).startswith("NativeArray: ")


def test_lines_never_run_are_marked_in_the_source_of_the_methods_named():
    text = "\n".join(["M\torg.mozilla.javascript.Foo\ta\t(I)V\t2\t6", "M\torg.mozilla.javascript.Foo\tb\t()V\t8\t9",
                      "M\torg.mozilla.javascript.Foo$In\tc\t()V\t11\t11",
                      "L\torg.mozilla.javascript.Foo\t2\t3", "L\torg.mozilla.javascript.Foo\t3\t2", "L\torg.mozilla.javascript.Foo\t4\t2",
                      "L\torg.mozilla.javascript.Foo\t5\t2", "L\torg.mozilla.javascript.Foo\t6\t1",
                      "L\torg.mozilla.javascript.Foo\t8\t2", "L\torg.mozilla.javascript.Foo\t9\t2", "L\torg.mozilla.javascript.Foo$In\t11\t1"])
    cov = coverage.parse_lines(text)
    source = [f"source {n}" for n in range(1, 12)]
    out = coverage.format_lines(cov, source, [], context=1).splitlines()
    assert out[0] == "a(int)  lines 2-6: 1 of 5 never run, 1 in part"
    assert [ln.split() for ln in out[1:6]] == [["~", "2", "source", "2"], ["3", "source", "3"], ["..."],
                                               ["5", "source", "5"], ["!", "6", "source", "6"]]
    assert out[6] == "c()  lines 11-11: 1 of 1 never run, 0 in part" and len(out) == 8      # b has no line to show
    assert coverage.format_lines(cov, source, ["b"]).splitlines() == ["b()  lines 8-9: every line run"]
    assert coverage.format_lines(cov, None, ["a"]).splitlines()[1].split() == ["~2", "!6"]  # no source: the numbers


def test_a_harness_runs_checkpoint_gives_the_lines_of_a_class(cov_client, tmp_path):
    cov_client.run("var a = [3, 1, 2].sort(); a.length;")
    exec_file = tmp_path / "coverage.exec"
    cov_client.coverage_save(str(exec_file))
    cov = coverage.line_coverage(exec_file, "NativeArray")
    assert {m["class"].split("$")[0] for m in cov["methods"]} == {"org.mozilla.javascript.NativeArray"}
    assert all(m["first"] <= m["last"] for m in cov["methods"])
    assert coverage.NEVER in cov["lines"].values() and 2 in cov["lines"].values()
    assert "never run" in coverage.format_lines(cov, None, [])
