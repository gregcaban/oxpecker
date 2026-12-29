"""Rhino targets (rhino-targets.toml): the registry, which jar and capability table a target uses,
and the per-target expectations of checked-in reproducers. No harness needed."""

from __future__ import annotations

from oxpecker import targets


def test_the_registry_names_a_default_and_each_target_its_api_line():
    first, ts = targets.registry()
    assert first in ts
    assert ts["1.9.2"].maven == "1.9.2" and ts["1.9.2"].api == "1"
    assert ts["master"].git and len(ts["master"].ref) == 40 and ts["master"].api == "2"
    assert ts["master"].version == f"master@{ts['master'].ref[:10]}"


def test_oxpecker_rhino_selects_the_target_and_its_capability_table(monkeypatch):
    monkeypatch.delenv(targets.ENV, raising=False)
    assert targets.current() == targets.default()
    monkeypatch.setenv(targets.ENV, "master")
    assert targets.current() == "master"
    assert targets.capabilities("master").name == "master.json"
    assert targets.capabilities(targets.default()).exists()


def test_the_default_target_falls_back_to_the_plain_fatjar(tmp_path, monkeypatch):
    monkeypatch.setattr(targets, "LIBS", tmp_path)
    assert targets.jar(targets.default()).name == "oxpecker-harness-all.jar"
    assert targets.jar("master").name == "harness-master.jar"
    (tmp_path / f"harness-{targets.default()}.jar").write_bytes(b"")
    assert targets.jar(targets.default()).name == f"harness-{targets.default()}.jar"


def test_expectation_headers_per_target_win_over_the_general_one(tmp_path, monkeypatch):
    src = "// oxpecker-expect: java-types\n// oxpecker-expect[master]: equal\n// a note\nvar x = 1;\n"
    assert targets.expected_kind(src, "master") == "equal"
    assert targets.expected_kind(src, "1.9.2") == "java-types"
    assert targets.expected_kind("var x = 1;\n", "master") == "hard"
    # only the leading comment lines count
    assert targets.expected_kind("var x;\n// oxpecker-expect[master]: equal\n", "master") == "hard"
    # a later commit of master as a target of its own, which is how the pin is moved (`expect-as`):
    # master's line holds there, its own wins
    registry = tmp_path / "rhino-targets.toml"
    registry.write_text(targets.REGISTRY.read_text(encoding="utf-8")
                        + '\n[targets.master-new]\ngit = "x"\nref = "y"\nexpect-as = "master"\n', encoding="utf-8")
    monkeypatch.setattr(targets, "REGISTRY", registry)
    assert targets.get("master-new").expect_as == "master"
    assert targets.expected_kind(src, "master-new") == "equal"
    assert targets.expected_kind("// oxpecker-expect[master-new]: hard\n" + src, "master-new") == "hard"
    assert targets.expected_kind("// oxpecker-expect[1.9.2]: equal\nvar x;\n", "master-new") == "hard"


def _no_local_jdk(monkeypatch):
    """As on a machine with no Homebrew JDK and no macOS finder: only the environment is left."""
    monkeypatch.setattr(targets, "_HOMEBREW_JDKS", ())
    monkeypatch.setattr(targets, "_MAC_JAVA_HOME", "/nonexistent/java_home")
    for name in ("OXPECKER_JAVA", "OXPECKER_JAVA_HOME", "JAVA_HOME"):
        monkeypatch.delenv(name, raising=False)


def test_the_jdk_is_looked_for_in_the_environment_first_and_java_on_the_path_last(tmp_path, monkeypatch):
    _no_local_jdk(monkeypatch)
    assert targets.java_home() == "" and targets.java() == "java"
    monkeypatch.setenv("JAVA_HOME", "/jdk/ci")
    assert targets.java_home() == "/jdk/ci" and targets.java() == "/jdk/ci/bin/java"
    monkeypatch.setattr(targets, "_HOMEBREW_JDKS", (str(tmp_path / "absent"), str(tmp_path)))
    assert targets.java_home() == str(tmp_path)                    # an installed one before JAVA_HOME
    monkeypatch.setenv("OXPECKER_JAVA", "/jdk/run/bin/java")
    assert targets.java_home() == "/jdk/run" and targets.java() == "/jdk/run/bin/java"
    monkeypatch.setenv("OXPECKER_JAVA_HOME", "/jdk/build")
    assert targets.java_home() == "/jdk/build" and targets.java() == "/jdk/run/bin/java"
    monkeypatch.setenv("OXPECKER_JAVA", "java21")                  # a bare command names no home
    monkeypatch.delenv("OXPECKER_JAVA_HOME")
    assert targets.java_home() == str(tmp_path) and targets.java() == "java21"


def test_the_launcher_runs_the_java_of_the_environment(tmp_path, monkeypatch):
    """bin/harness with a stand-in `java` that prints which one it is: OXPECKER_JAVA wins over
    OXPECKER_JAVA_HOME, and the launcher needs neither of them to name a Homebrew path."""
    import subprocess

    from oxpecker import HARNESS_BIN

    def stand_in(home, says):
        (home / "bin").mkdir(parents=True)
        java = home / "bin" / "java"
        java.write_text(f"#!/bin/sh\necho {says}\n")
        java.chmod(0o755)
        return java

    run_with = stand_in(tmp_path / "run", "run-with")
    stand_in(tmp_path / "build", "build-with")
    monkeypatch.delenv(targets.ENV, raising=False)
    monkeypatch.delenv("OXPECKER_JAVA", raising=False)
    monkeypatch.setenv("OXPECKER_JAVA_HOME", str(tmp_path / "build"))
    assert subprocess.run([str(HARNESS_BIN)], capture_output=True, text=True).stdout.strip() == "build-with"
    monkeypatch.setenv("OXPECKER_JAVA", str(run_with))
    assert subprocess.run([str(HARNESS_BIN)], capture_output=True, text=True).stdout.strip() == "run-with"
