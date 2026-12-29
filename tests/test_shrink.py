"""The source-level shrinker (oxpecker/shrink.py) against oracles that are plain predicates on the
text: statements, lines inside a block, arguments of a probe, and the budget."""

from oxpecker.shrink import shrink_source, split_statements

PROGRAM = """// [float]
const n0 = 1.5;
// [undefined]
const v2 = undefined;
var n4 = 1;
var o8 = new Date(n4);
function f(a) {
  var unused = a;
  return a + n4;
}
var o9 = o8;
__probe("step", o9, o8, n4, v2, n0);
__probe("end", n0);
"""


def declared(src: str) -> bool:
    """Runs, as far as a text predicate can tell: every name a line uses is declared before it."""
    names: set[str] = set()
    for ln in src.splitlines():
        words = ln.replace("(", " ").replace(")", " ").replace(",", " ").replace(";", " ").split()
        for w in words[2:] if words[:1] in (["var"], ["const"]) else words[1:]:
            if w in ("n0", "v2", "n4", "o8", "o9") and w not in names:
                return False
        if words[:1] in (["var"], ["const"]):
            names.add(words[1])
    return True


def test_units_end_where_the_braces_close_and_comments_go_with_what_follows():
    units = split_statements(PROGRAM)
    assert ["// [float]", "const n0 = 1.5;"] == units[0]
    assert any(u[0].startswith("function f") and u[-1] == "}" for u in units)


def test_a_probe_loses_the_arguments_the_difference_does_not_need_and_then_their_declarations():
    """The difference is in what the probe prints for n4: before arguments could go, every
    declaration the probe names had to stay (six lines of the 45 of the program this is cut from)."""
    def oracle(src: str) -> bool:
        return declared(src) and any(ln.startswith('__probe("step"') and "n4" in ln for ln in src.splitlines())

    assert shrink_source(PROGRAM, oracle) == 'var n4 = 1;\n__probe("step", n4);\n'


def test_an_argument_in_the_middle_can_be_the_one_that_stays():
    def oracle(src: str) -> bool:
        return declared(src) and '"step"' in src and "o8" in src.split('"step"')[1]

    assert shrink_source(PROGRAM, oracle) == 'var n4 = 1;\nvar o8 = new Date(n4);\n__probe("step", o8);\n'


def test_a_line_inside_a_block_goes_and_the_block_stays_balanced():
    def oracle(src: str) -> bool:
        return "return a + n4;" in src and src.count("{") == src.count("}") and "function f(a) {" in src

    assert shrink_source(PROGRAM, oracle) == "function f(a) {\n  return a + n4;\n}\n"


def test_nothing_goes_when_the_oracle_needs_it_all_and_the_budget_bounds_the_runs():
    whole = "\n".join(ln for ln in PROGRAM.splitlines() if not ln.startswith("//")) + "\n"
    assert shrink_source(PROGRAM, lambda src: all(ln in src.splitlines() for ln in whole.splitlines())) == whole
    calls = []

    def counting(src: str) -> bool:
        calls.append(src)
        return declared(src) and "n4" in src

    shrink_source(PROGRAM, counting, budget=7)
    assert len(calls) <= 8
