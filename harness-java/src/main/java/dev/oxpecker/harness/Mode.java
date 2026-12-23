package dev.oxpecker.harness;

import org.mozilla.javascript.Context;

/** The Rhino execution configurations under test. */
public enum Mode {
    /** The original interpreter (bytecode in an InterpreterData). */
    INTERPRETED("interpreted", true, RhinoCompat.INTERPRETER),
    COMPILED("compiled", false, RhinoCompat.COMPILER),
    /** Interpreter with a no-op Debugger attached, as in Rhino's own test262 runner. */
    DEBUGGER("debugger", true, RhinoCompat.INTERPRETER),
    /**
     * Rhino's second interpreter (instruction objects and operands), selectable upstream since
     * 2026-12-20. Not available on a Rhino without EvaluationMethod.InterpreterV2: a request for
     * it there is answered with status unsupported, reason evaluator.
     */
    INTERPRETED_V2("interpreted-v2", true, RhinoCompat.INTERPRETER_V2);

    public final String wire;
    public final boolean interpreted;
    /** The name of the Context.EvaluationMethod this mode runs scripts with. */
    public final String evaluator;

    Mode(String wire, boolean interpreted, String evaluator) {
        this.wire = wire;
        this.interpreted = interpreted;
        this.evaluator = evaluator;
    }

    /** Whether the Rhino in this JVM has the mode's evaluation method. */
    public boolean available() {
        return RhinoCompat.hasEvaluationMethod(evaluator);
    }

    public static Mode fromWire(String s) {
        for (Mode m : values()) {
            if (m.wire.equals(s)) return m;
        }
        throw new IllegalArgumentException("unknown mode: " + s);
    }

    void configure(Context cx) {
        RhinoCompat.select(cx, evaluator);
        if (this == DEBUGGER) cx.setDebugger(new NoOpDebugger(), null);
    }
}
