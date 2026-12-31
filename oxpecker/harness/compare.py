"""Comparison rules (brief §7): decide whether two modes' outcomes constitute a finding."""

from __future__ import annotations

import re

from dataclasses import replace, dataclass, field

from .client import Outcome, RunResult

HARD = "hard"
JAVA_TYPES = "java-types"   # same JS behaviour, different Java representation at the host boundary
SOFT = "soft"
EQUAL = "equal"
SKIP = "skip"          # fallback: excluded from comparison
DISCARD = "discard"    # both timeout/resource: a generator problem


# What a reason can lead with: crossver's `BASE->CAND MODE: ` when two Rhinos are compared, then
# which of three modes stands alone (`compare_run`).
_LEAD = r"(?:\S+->\S+ \w+: )?(?:[\w-]+ alone: |all differ: )?"


@dataclass
class Verdict:
    kind: str                                   # equal | hard | java-types | soft | skip | discard
    reasons: list[str] = field(default_factory=list)
    java_type_diff: list[str] = field(default_factory=list)   # Integer-vs-Double style differences
    first_trace_diff: int | None = None

    @property
    def is_finding(self) -> bool:
        return self.kind in (HARD, JAVA_TYPES, SOFT)

    def signature(self) -> str:
        """Dedup key: the kind and the first reason / first Java-type difference, with probe
        indices and variable names stripped so the same divergence groups across programs."""
        import re
        if self.kind == JAVA_TYPES:
            first = (self.java_type_diff or self.reasons or [""])[0]
        else:
            first = (self.reasons or self.java_type_diff or [""])[0]
        if _MESSAGE_REASON.match(first):
            # An engine exception's or a thrown error's message: every digit goes, a generated name's
            # too (`"v12" is not defined`), and zero is no class of its own here.
            # (the mode `interpreted-v2` keeps its name)
            return f"{self.kind}:" + re.sub(r"(?<!\binterpreted-v)[0-9]+", "#", _GENERATED_CLASS.sub(r"\1#", first))
        first = re.sub(r"trace\[\d+\]", "trace[]", first)
        first = re.sub(r"arg\d+", "arg", first)
        first = re.sub(r"java\[\d+\]", "java[]", first)
        first = re.sub(r"@\d+", "@", first)
        first = re.sub(r'"-?\d+"', '"#"', first)          # numeric property keys
        # The same divergence surfaces as `value` (completion) or `trace[] arg` (a probe): one class.
        first = re.sub(r"^(" + _LEAD + r")(value|trace\[\] arg) ", r"\1diff ", first)
        # Numbers become '#', except zero: -0 vs 0 is its own class of bug.
        first = re.sub(r"(?<![A-Za-z_#])(-?)(\d+(\.\d+)?(e[+-]?\d+)?)",
                       lambda m: m.group(1) + "0" if float(m.group(2)) == 0 else "#", first)
        if self.kind == JAVA_TYPES:
            first = _type_pairs(first)
        return f"{self.kind}:{first}"

    def to_json(self) -> dict:
        return {"kind": self.kind, "reasons": self.reasons, "javaTypeDiff": self.java_type_diff,
                "firstTraceDiff": self.first_trace_diff, "signature": self.signature()}

    def coarse_signature(self) -> str:
        """kind + the *type* of the first difference, without any values: what a shrinker should
        hold constant (values and lengths change while shrinking; the bug class should not)."""
        import re
        first = (self.reasons or self.java_type_diff or [""])[0]
        # A cross-version difference (crossver) leads with `BASE->CAND MODE: `, kept: another bug class.
        lead = re.match(_LEAD, first)                 # and which mode stands alone of three, kept too
        pre, first = lead.group(0), first[lead.end():]
        m = re.match(r"(status \S+ vs \S+|thrown name|thrown value|value|trace\[\d+\]( arg\d+)?|trace length|output differs"
                     r"|java\[\d+\]|java trace length|continuations|([\w.@-]+) crashed: [\w.$]+|java types differ|error messages differ)", first)
        head = pre + (m.group(0) if m else first[:20])
        head = re.sub(r"\[\d+\]", "[]", head)
        head = re.sub(r"arg\d+", "arg", head)
        return f"{self.kind}:{head}"

    def message_fault(self) -> str | None:
        """The coarse signature of a verdict whose signature carries a message (a crash, a status
        difference with something thrown), else None. One Rhino fault can word its message in many
        ways (a class, a property or a variable named in it), so the loop shrinks only so many
        findings of one such coarse signature in a run (`fuzz(fault_cap=)`)."""
        first = (self.reasons or [""])[0]
        m = _MESSAGE_REASON.match(first)
        return self.coarse_signature() if m and (m.group(2) != "status " or re.search(r" vs \S+ \(", first)) else None

    def pretty(self) -> str:
        s = self.kind.upper()
        if self.reasons:
            s += ": " + "; ".join(self.reasons)
        if self.java_type_diff:
            s += " [java types: " + "; ".join(self.java_type_diff) + "]"
        return s


