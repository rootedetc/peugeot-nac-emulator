// Ghidra headless: decompile functions referencing a given address. Args: <out.c> <hexaddr>
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.io.*;
import java.util.*;
public class DecompileAddrRefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        Address target = currentProgram.getAddressFactory().getAddress(args[1]);
        Reference[] refs = getReferencesTo(target);
        println("refs to " + target + " = " + refs.length);
        Set<Address> done = new HashSet<>();
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.openProgram(currentProgram);
        for (Reference r : refs) {
            Function f = getFunctionContaining(r.getFromAddress());
            if (f == null) continue;
            if (!done.add(f.getEntryPoint())) continue;
            pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint() + " (refs " + target + " via " + r.getFromAddress() + ")");
            DecompileResults res = di.decompileFunction(f, 120, monitor);
            if (res != null && res.decompileCompleted() && res.getDecompiledFunction() != null)
                pw.println(res.getDecompiledFunction().getC());
            else pw.println("// decompile failed");
        }
        pw.close();
        println("wrote " + args[0] + " (" + done.size() + " functions)");
    }
}
