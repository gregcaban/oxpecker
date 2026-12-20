package dev.oxpecker.harness;

import org.mozilla.javascript.Script;

/**
 * What a class ClassCompiler generated calls from its {@code main(String[])}: {@code
 * mainMethodClass.main(Script, String[])}, Rhino's hook for running a script compiled ahead of
 * time. The stock one (OptRuntime.main) runs the script in a new global; this one hands the
 * Script object to {@link ClassFiles}, which runs it as it runs any other. Public, with a public
 * static method: the generated class is in another package and class loader.
 */
public final class ClassFileMain {
    private static final ThreadLocal<Script> HANDED = new ThreadLocal<>();

    private ClassFileMain() {}

    public static void main(Script script, String[] args) {
        HANDED.set(script);
    }

    static Script take() {
        Script s = HANDED.get();
        HANDED.remove();
        return s;
    }
}