def _type_pairs(first: str) -> str:
    """`diff Double,Double,Integer vs Integer,Double,Integer` as `diff Double vs Integer`: the
    distinct pairs of types that differ at the same place, the reference mode's (the interpreter's)
    on the left and on the right the compiler's, or the mode the lead names as standing alone.
    A probe shows the types of everything in its value, so one cause (a whole number that
    compiled code keeps as an Integer) gave a signature for every combination of places it
    showed in: 855 in an hour. A list cut short by `_short` loses its last, partial entry."""
    import re
    m = re.match(r"(.*?)(\S+) vs (\S+)$", first)
    if not m or "," not in m.group(2) + m.group(3):
        return first
    sides = []
    for text in m.group(2, 3):
        types = text.rstrip("…").split(",")
        sides.append(types[:-1] if text.endswith("…") else types)
    pairs = sorted({(x, y) for x, y in zip(*sides) if x != y and x and y})
    if not pairs:
        return first
    return m.group(1) + ", ".join(f"{x} vs {y}" for x, y in pairs)


# Reasons that carry a message: `MODE crashed: CLASS: first line` and `status A=throw vs B=ok (Error:
# message)`, behind crossver's `BASE->CAND MODE: ` when two Rhinos are compared.
_MESSAGE_REASON = re.compile(r"(" + _LEAD + r")(status |[\w.@-]+ crashed: )")
# The class Rhino generates for a compiled script is named after the source (`case_js_17`, a
# regression's file name), and its methods after the script's functions (`_c_f2_1`).
_GENERATED_CLASS = re.compile(r"(org[./]mozilla[./]javascript[./]gen[./])[\w$.]+")


def crash_reason(o: Outcome) -> str:
    """`MODE crashed: CLASS: the first line of the message`. The first line only: the JVM's verifier
    goes on to name the generated class and method (`Location: .../gen/case_js_17._c_f2_1(...)`),
    its reason, the frame and the bytecode, which made one Rhino fault a signature per function
    name (36 of the 71 hard records of a campaign on 2026-12-21). The run's record keeps it all."""
    ee = o.engineException or {}
    message = ee.get("message")
    lines = str(message).strip().splitlines()          # no message is `None`, as before
    first = lines[0].strip() if lines else ""
    return f"{o.mode} crashed: {ee.get('clazz')}: {first[:160]}"


def _thrown_message(o: Outcome) -> str | None:
    """`Name: message` of what a mode threw, one line, for a status reason."""
    if not o.thrown:
        return None
    message = " ".join(str(o.thrown.get("message") or "").split())
    return f"{o.thrown.get('name')}: {message[:120]}" if message else str(o.thrown.get("name"))


def _thrown_sig(o: Outcome) -> tuple[str | None, str | None]:
    if not o.thrown:
        return (None, None)
    return (o.thrown.get("name"), o.thrown.get("value"))


# A dotted class name (`java.lang.Object`) or a JVM array descriptor (`[I`, `[[D`, `[Ljava.lang.String;`)
# followed by `@` and up to eight hex digits. No word boundary after the hash: the script may
# concatenate text straight onto it (`J.intArray(0) + "x"`), and the hash's length varies.
_IDENTITY_HASH = re.compile(r"((?:(?:[A-Za-z_$][\w$]*\.)+[A-Za-z_$][\w$]*|\[+(?:[ZBCSIJFD]|L[\w.$]+;))@)[0-9a-f]{1,8}")


