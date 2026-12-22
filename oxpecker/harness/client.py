"""HarnessClient: spawns the Java harness, sends cases as JSON lines, restarts it on death."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

from .. import HARNESS_BIN, targets

DEFAULT_MODES = targets.MODES            # the modes every Rhino has; a client's own are its target's (targets.modes)


@dataclass
class Outcome:
    mode: str
    status: str
    compiledActually: bool | None = None
    evaluator: str | None = None                            # the evaluation method the script came from: Interpreter, InterpreterV2, Compiler
    classCompiler: bool | None = None                       # compiled through ClassCompiler and class files (OXPECKER_CLASS_COMPILER)
    value: str | None = None
    valueJavaTypes: str | None = None
    thrown: dict[str, Any] | None = None
    trace: list[str] = field(default_factory=list)
    traceJavaTypes: list[str] = field(default_factory=list)
    javaTrace: list[str] = field(default_factory=list)
    javaTraceTypes: list[str] = field(default_factory=list)
    continuations: list[str] = field(default_factory=list)
    soft: list[str] = field(default_factory=list)
    output: list[str] = field(default_factory=list)
    engineException: dict[str, Any] | None = None
    reason: str | None = None
    ms: int = 0
    newProbes: int | None = None
    newProbeIds: dict[str, list[int]] | None = None        # with coverage_new_ids: which probes were new
    requiredReached: dict[str, list[int]] | None = None    # with coverage_require: the subset reached
    hitProbes: dict[str, str] | None = None                # with coverage_hits: every probe hit (base64 bitmaps)

    @classmethod
    def from_json(cls, d: dict[str, Any]) -> "Outcome":
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d}
        return cls(**known)

    def to_json(self) -> dict[str, Any]:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


@dataclass
class RunResult:
    id: str
    results: dict[str, Outcome]
    restarted: bool = False

    def to_json(self) -> dict[str, Any]:
        return {"id": self.id, "results": {m: o.to_json() for m, o in self.results.items()},
                "restarted": self.restarted}


class HarnessError(RuntimeError):
    pass


class ModeClients:
    """A HarnessClient look-alike over one JVM per mode: `run` sends the program to each mode's
    JVM at once and puts the outcomes together, so a case costs its slower mode instead of both
    in turn. Once several processes draw programs (`oxpecker fuzz --workers N`) the single JVM
    running the two modes one after the other is what the loop waits for.

    Coverage is kept per JVM: a probe is new when the mode's own JVM had not reached it. Both
    JVMs run every program, so this differs from one shared store only where the modes take
    different paths through Rhino. `coverage_save(PATH)` writes the first mode's store to PATH
    and the others' to PATH.MODE; `coverage_load` reads them back the same way (a lone PATH,
    from a single-JVM run or `oxpecker cmin`, goes into every JVM). `coverage_report`, asked for
    once at the end of a run, first merges the stores into the first JVM and saves that to the
    checkpoint path, so PATH ends as the union a single-JVM run reads."""

    def __init__(self, modes: tuple[str, ...] | None = None, **kwargs: Any):
        self.modes = tuple(modes) if modes else targets.modes(kwargs.get("target"))
        self.clients = {m: HarnessClient(**kwargs) for m in self.modes}
        self.target = self.clients[self.modes[0]].target
        self.quiet = self.clients[self.modes[0]].quiet
        self._pool = ThreadPoolExecutor(len(self.modes), thread_name_prefix="oxpecker-mode")
        self._checkpoint: str | None = None

    def _path(self, mode: str, path: str) -> str:
        return path if mode == self.modes[0] else f"{path}.{mode}"

    def _each(self, fn):
        """`fn(mode, client)` on every JVM at once; the results by mode."""
        futures = {m: self._pool.submit(fn, m, c) for m, c in self.clients.items()}
        return {m: f.result() for m, f in futures.items()}

    def start(self) -> None:
        self._each(lambda m, c: c.start())

    def stop(self) -> None:
        self._each(lambda m, c: c.stop())
        self._pool.shutdown()

    def __enter__(self) -> "ModeClients":
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop()

    @property
    def restarts(self) -> int:
        return sum(c.restarts for c in self.clients.values())

    @property
    def coverage_checkpoint(self) -> str | None:
        return self._checkpoint

    @coverage_checkpoint.setter
    def coverage_checkpoint(self, value: str | None) -> None:
        self._checkpoint = value
        for m, c in self.clients.items():
            c.coverage_checkpoint = self._path(m, value) if value else None

    def info(self) -> dict[str, Any]:
        return self.clients[self.modes[0]].info()

    def coverage_count(self) -> int:
        """The JVMs' covered probes added up, as `coverage_save` returns them: code both modes
        reach counts twice, so the curve over a run is in these units throughout, and the
        report at its end gives the union."""
        return sum(self._each(lambda m, c: c.coverage_count()).values())

    def coverage_save(self, path: str) -> int:
        return sum(self._each(lambda m, c: c.coverage_save(self._path(m, str(path)))).values())

    def coverage_load(self, path: str) -> int:
        def load(m: str, c: "HarnessClient") -> int:
            own = self._path(m, str(path))
            return c.coverage_load(own if os.path.exists(own) else str(path))
        return max(load_counts.values()) if (load_counts := self._each(load)) else 0

    def coverage_report(self) -> dict[str, Any]:
        first = self.clients[self.modes[0]]
        if self._checkpoint:
            self.coverage_save(self._checkpoint)
            for m in self.modes[1:]:
                first.coverage_load(self._path(m, self._checkpoint))
            first.coverage_save(self._checkpoint)
        return first.coverage_report()

    def run(self, source: str, *, modes: tuple[str, ...] | None = None, id: str | None = None, **kwargs: Any) -> RunResult:
        case_id = id or uuid.uuid4().hex[:12]
        modes = modes or self.modes
        missing = [m for m in modes if m not in self.clients]
        if missing:
            raise HarnessError(f"no JVM for modes {missing}: this client runs {list(self.modes)}")
        futures = [(m, self._pool.submit(self.clients[m].run, source, modes=(m,), id=case_id, **kwargs)) for m in modes]
        results: dict[str, Outcome] = {}
        restarted = False
        for m, f in futures:
            r = f.result()
            results.update(r.results)
            restarted = restarted or r.restarted
        return RunResult(case_id, results, restarted=restarted)


class HarnessClient:
    """One long-lived JVM. Not thread-safe; use one client per worker."""

    def __init__(self, harness_bin: os.PathLike[str] | str = HARNESS_BIN, *, recycle_every: int = 5000,
                 hard_timeout_s: float = 60.0, quiet: bool = False, coverage: bool = False,
                 target: str | None = None, modes: tuple[str, ...] | None = None):
        self.harness_bin = str(harness_bin)
        self.target = target                  # a Rhino target (rhino-targets.toml); None: OXPECKER_RHINO or the default
        self.modes = tuple(modes) if modes else targets.modes(target)   # what `run` runs unless told
        self.coverage = coverage
        self.recycle_every = recycle_every
        self.hard_timeout_s = hard_timeout_s
        self.quiet = quiet
        # Coverage lives in the JVM: a restart would start from nothing, and every probe would be
        # new again. With a checkpoint (.exec) set, a restarted JVM loads it first.
        self.coverage_checkpoint: str | None = None
        self.proc: subprocess.Popen[str] | None = None
        self.cases_since_start = 0
        self.restarts = 0

    # -- process management --------------------------------------------------------------
    def start(self) -> None:
        if not os.path.exists(self.harness_bin):
            raise HarnessError(f"harness launcher not found: {self.harness_bin} (build with: cd harness-java && ./gradlew fatJar)")
        env = dict(os.environ)
        if self.target:
            env["OXPECKER_RHINO"] = self.target
        if self.coverage:
            env["OXPECKER_COVERAGE"] = "1"
            self.recycle_every = max(self.recycle_every, 10 ** 9)   # coverage lives in the JVM: never recycle
        self.proc = subprocess.Popen(
            [self.harness_bin, "--serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=None if not self.quiet else subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1, env=env,
        )
        self.cases_since_start = 0

    def stop(self) -> None:
        p = self.proc
        self.proc = None
        if p is None:
            return
        try:
            if p.stdin:
                p.stdin.write(json.dumps({"cmd": "exit"}) + "\n")
                p.stdin.flush()
            p.wait(timeout=2)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            p.kill()
            try:
                p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass

    def restart(self) -> None:
        self.stop()
        self.restarts += 1
        self.start()
        if self.coverage and self.coverage_checkpoint and os.path.exists(self.coverage_checkpoint):
            self.coverage_load(self.coverage_checkpoint)

    def __enter__(self) -> "HarnessClient":
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop()

    def info(self) -> dict[str, Any]:
        return self._request({"cmd": "info"})["info"]

    def coverage_save(self, path: str) -> int:
        resp = self._request({"cmd": "coverage-save", "path": str(path)})
        if "error" in resp:
            raise HarnessError(resp["error"])
        return int(resp["coveredProbes"])

    def coverage_load(self, path: str) -> int:
        resp = self._request({"cmd": "coverage-load", "path": str(path)})
        if "error" in resp:
            raise HarnessError(resp["error"])
        return int(resp["coveredProbes"])

    def coverage_count(self) -> int:
        """Probes covered so far (the cumulative store, a loaded checkpoint included); cheap."""
        resp = self._request({"cmd": "coverage-count"})
        if "error" in resp:
            raise HarnessError(resp["error"])
        return int(resp["coveredProbes"])

    def coverage_report(self) -> dict[str, Any]:
        """Per-bucket Rhino coverage (needs OXPECKER_COVERAGE=1 in the environment of bin/harness)."""
        resp = self._request({"cmd": "coverage"})
        if "error" in resp:
            raise HarnessError(resp["error"])
        return resp["coverage"]

    # -- requests -------------------------------------------------------------------------
    def _request(self, req: dict[str, Any]) -> dict[str, Any]:
        if self.proc is None:
            self.start()
        assert self.proc is not None and self.proc.stdin is not None and self.proc.stdout is not None
        line = json.dumps(req, ensure_ascii=False)
        try:
            self.proc.stdin.write(line + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError) as e:
            raise HarnessError(f"harness died while sending: {e}") from e

        # A hard deadline beyond anything the harness's own watchdog should allow.
        timer = threading.Timer(self.hard_timeout_s, self._kill)
        timer.start()
        try:
            resp_line = self.proc.stdout.readline()
        finally:
            timer.cancel()
        if not resp_line:
            raise HarnessError("harness died (no response)")
        try:
            return json.loads(resp_line)
        except json.JSONDecodeError as e:
            raise HarnessError(f"bad response from harness: {resp_line[:200]!r}") from e

    def _kill(self) -> None:
        if self.proc is not None:
            self.proc.kill()

    def run(self, source: str, *, modes: tuple[str, ...] | None = None, language_version: int = 200,
            strict: bool = False, instruction_budget: int = 5_000_000, wall_ms: int = 5000, seed: int = 1,
            id: str | None = None, source_name: str = "case.js", continuations: bool | None = None,
            coverage_bucket: str | None = None, coverage_new_ids: bool = False,
            coverage_require: dict[str, list[int]] | None = None, coverage_hits: bool = False) -> RunResult:
        """Runs one case in every mode (the client's, which are its target's, unless `modes` says).
        If the JVM dies or asks to be restarted, the missing modes
        are reported as crash/timeout and the JVM is restarted. `coverage_hits` asks for every probe
        the run hit (Outcome.hitProbes), for corpus minimisation."""
        case_id = id or uuid.uuid4().hex[:12]
        modes = modes or self.modes
        req = {"id": case_id, "source": source, "modes": list(modes), "languageVersion": language_version,
               "strict": strict, "instructionBudget": instruction_budget, "wallMs": wall_ms, "seed": seed,
               "sourceName": source_name,
               # Auto-detected unless stated: only scripts that pause need the continuation runner.
               "continuations": ("__pause" in source or "Continuation" in source) if continuations is None else continuations,
               "coverageBucket": coverage_bucket}
        if coverage_new_ids:
            req["coverageNewIds"] = True
        if coverage_require is not None:
            req["coverageRequire"] = coverage_require
        if coverage_hits:
            req["coverageHits"] = True
        if self.cases_since_start >= self.recycle_every:
            self.restart()
        self.cases_since_start += 1
        restarted = False
        try:
            resp = self._request(req)
        except HarnessError as e:
            if not self.quiet:
                print(f"[harness] {e}; restarting JVM", file=sys.stderr)
            self.restart()
            results = {m: Outcome(mode=m, status="crash", reason="jvm-died",
                                  engineException={"clazz": "JVM", "message": str(e), "stack": ""}) for m in modes}
            return RunResult(case_id, results, restarted=True)
        if "error" in resp:
            raise HarnessError(resp["error"])
        results = {m: Outcome.from_json(o) for m, o in resp.get("results", {}).items()}
        watchdog = any(o.status == "timeout" and o.reason == "watchdog" for o in results.values())
        for m in modes:
            if m not in results:
                # The harness stopped before running this mode: after a watchdog timeout (then this
                # mode is simply unknown: count it as a timeout too, so the case is discarded rather
                # than reported) or after an OutOfMemoryError (a crash).
                if watchdog:
                    results[m] = Outcome(mode=m, status="timeout", reason="not-run-after-watchdog")
                else:
                    results[m] = Outcome(mode=m, status="crash", reason="not-run",
                                         engineException={"clazz": "JVM", "message": "mode not run: harness asked for a "
                                                          "restart (OutOfMemoryError in an earlier mode)", "stack": ""})
        if resp.get("restart"):
            restarted = True
            self.restart()
        return RunResult(case_id, results, restarted=restarted)
