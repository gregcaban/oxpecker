import org.mozilla.javascript.CompilerEnvirons;
import org.mozilla.javascript.DefiningClassLoader;
import org.mozilla.javascript.optimizer.ClassCompiler;

/**
 * Jsc SOURCE: compiles SOURCE as Rhino's jsc does (ClassCompiler with its stock main method class,
 * OptRuntime) and runs the generated main. No harness code is involved. Run from source on a harness
 * jar's classpath: java -cp harness-java/build/libs/harness-master.jar harness-java/tools/Jsc.java 'var r = /a/; r.test("a");'
 *
 * What it shows: a regexp literal in a script compiled this way fails with a NullPointerException
 * ("this.re" is null), on Rhino 1.9.2 and on master 4c3d79b: the generated class's _reInit, which
 * fills the table of compiled regexps, is called by Codegen.defineClass for a script compiled in
 * memory and by nothing for class files (tests/test_harness.py checks it).
 */
public class Jsc {
    public static void main(String[] args) throws Exception {
        ClassCompiler compiler = new ClassCompiler(new CompilerEnvirons());
        Object[] classes = compiler.compileToClassFiles(args[0], "t.js", 1, "T");
        DefiningClassLoader loader = new DefiningClassLoader();
        Class<?>[] defined = new Class<?>[classes.length / 2];
        for (int i = 0; i < classes.length; i += 2) {
            defined[i / 2] = loader.defineClass((String) classes[i], (byte[]) classes[i + 1]);
        }
        for (Class<?> c : defined) {
            try {
                c.getMethod("main", String[].class).invoke(null, (Object) new String[0]);
                System.out.println("ran " + c.getName());
                return;
            } catch (NoSuchMethodException e) {
                // not the class with main
            }
        }
    }
}