def canon_identity(s: str | None) -> str | None:
    """`dev.oxpecker.harness.JavaProbe@3bde59e5` -> `...JavaProbe@`, `[I@6e6b878` -> `[I@`: a Java
    object's default `toString` carries its identity hash, which differs between any two runs."""
    return None if s is None else _IDENTITY_HASH.sub(r"\1", s)


def compare(a: Outcome, b: Outcome, *, strict_java_types: bool = False, strict_messages: bool = False) -> Verdict:
    """Compares the outcome of one mode against another (a is the reference, usually interpreted)."""
    a = replace(a, value=canon_identity(a.value), trace=[canon_identity(t) for t in a.trace],
                output=[canon_identity(t) for t in a.output], javaTrace=[canon_identity(t) for t in a.javaTrace])
    b = replace(b, value=canon_identity(b.value), trace=[canon_identity(t) for t in b.trace],
                output=[canon_identity(t) for t in b.output], javaTrace=[canon_identity(t) for t in b.javaTrace])
    reasons: list[str] = []
    jdiff: list[str] = []
    first_diff: int | None = None

    if a.status == "fallback" or b.status == "fallback":
        return Verdict(SKIP, [f"{'/'.join(o.mode for o in (a, b) if o.status == 'fallback')} fell back to the interpreter"])
    if a.status == "crash" or b.status == "crash":
        return Verdict(HARD, [crash_reason(o) for o in (a, b) if o.status == "crash"])

    slow = {"timeout", "resource"}
    if a.status in slow and b.status in slow:
        return Verdict(DISCARD, [f"both {a.status}/{b.status}"])
    if a.status == "unsupported" and b.status == "unsupported":
        # neither mode ran the program to its end (a continuation captured across a non-JavaScript
        # frame, or captured at all in the compiled mode): the partial traces differ by construction
        return Verdict(SKIP, [f"both unsupported ({a.reason} / {b.reason})"])
    if a.mode == "interpreted" and a.continuations and not b.continuations and "unsupported" not in (a.status, b.status):
        # the interpreter paused; the other mode (compiled code, the second interpreter) recorded no continuation and did not report the
        # refusal, so the program's own try/catch swallowed it (G42): everything after that point
        # differs by construction, like the both-unsupported case
        return Verdict(SKIP, [f"interpreted paused, {b.mode} refusal caught by the program (continuations)"])
    if a.status in slow or b.status in slow:
        o = a if a.status in slow else b
        return Verdict(SOFT, [f"{o.mode} {o.status} ({o.reason}) while {(b if o is a else a).mode} {(b if o is a else a).status}"])

    if a.status != b.status:
        def st(o: Outcome) -> str:
            return o.status + (f"({o.reason})" if o.status == "unsupported" else "")
        # With what was thrown, name and message: without it every program one mode throws on and
        # the other runs shared one signature, whatever the error (the relop bug hid for a day
        # under `ok vs throw`). Not beside `unsupported`, an expected difference (continuations).
        thrown = [t for t in (_thrown_message(a), _thrown_message(b)) if t] if "unsupported" not in (a.status, b.status) else []
        reasons.append(f"status {a.mode}={st(a)} vs {b.mode}={st(b)}" + (f" ({' / '.join(thrown)})" if thrown else ""))
        if a.thrown or b.thrown:
            reasons.append(f"thrown {_thrown_sig(a)[0]} vs {_thrown_sig(b)[0]}")
        return Verdict(HARD, reasons)

    # Same status: ok / throw / syntax.
    if a.status == "throw" and _thrown_sig(a) != _thrown_sig(b):
        na, va = _thrown_sig(a)
        nb, vb = _thrown_sig(b)
        if na != nb:
            reasons.append(f"thrown name {na} vs {nb}")
        if va != vb:
            reasons.append(f"thrown value {_short(va)} vs {_short(vb)}")
    if a.status == "ok" and a.value != b.value:
        reasons.append(f"value {_short(a.value)} vs {_short(b.value)}")
    if a.trace != b.trace:
        for i, (x, y) in enumerate(zip(a.trace, b.trace)):
            if x != y:
                first_diff = i
                reasons.append(f"trace[{i}] {_arg_diff(x, y)}")
                break
        else:
            first_diff = min(len(a.trace), len(b.trace))
            reasons.append(f"trace length {len(a.trace)} vs {len(b.trace)}")
    if a.output != b.output:
        reasons.append(f"output differs: {_short(str(a.output))} vs {_short(str(b.output))}")
    if a.continuations != b.continuations:
        reasons.append(f"continuations {_short(str(a.continuations))} vs {_short(str(b.continuations))}")
    if a.javaTrace != b.javaTrace:
        for i, (x, y) in enumerate(zip(a.javaTrace, b.javaTrace)):
            if x != y:
                reasons.append(f"java[{i}] {_short(x)} vs {_short(y)}")
                break
        else:
            reasons.append(f"java trace length {len(a.javaTrace)} vs {len(b.javaTrace)}")
    if reasons:
        return Verdict(HARD, reasons, first_trace_diff=first_diff)

    # Soft: messages and Java representation types.
    if a.valueJavaTypes != b.valueJavaTypes:
        jdiff.append(f"value {_short(a.valueJavaTypes)} vs {_short(b.valueJavaTypes)}")
    if a.traceJavaTypes != b.traceJavaTypes:
        for i, (x, y) in enumerate(zip(a.traceJavaTypes, b.traceJavaTypes)):
            if x != y:
                # Report only the first probe argument whose Java types differ.
                xs, ys = x.split(" | "), y.split(" | ")
                for j, (xa, ya) in enumerate(zip(xs, ys)):
                    if xa != ya:
                        jdiff.append(f"trace[{i}] arg{j} {_short(xa, 60)} vs {_short(ya, 60)}")
                        break
                else:
                    jdiff.append(f"trace[{i}] arity {len(xs)} vs {len(ys)}")
                break
    if a.javaTraceTypes != b.javaTraceTypes:
        for i, (x, y) in enumerate(zip(a.javaTraceTypes, b.javaTraceTypes)):
            if x != y:
                jdiff.append(f"java[{i}] {_short(x, 60)} vs {_short(y, 60)}")
                break
    ta, tb = a.thrown or {}, b.thrown or {}
    if ta.get("valueJavaTypes") != tb.get("valueJavaTypes"):
        jdiff.append(f"thrown {ta.get('valueJavaTypes')} vs {tb.get('valueJavaTypes')}")
    soft_reasons: list[str] = []
    # (a message can print an object by its Java identity: `org.mozilla.javascript.NativeArray@5a1616e5 is not a function`)
    if a.soft != b.soft or (canon_identity(ta.get("message")) != canon_identity(tb.get("message"))):
        soft_reasons.append("error messages differ")
    if jdiff:
        # Always reported, never folded into "equal": embedders see these at the Java boundary.
        return Verdict(HARD if strict_java_types else JAVA_TYPES, ["java types differ"] + soft_reasons, jdiff)
    if soft_reasons:
        return Verdict(HARD if strict_messages else SOFT, soft_reasons, jdiff)
    return Verdict(EQUAL, [], [])


