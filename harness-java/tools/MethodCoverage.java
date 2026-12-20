import java.io.FileInputStream;
import java.io.InputStream;
import java.util.Enumeration;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import org.jacoco.core.analysis.Analyzer;
import org.jacoco.core.analysis.CoverageBuilder;
import org.jacoco.core.analysis.IClassCoverage;
import org.jacoco.core.analysis.IMethodCoverage;
import org.jacoco.core.data.ExecutionDataReader;
import org.jacoco.core.data.ExecutionDataStore;
import org.jacoco.core.data.SessionInfoStore;

/**
 * Per-method line counters of Rhino classes from a JaCoCo .exec file. Not part of the harness jar
 * (so it needs no rebuild): oxpecker coverage --methods runs it as a single-file program on the
 * harness jar's classpath, which holds JaCoCo's analysis and Rhino:
 *
 *   java -cp harness-java/build/libs/oxpecker-harness-all.jar harness-java/tools/MethodCoverage.java \
 *        COVERAGE.EXEC org.mozilla.javascript.ScriptRuntime [CLASS ...]
 *
 * Prints one tab-separated line per method of each named class and its nested classes: class,
 * method, descriptor, first line, lines missed, lines total, entered (1/0).
 */
public class MethodCoverage {
    public static void main(String[] args) throws Exception {
        ExecutionDataStore store = new ExecutionDataStore();
        try (FileInputStream in = new FileInputStream(args[0])) {
            ExecutionDataReader r = new ExecutionDataReader(in);
            r.setSessionInfoVisitor(new SessionInfoStore());
            r.setExecutionDataVisitor(store);
            r.read();
        }
        CoverageBuilder builder = new CoverageBuilder();
        Analyzer analyzer = new Analyzer(store, builder);
        String jarPath = org.mozilla.javascript.Context.class.getProtectionDomain().getCodeSource().getLocation().getPath();
        try (JarFile jar = new JarFile(jarPath)) {
            Enumeration<JarEntry> entries = jar.entries();
            while (entries.hasMoreElements()) {
                JarEntry je = entries.nextElement();
                String n = je.getName();
                if (!n.startsWith("org/mozilla/javascript/") || !n.endsWith(".class") || n.startsWith("org/mozilla/javascript/gen/")) continue;
                try (InputStream in = jar.getInputStream(je)) {
                    analyzer.analyzeClass(in, n);
                }
            }
        }
        for (IClassCoverage cc : builder.getClasses()) {
            String name = cc.getName().replace('/', '.');
            String outer = name.replaceAll("\\$.*", "");
            boolean wanted = false;
            for (int i = 1; i < args.length; i++) if (outer.equals(args[i])) wanted = true;
            if (!wanted) continue;
            for (IMethodCoverage m : cc.getMethods()) {
                System.out.println(name + "\t" + m.getName() + "\t" + m.getDesc() + "\t" + m.getFirstLine() + "\t"
                        + m.getLineCounter().getMissedCount() + "\t" + m.getLineCounter().getTotalCount() + "\t"
                        + (m.getMethodCounter().getCoveredCount() > 0 ? 1 : 0));
            }
        }
    }
}
