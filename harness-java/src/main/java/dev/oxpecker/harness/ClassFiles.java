package dev.oxpecker.harness;

import org.mozilla.javascript.CompilerEnvirons;
import org.mozilla.javascript.Context;
import org.mozilla.javascript.GeneratedClassLoader;
import org.mozilla.javascript.Script;
import org.mozilla.javascript.optimizer.ClassCompiler;

/**
 * The compiled mode by way of class files: {@code ClassCompiler.compileToClassFiles}, the bytes
 * defined through a class loader and the main class instantiated, as a script compiled ahead of
 * time by {@code jsc} is run. {@code Context.compileString} generates the same code and never
 * goes through ClassCompiler (211 of its 211 lines never ran in a campaign).
 *
 * <p>Off unless OXPECKER_CLASS_COMPILER=N is set: then one compiled-mode program in N takes this
 * path, chosen by the hash of its source, so the same source takes the same path every time
 * (N=1: all of them). The outcome says which path ran ({@code classCompiler}).
 */
final class ClassFiles {
    private static final int EVERY = every();

    private ClassFiles() {}

    private static int every() {
        String v = System.getenv("OXPECKER_CLASS_COMPILER");
        if (v == null || v.isBlank()) return 0;
        try {
            return Math.max(0, Integer.parseInt(v.trim()));
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    static boolean wanted(Mode mode, String source) {
        return EVERY > 0 && mode == Mode.COMPILED && Math.floorMod(source.hashCode(), EVERY) == 0;
    }

    /**
     * Compiles to class files, defines them and asks the generated code for its Script. Which
     * class holds the script differs between Rhino lines (1.x: the main class is the script;
     * 2.0: a descriptor per function and a NAMEMain class that builds a JSScript), so the one
     * thing both generate is used: a {@code public static void main(String[])} that calls
     * {@code mainMethodClass.main(Script, String[])}, here {@link ClassFileMain}. Syntax errors
     * are RhinoExceptions, as from compileString.
     */
    static Script compile(Context cx, String source, String sourceName, int line) throws ReflectiveOperationException {
        CompilerEnvirons env = new CompilerEnvirons();
        env.initFromContext(cx);
        ClassCompiler compiler = new ClassCompiler(env);
        compiler.setMainMethodClass(ClassFileMain.class.getName());
        Object[] classes = compiler.compileToClassFiles(source, sourceName, line, "OxpeckerScript");
        GeneratedClassLoader loader = cx.createClassLoader(ClassFiles.class.getClassLoader());
        Class<?>[] defined = new Class<?>[classes.length / 2];
        for (int i = 0; i < classes.length; i += 2) {
            defined[i / 2] = loader.defineClass((String) classes[i], (byte[]) classes[i + 1]);
        }
        for (Class<?> c : defined) loader.linkClass(c);
        // The generated class's tables of regexp and template literals are filled by static methods
        // that Codegen.defineClass calls for a script compiled in memory, and that nothing calls for
        // class files: run through Rhino's own main hook, such a script fails on its first regexp
        // literal (NullPointerException: this.re is null; harness-java/tools/Jsc.java shows it without
        // this harness, on 1.9.2 and on master). They are called here, or a quarter of the generated
        // programs would stop at that one bug.
        for (Class<?> c : defined) {
            for (java.lang.reflect.Method m : c.getDeclaredMethods()) {
                if (!java.lang.reflect.Modifier.isStatic(m.getModifiers())) continue;
                boolean regexps = m.getName().equals("_reInit") && m.getParameterCount() == 1;
                boolean templates = m.getName().equals("_qInit") && m.getParameterCount() == 0;
                if (!regexps && !templates) continue;
                m.setAccessible(true);
                try {
                    if (regexps) m.invoke(null, cx);
                    else m.invoke(null);
                } catch (java.lang.reflect.InvocationTargetException e) {
                    if (e.getCause() instanceof RuntimeException re) throw re;      // a pattern Rhino rejects
                    throw e;
                }
            }
        }
        for (Class<?> c : defined) {
            java.lang.reflect.Method main;
            try {
                main = c.getMethod("main", String[].class);
            } catch (NoSuchMethodException e) {
                continue;
            }
            try {
                main.invoke(null, (Object) new String[0]);
            } catch (java.lang.reflect.InvocationTargetException e) {
                if (e.getCause() instanceof RuntimeException re) throw re;
                if (e.getCause() instanceof Error err) throw err;
                throw e;
            }
            Script script = ClassFileMain.take();
            if (script != null) return script;
        }
        throw new IllegalStateException("no generated class handed over a Script (" + defined.length + " classes)");
    }
}
