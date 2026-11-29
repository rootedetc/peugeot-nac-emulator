// Ghidra headless postScript: decompile every function that references one or
// more addresses (code or data). Args: <output.c> <hex-addr> [<hex-addr> ...]
// Used by the T-NAV-4 lane to find who registers/consumes an NRemoting service
// holder: the holder's INKEServiceHolder setter/getter and its vtable are data
// addresses, so their incoming references point at the (de)registration sites.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.io.*;
import java.util.*;

public class DecompileAddrRefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        Set<Address> done = new HashSet<>();
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.setSimplificationStyle("decompile");
        boolean opened = di.openProgram(currentProgram);
        println("decompiler opened=" + opened);
        // args[1..] are hex addresses (optionally 0x-prefixed).
        for (int i = 1; i < args.length; i++) {
            String s = args[i].trim();
            if (s.isEmpty()) continue;
            Address addr = toAddr(s);
            pw.println("//#### address " + addr);
            Reference[] refs = getReferencesTo(addr);
            println("addr " + addr + " refs=" + refs.length);
            for (Reference r : refs) {
                pw.println("//   ref from " + r.getFromAddress() + " type=" + r.getReferenceType());
                Function f = getFunctionContaining(r.getFromAddress());
                if (f == null) continue;
                if (!done.add(f.getEntryPoint())) continue;
                pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint()
                           + " size=" + f.getBody().getNumAddresses()
                           + " (refs " + addr + ")");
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
        }
        pw.close();
        println("wrote " + args[0] + " (" + done.size() + " functions)");
    }
}
