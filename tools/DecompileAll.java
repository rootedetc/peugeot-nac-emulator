// Ghidra headless postScript: decompile all non-thunk functions to a single .c file.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import java.io.*;

public class DecompileAll extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        pw.println("// decompiled from: " + currentProgram.getName() + " arch=" + currentProgram.getLanguage());
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.setSimplificationStyle("decompile");
        boolean opened = di.openProgram(currentProgram);
        println("decompiler opened=" + opened);
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        int n = 0, ok = 0;
        while (it.hasNext()) {
            Function f = it.next();
            n++;
            if (f.isThunk() || f.isExternal()) continue;
            try {
                DecompileResults r = di.decompileFunction(f, 120, monitor);
                if (r != null && r.decompileCompleted() && r.getDecompiledFunction() != null) {
                    ok++;
                    pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint() + " size=" + f.getBody().getNumAddresses());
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
        println("decompiled " + ok + "/" + n + " functions -> " + args[0]);
    }
}
