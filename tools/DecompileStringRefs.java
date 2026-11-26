// Ghidra headless postScript: find an ASCII needle in memory, then decompile
// every function that references it. Args: <output.c> <needle>
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.*;
import java.io.*;
import java.util.*;

public class DecompileStringRefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        byte[] needle = args[1].getBytes("US-ASCII");
        Memory mem = currentProgram.getMemory();
        Address found = mem.findBytes(currentProgram.getMinAddress(),
                                      currentProgram.getMaxAddress(),
                                      needle, null, true, monitor);
        int nfound = 0;
        Set<Address> done = new HashSet<>();
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.setSimplificationStyle("decompile");
        boolean opened = di.openProgram(currentProgram);
        println("decompiler opened=" + opened + " needle=" + args[1]);
        while (found != null && nfound < 10) {
            nfound++;
            println("needle at " + found);
            Reference[] refs = getReferencesTo(found);
            println("  refs=" + refs.length);
            for (Reference r : refs) {
                Function f = getFunctionContaining(r.getFromAddress());
                if (f == null) continue;
                if (!done.add(f.getEntryPoint())) continue;
                pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint()
                           + " size=" + f.getBody().getNumAddresses()
                           + " (refs string at " + found + ")");
                try {
                    DecompileResults res = di.decompileFunction(f, 120, monitor);
                    if (res != null && res.decompileCompleted() && res.getDecompiledFunction() != null) {
                        pw.println(res.getDecompiledFunction().getC());
                    } else {
                        pw.println("// decompile failed: " + (res == null ? "null" : res.getErrorMessage()));
                    }
                } catch (Exception e) {
                    pw.println("// exception: " + e);
                }
                pw.println();
            }
            found = mem.findBytes(found.add(1), currentProgram.getMaxAddress(),
                                  needle, null, true, monitor);
        }
        pw.close();
        println("wrote " + args[0] + " (" + done.size() + " functions, " + nfound + " needle hits)");
    }
}
