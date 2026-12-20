import org.mozilla.javascript.Context;
import org.mozilla.javascript.Script;

/**
 * ThisUnderContinuations [SOURCE]: what top-level `this` is in an interpreted script, by each of
 * Rhino's ways of running one. No harness code is involved, and nothing but the standard scope
 * (Context.initSafeStandardObjects()). Run from source on a harness jar's classpath:
 * java -cp harness-java/build/libs/harness-master.jar harness-java/tools/ThisUnderContinuations.java
 *
 * The default SOURCE answers with a string: typeof this, whether this is undefined, and whether
 * a global `var` is a property of it. One line per entry point:
 *   Script.exec(cx, scope)
 *   Context.evaluateString(scope, ...)
 *   Context.executeScriptWithContinuations(script, scope)
 *
 * What it shows (tests/test_harness.py checks it): on Rhino 1.9.2 all three give the global
 * object; on master 4c3d79b, where a scope is a VarScope and no longer an object, the first two
 * give the global object and executeScriptWithContinuations gives undefined.
 */
public class ThisUnderContinuations {
    static final String DEFAULT_SOURCE =
            "var g = 1;"
                    + " (typeof this) + ' undefined=' + (this === undefined)"
                    + " + ' global=' + (this !== undefined && this !== null && this.g === 1);";

    public static void main(String[] args) throws Exception {
        String source = args.length > 0 ? args[0] : DEFAULT_SOURCE;
        try (Context cx = Context.enter()) {
            cx.setInterpretedMode(true);
            cx.setLanguageVersion(Context.VERSION_ES6);
            {
                var scope = cx.initSafeStandardObjects();
                Script script = cx.compileString(source, "t.js", 1, null);
                System.out.println("exec: " + script.exec(cx, scope));
            }
            {
                var scope = cx.initSafeStandardObjects();
                System.out.println("evaluateString: " + cx.evaluateString(scope, source, "t.js", 1, null));
            }
            {
                var scope = cx.initSafeStandardObjects();
                Script script = cx.compileString(source, "t.js", 1, null);
                System.out.println("executeScriptWithContinuations: " + cx.executeScriptWithContinuations(script, scope));
            }
        }
    }
}