def compare_run(run: RunResult, *, reference: str = "interpreted", strict_java_types: bool = False,
                strict_messages: bool = False) -> Verdict:
    """Compares every other mode against the reference; the worst verdict wins.

    With three modes (the interpreter, the compiler and Rhino's second interpreter) a finding also
    says which mode stands alone. When it is the second interpreter, the reasons lead with
    `interpreted-v2 alone: `, and with `all differ: ` when no two modes agree, so those are
    signatures of their own. When the interpreter or the compiler stands alone the reasons are
    what the two of them give without the third mode, word for word, so a fault that is written
    up keeps its signature; a last reason says which one it is, which two modes cannot tell."""
    ref = run.results.get(reference)
    if ref is None:
        return Verdict(SKIP, [f"no {reference} result"])
    order = {HARD: 0, JAVA_TYPES: 1, SOFT: 2, DISCARD: 3, SKIP: 4, EQUAL: 5}
    others = [(m, o) for m, o in run.results.items() if m != reference]
    if len(others) == 2:
        (m1, o1), (m2, o2) = others
        kw = dict(strict_java_types=strict_java_types, strict_messages=strict_messages)
        v1, v2 = compare(ref, o1, **kw), compare(ref, o2, **kw)
        level = min(order[v1.kind], order[v2.kind])
        if level <= order[SOFT]:                      # a finding: who stands alone at its level

            def agree(a: Outcome, b: Outcome, v: Verdict | None = None) -> bool:
                """No difference of the finding's level between two modes; two modes that crash
                with the same exception agree, though the pair of them is a finding."""
                if a.status == "crash" and b.status == "crash":
                    return crash_reason(replace(a, mode="")) == crash_reason(replace(b, mode=""))
                if "crash" not in (a.status, b.status) and any(o.status == "unsupported" and o.reason == "continuations" for o in (a, b)):
                    # the expected difference (a mode without continuations beside one that ran on):
                    # it does not make that mode a party to another mode's fault, which would give a
                    # written-up compiled crash a signature of its own in every program that pauses
                    return True
                kind = (v or compare(a, b, **kw)).kind
                # beside a mode that ran out of time or stack, the other two agree when they differ in a Java
                # type at most: the slow mode shows no Java types to compare, and theirs is a family of its own
                return order[kind] > level or (v is None and level == order[SOFT] and kind == JAVA_TYPES)

            a1, a2 = agree(ref, o1, v1), agree(ref, o2, v2)
            both = Verdict(v1.kind if order[v1.kind] == level else v2.kind,
                           v1.reasons + [r for r in v2.reasons if r not in v1.reasons],
                           v1.java_type_diff + [j for j in v2.java_type_diff if j not in v1.java_type_diff],
                           v1.first_trace_diff if v1.first_trace_diff is not None else v2.first_trace_diff)
            if a1 and a2:                             # the three crash alike, or differ only in having continuations:
                return both                           # what two modes give, and the third's line
            if a1 != a2:
                alone, v = (m2, v2) if a1 else (m1, v1)
            elif agree(o1, o2):
                alone, v = reference, v1
            else:
                alone, v = None, both
            if alone in (reference, "compiled"):
                rest = " and ".join(m for m in run.results if m != alone)
                return Verdict(v.kind, v.reasons + [f"{alone} alone ({rest} agree)"], v.java_type_diff, v.first_trace_diff)
            lead = f"{alone} alone: " if alone else "all differ: "
            return Verdict(v.kind, [lead + r for r in v.reasons], [lead + j for j in v.java_type_diff], v.first_trace_diff)
    worst: Verdict | None = None
    for mode, o in run.results.items():
        if mode == reference:
            continue
        v = compare(ref, o, strict_java_types=strict_java_types, strict_messages=strict_messages)
        if worst is None or order[v.kind] < order[worst.kind]:
            worst = v
        elif v.kind == worst.kind:
            worst.reasons.extend(r for r in v.reasons if r not in worst.reasons)
            worst.java_type_diff.extend(j for j in v.java_type_diff if j not in worst.java_type_diff)
    return worst or Verdict(EQUAL)


