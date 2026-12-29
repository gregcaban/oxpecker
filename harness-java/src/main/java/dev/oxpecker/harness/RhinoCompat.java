package dev.oxpecker.harness;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import org.mozilla.javascript.Context;
import org.mozilla.javascript.Script;

/**
 * Every call that depends on a particular Rhino version lives here, so that bumping
 * {@code rhinoVersion} in gradle.properties touches one file. Optional APIs are reached
 * reflectively and degrade to "unknown" rather than failing to compile. Calls that take a scope
 * cannot be: its static type changed in 2.0 (VarScope), so they live in Scopes, one source
 * file per API line (src/rhino1, src/rhino2).
 */
final class RhinoCompat {
    private RhinoCompat() {}

    private static final Method SET_EVALUATION_METHOD = find(Context.class, "setEvaluationMethod", evaluationMethodClass());
    private static final Method SET_OPTIMIZATION_LEVEL = find(Context.class, "setOptimizationLevel", int.class);
    private static final Method SET_INTERPRETED_MODE = find(Context.class, "setInterpretedMode", boolean.class);
    private static final Method PROCESS_MICROTASKS = find(Context.class, "processMicrotasks");
    private static final Method SET_MAX_INTERPRETER_STACK_DEPTH = find(Context.class, "setMaximumInterpreterStackDepth", int.class);

    /** The names of Rhino's evaluation methods (Context.EvaluationMethod, where it exists). */
    static final String INTERPRETER = "Interpreter";
    static final String INTERPRETER_V2 = "InterpreterV2";
    static final String COMPILER = "Compiler";

    /**
     * The enum value of an evaluation method, or null when this Rhino has no such value (no enum at
     * all before 2.0; no InterpreterV2 before upstream commit 2a0c667d66).
     */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static Object evaluationMethod(String name) {
        Class<?> em = evaluationMethodClass();
        if (em == null) return null;
        try {
            return Enum.valueOf((Class<? extends Enum>) em.asSubclass(Enum.class), name);
        } catch (IllegalArgumentException e) {
            return null;
        }
    }

    /** Whether this Rhino can run a script with the named evaluation method. */
    static boolean hasEvaluationMethod(String name) {
        if (SET_EVALUATION_METHOD != null) return evaluationMethod(name) != null;
        return name.equals(INTERPRETER) || name.equals(COMPILER);
    }

    /**
     * Selects an evaluation method by its name, with whichever API this Rhino offers. By name and
     * never through "interpreted or not": since upstream has two interpreters, which one
     * setInterpretedMode(true) means is a configuration switch of Rhino's (rhino.newInterpreter),
     * and the mode called interpreted here must stay the original one.
     */
    static void select(Context cx, String name) {
        try {
            if (SET_EVALUATION_METHOD != null) {
                Object value = evaluationMethod(name);
                if (value == null) throw new UnsupportedOperationException("no evaluation method " + name + " on this Rhino");
                SET_EVALUATION_METHOD.invoke(cx, value);
            } else if (!name.equals(INTERPRETER) && !name.equals(COMPILER)) {
                throw new UnsupportedOperationException("no evaluation method " + name + " on this Rhino");
            } else if (SET_INTERPRETED_MODE != null) {
                SET_INTERPRETED_MODE.invoke(cx, name.equals(INTERPRETER));
            } else if (SET_OPTIMIZATION_LEVEL != null) {
                SET_OPTIMIZATION_LEVEL.invoke(cx, name.equals(INTERPRETER) ? -1 : 9);
            } else {
                throw new IllegalStateException("no API to select the evaluation method on this Rhino");
            }
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    /**
     * Runs queued Promise jobs; a no-op on Rhino versions without an explicit microtask queue.
     * The jobs run script code, so whatever they throw (the budget's timeout, a script's own
     * exception, a stack overflow) leaves as itself and not inside the reflective call's
     * InvocationTargetException: the caller classifies it as it does for the script's body.
     */
    static void drainMicrotasks(Context cx) {
        if (PROCESS_MICROTASKS == null) return;
        try {
            PROCESS_MICROTASKS.invoke(cx);
        } catch (InvocationTargetException e) {
            Throwable cause = e.getCause();
            if (cause instanceof RuntimeException r) throw r;
            if (cause instanceof Error err) throw err;
            throw new IllegalStateException(cause != null ? cause : e);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Caps the interpreter's heap-allocated frame stack, where supported. */
    static void setInterpreterStackDepth(Context cx, int frames) {
        if (SET_MAX_INTERPRETER_STACK_DEPTH == null) return;
        try {
            SET_MAX_INTERPRETER_STACK_DEPTH.invoke(cx, frames);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    /**
     * The name of the evaluation method a compiled Script object really came from, or null if
     * this Rhino gives no way to tell. Rhino silently falls back to the interpreter when
     * codegen hits a class-file limit, so the mode cannot simply be assumed.
     *
     * <p>Strategies, most specific first: the 2.0 descriptor's code object is an
     * InterpreterData for the original interpreter's scripts and an
     * {@code org.mozilla.javascript.interpreterv2.CompilerData} for the second interpreter's;
     * older Rhinos return an InterpretedFunction for interpreted scripts and an instance of a
     * generated {@code org.mozilla.javascript.gen.*} class for compiled ones.
     */
    static String evaluatorOf(Script script) {
        try {
            Method getDescriptor = find(script.getClass(), "getDescriptor");
            if (getDescriptor != null) {
                Object descriptor = getDescriptor.invoke(script);
                if (descriptor != null) {
                    Method getCode = find(descriptor.getClass(), "getCode");
                    if (getCode != null) {
                        Object code = getCode.invoke(descriptor);
                        if (code != null) {
                            String name = code.getClass().getName();
                            if (name.equals("org.mozilla.javascript.InterpreterData")) return INTERPRETER;
                            if (name.startsWith("org.mozilla.javascript.interpreterv2.")) return INTERPRETER_V2;
                            return COMPILER;
                        }
                    }
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ignored) {
            // fall through to the class-name heuristic
        }
        String cls = script.getClass().getName();
        if (cls.startsWith("org.mozilla.javascript.gen.")) return COMPILER;
        if (cls.equals("org.mozilla.javascript.InterpretedFunction")) return INTERPRETER;
        return null;
    }

    /** Whether a Script came from the bytecode compiler, or null if this Rhino cannot tell. */
    static Boolean wasCompiled(Script script) {
        String evaluator = evaluatorOf(script);
        return evaluator == null ? null : evaluator.equals(COMPILER);
    }

    private static Class<?> evaluationMethodClass() {
        try {
            return Class.forName("org.mozilla.javascript.Context$EvaluationMethod");
        } catch (ClassNotFoundException e) {
            return null;
        }
    }

    private static Method find(Class<?> cls, String name, Class<?>... params) {
        if (cls == null) return null;
        for (Class<?> p : params) if (p == null) return null;
        try {
            Method m = cls.getMethod(name, params);
            m.setAccessible(true);
            return m;
        } catch (NoSuchMethodException | RuntimeException e) {
            return null;
        }
    }
}
