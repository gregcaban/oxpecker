"""scripts/feature_census.py counts features, receiver prefixes and constructions in .js files and logs."""

from __future__ import annotations

import json
import subprocess
import sys

from oxpecker import ROOT

SCRIPT = ROOT / "scripts" / "feature_census.py"


def run(*args) -> str:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, check=True).stdout


def test_two_programs_are_counted_by_feature_receiver_and_construction(tmp_path):
    (tmp_path / "a.js").write_text("var s1 = 'ab';\nvar a = s1.slice(1) + s1.slice(0);\nvar d = new Date(0);\n")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.js").write_text("var arr2 = [1];\ntry { arr2.push(2); } catch (e) {}\nvar d = new Date(1);\n")
    c = json.loads(run(tmp_path, "--json"))
    assert c["programs"] == 2
    assert c["features"]["new Date("] == {"share": 1.0, "per_program": 1.0}
    assert c["features"]["try/catch"] == {"share": 0.5, "per_program": 0.5}
    assert c["calls_per_program_by_receiver_prefix"] == {"s": 1.0, "arr": 0.5}
    assert c["commonest_calls"][0] == ["s.slice", 2, 1.0]
    assert c["constructions_per_program"] == {"Date": 1.0}
    assert "2 programs" in run(tmp_path)


def test_parameter_forms_and_pattern_defaults_are_counted(tmp_path):
    (tmp_path / "a.js").write_text("function f1(p2, p3 = n0, ...p4) {}\nvar f5 = function* ({a: p6 = n0}, [p7] = arr1) {};\n"
                                   "var f8 = (p9 = n0) => p9;\nvar f10 = ({b: p11}) => p11;\n"
                                   "var [n12 = n0, {c: v13}] = arr1;\nconst {d: v14 = n0} = o2;\n")
    (tmp_path / "b.js").write_text("function f1(p2, p3) {}\nvar f4 = (p5, p6) => p5;\nvar [n7, n8] = arr0;\nvar n9 = f1(n7 = 1);\n")
    c = json.loads(run(tmp_path, "--json"))["features"]
    assert c["default parameter value"] == {"share": 0.5, "per_program": 1.5}
    assert c["destructured parameter"] == {"share": 0.5, "per_program": 1.0}
    assert c["default value inside a pattern"] == {"share": 0.5, "per_program": 1.0}
    assert c["destructuring"] == {"share": 1.0, "per_program": 1.5}


def test_a_findings_directory_is_read_from_its_logs_not_its_js_copies(tmp_path):
    (tmp_path / "hard.jsonl").write_text(json.dumps({"source": "var n1 = new Date(0);"}) + "\n")
    (tmp_path / "hard-abc.js").write_text("var n1 = new Date(0);")
    (tmp_path / "soft.jsonl").write_text(json.dumps({"source": "var x = 1;"}) + "\n")
    assert json.loads(run(tmp_path, "--json"))["programs"] == 2