_shell_client = None


def run_and_compare(source: str, *, modes: tuple[str, ...] | None = None, strict: bool = False,
                    quiet: bool = False, **run_kwargs) -> tuple[Verdict, RunResult]:
    """Run JavaScript source through the harness (one long-lived client per process) and compare
    the modes; prints the verdict and outcomes unless `quiet`. For the shell and the tests."""
    global _shell_client
    from .client import HarnessClient

    if _shell_client is None:
        _shell_client = HarnessClient(quiet=True)
        _shell_client.start()
    run = _shell_client.run(source, modes=modes, strict=strict, **run_kwargs)
    verdict = compare_run(run)
    if not quiet:
        print(verdict.pretty())
        for mode, o in run.results.items():
            print(f"  {mode:12} {o.status:10} value={o.value!r}" + (f" thrown={o.thrown}" if o.thrown else ""))
            for t in o.trace:
                print(f"      trace: {t}")
    return verdict, run


def _arg_diff(x: str, y: str) -> str:
    """The first probe argument that differs, so reports and signatures point at the value rather
    than the whole snapshot."""
    xs, ys = x.split(" | "), y.split(" | ")
    for j, (p, q) in enumerate(zip(xs, ys)):
        if p != q:
            k = next((c for c, (u, v) in enumerate(zip(p, q)) if u != v), min(len(p), len(q)))
            lo = max(0, k - 30)
            pre = "…" if lo else ""
            return f"arg{j} {pre}{_short(p[lo:], 70)} vs {pre}{_short(q[lo:], 70)}"
    return f"arity {len(xs)} vs {len(ys)}"


def _short(s: str | None, n: int = 80) -> str:
    if s is None:
        return "None"
    return s if len(s) <= n else s[: n - 1] + "…"
