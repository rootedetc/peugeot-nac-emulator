// Ghidra headless postScript: decompile functions whose symbol name matches a
// regex (uses the same DecompInterface setup as DecompileAll.java).
// Args: <output.c> <regex>
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import java.io.*;
import java.util.regex.*;

public class DecompileMatch extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        Pattern pattern = Pattern.compile(args[1]);
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.setSimplificationStyle("decompile");
        boolean opened = di.openProgram(currentProgram);
        println("decompiler opened=" + opened + " pattern=" + args[1]);
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        int n = 0, ok = 0;
        while (it.hasNext()) {
            Function f = it.next();
            n++;
            if (f.isThunk() || f.isExternal()) continue;
            if (!pattern.matcher(f.getName()).find()) continue;
            try {
                DecompileResults r = di.decompileFunction(f, 120, monitor);
                if (r != null && r.decompileCompleted() && r.getDecompiledFunction() != null) {
                    ok++;
                    pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint()
                               + " size=" + f.getBody().getNumAddresses());
                    pw.println(r.getDecompiledFunction().getC());
                    pw.println();
                } else if (r != null) {
                    println("SKIP " + f.getName() + ": " + r.getErrorMessage());
                }
            } catch (Exception e) {
                println("EXC " + f.getName() + ": " + e);
            }
        }
        pw.close();
        println("decompiled " + ok + " matching of " + n + " functions -> " + args[0]);
    }
}
