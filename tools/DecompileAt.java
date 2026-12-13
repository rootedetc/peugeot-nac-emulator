// Ghidra headless: force-disassemble a VA range, create functions, decompile them.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import java.io.*;

public class DecompileAt extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();  // out.c  va1..vaN
        PrintWriter pw = new PrintWriter(new FileWriter(args[0]));
        DecompInterface di = new DecompInterface();
        di.setOptions(new DecompileOptions());
        di.setSimplificationStyle("decompile");
        di.openProgram(currentProgram);
        FunctionManager fm = currentProgram.getFunctionManager();
        for (int i = 1; i < args.length; i++) {
            Address a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(args[i]);
            for (int off = 0; off < 0x400; off += 4) {
                try { disassemble(a.add(off)); } catch (Exception e) { }
            }
            Function f = getFunctionAt(a);
            if (f == null) { f = createFunction(a, null); }
            if (f == null) { pw.println("// no function at " + a); continue; }
            try { f = fm.getFunctionAt(f.getEntryPoint()); } catch (Exception e) {}
            DecompileResults r = di.decompileFunction(f, 180, monitor);
            if (r != null && r.decompileCompleted()) {
                pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint() + " size=" + f.getBody().getNumAddresses());
                pw.println(r.getDecompiledFunction().getC());
            } else {
                pw.println("//==== " + f.getName() + " @ " + f.getEntryPoint() + " DECOMP FAILED");
            }
        }
        pw.close();
        println("done -> " + args[0]);
    }
}
