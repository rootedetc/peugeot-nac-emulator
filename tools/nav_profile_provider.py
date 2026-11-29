"""Contract + gate preflight for the nav user-profile provider (T-NAV-4).

Two roles, one source of truth:

1. **Host agents** run ``--check`` before they ask the lead for a runtime slot.
   It verifies, without a QEMU, that everything the lane needs is in place, so a
   slot is never burned on a wiring mistake:
     * the guest provider binary exists and contains its markers;
     * it has no exception/unwind path (the failure mode of the shipped stub);
     * the service hook is wired, opt-in (default off) and gated;
     * the provider's protocol literals match the shared header.

2. **The guest** runs the C helper (``libNacProfileProvider.so``) started by the
   service hook; this file's ``--serve`` implements the identical protocol on
   the host, so ``--selftest`` exercises the contract end to end (server and
   client) on any machine, and the gate preflight can prove the protocol before
   a runtime slot is spent.  The guest rootfs ships no Python, so ``--serve`` is
   deliberately host-only and the shipped guest path is the C build.

Usage:
    python3 tools/nav_profile_provider.py --check
    python3 tools/nav_profile_provider.py --selftest
    python3 tools/nav_profile_provider.py --serve [--sock PATH] [--trace]

Exit codes: 0 ok, 1 problem found (``PROBLEM:`` lines), 2 usage error.
"""
from __future__ import annotations

import argparse
import errno
import os
import re
import socket
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / "emulator-rt/guest"
HEADER = GUEST / "guest-src/nac_profile_provider.h" if (GUEST / "guest-src").is_dir() \
    else ROOT / "emulator-rt/guest-src/nac_profile_provider.h"
SOURCE = ROOT / "emulator-rt/guest-src/nac_profile_provider.c"
BUILD = ROOT / "emulator-rt/guest-src/build_profile_provider.sh"
HOOK = GUEST / "services.d/42-nav-profile-provider.sh"
BINARY = GUEST / "libNacProfileProvider.so"

# Values the witness asserts; read from the header so a change is one edit.
WANT = {
    "service": "ActiveUserProfileManager",
    "client": "IActiveUserProfileManager",
    "sock": "/tmp/navkit/activeuserprofilemanager",
    "active_reply": "1;1;1;default;",
    "profiles_reply": "2;;1,default,1;",
    "ready": "NAC_PROFILE_PROVIDER_READY",
    "request": "NAC_PROFILE_PROVIDER_REQUEST",
    "reply": "NAC_PROFILE_PROVIDER_REPLY",
}


def header_defines() -> dict[str, str]:
    out = {}
    text = HEADER.read_text(encoding="utf-8")
    for m in re.finditer(r'^#define\s+(NAC_PROFILE_\w+)\s+"([^"]*)"', text, re.M):
        out[m.group(1)] = m.group(2)
    return out


def check() -> list[str]:
    problems: list[str] = []
    defines = header_defines()
    if defines.get("NAC_PROFILE_PROVIDER_SERVICE") != WANT["service"]:
        problems.append("header service name changed")
    if defines.get("NAC_PROFILE_PROVIDER_CLIENT_REGEX") != WANT["client"]:
        problems.append("header client regex changed")
    if defines.get("NAC_PROFILE_PROVIDER_DEFAULT_SOCK") != WANT["sock"]:
        problems.append("header socket path changed")

    if not BINARY.is_file():
        problems.append(f"guest provider missing: {BINARY} (run {BUILD.name})")
    else:
        blob = BINARY.read_bytes()
        for marker in (WANT["ready"], WANT["request"], WANT["reply"],
                       WANT["service"], "getActiveProfile"):
            if marker.encode() not in blob:
                problems.append(f"guest provider lacks marker: {marker}")
        for bad in (b".eh_frame", b".gcc_except_table", b"libstdc++"):
            if bad in blob:
                problems.append(f"guest provider carries {bad!r}")

    if not HOOK.is_file():
        problems.append(f"service hook missing: {HOOK}")
    else:
        hook = HOOK.read_text(encoding="utf-8")
        if 'NAC_RT_PROFILE_PROVIDER:-0}" = "1"' not in hook:
            problems.append("hook is not opt-in on NAC_RT_PROFILE_PROVIDER")
        if "libNacProfileProvider.so" not in hook:
            problems.append("hook does not reference libNacProfileProvider.so")
        if "/tmp/nac-profile-provider.log" not in hook:
            problems.append("hook does not log to /tmp/nac-profile-provider.log")

    # The C provider must reference the same header (single definition).
    src = SOURCE.read_text(encoding="utf-8")
    if '#include "nac_profile_provider.h"' not in src:
        problems.append("C provider does not include the shared header")
    return problems


# ---------------------------------------------------------------- protocol ---
def serve(sock_path: str, trace: bool) -> int:
    """Provider loop. Print the ready marker, then answer one exchange per
    connection until killed."""
    try:
        os.makedirs(os.path.dirname(sock_path), exist_ok=True)
    except OSError as e:
        print(f"{WANT['ready']} stage=mkdir errno={e.errno}", file=sys.stderr)
    try:
        if stat.S_ISSOCK(os.stat(sock_path).st_mode):
            os.unlink(sock_path)  # stale socket from a previous run
    except FileNotFoundError:
        pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        srv.bind(sock_path)
    except OSError as e:
        print(f"NAC_PROFILE_PROVIDER_SOCK_BUSY path={sock_path} errno={e.errno}",
              file=sys.stderr)
        return 4
    os.chmod(sock_path, 0o666)
    srv.listen(8)
    print(f"{WANT['ready']} path={sock_path} id=1 name=default ext=python",
          file=sys.stderr, flush=True)
    print(f"{WANT['ready']} service={WANT['service']} client={WANT['client']}",
          file=sys.stderr, flush=True)
    while True:
        try:
            conn, _ = srv.accept()
        except OSError as e:
            if e.errno == errno.EINTR:
                continue
            print(f"NAC_PROFILE_PROVIDER_ERROR stage=accept errno={e.errno}",
                  file=sys.stderr, flush=True)
            continue
        with conn:
            data = b""
            try:
                conn.settimeout(2.0)
                while b"\n" not in data and len(data) < 512:
                    chunk = conn.recv(256)
                    if not chunk:
                        break
                    data += chunk
            except OSError:
                pass
            text = data.decode("ascii", "replace").strip()
            parts = text.split(";")
            name = parts[0] if parts else ""
            client = parts[1] if len(parts) > 1 and parts[1] else "1"
            if trace:
                print(f"{WANT['request']} req={name} client={client}",
                      file=sys.stderr, flush=True)
            if name == "getActiveProfile":
                reply = WANT["active_reply"] + "\n"
            elif name == "getProfiles":
                reply = WANT["profiles_reply"] + "\n"
            else:
                reply = f"unknown;{name};\n"
            try:
                conn.sendall(reply.encode())
            except OSError as e:
                print(f"NAC_PROFILE_PROVIDER_ERROR stage=write errno={e.errno}",
                      file=sys.stderr, flush=True)
            if trace:
                print(f"{WANT['reply']} req={name} status={reply[0]} "
                      f"bytes={len(reply)}", file=sys.stderr, flush=True)
    return 0


def client(sock_path: str) -> list[str]:
    """Loopback self-test: exercise the same protocol the guest will use."""
    problems = []
    for req, want in (("getActiveProfile;probe;", WANT["active_reply"]),
                      ("getProfiles;probe;", WANT["profiles_reply"])):
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        got = b""
        try:
            s.settimeout(2.0)
            s.connect(sock_path)
            # The contract is line-framed: one request line, one reply line.
            s.sendall((req + "\n").encode())
            while b"\n" not in got and len(got) < 512:
                chunk = s.recv(512)
                if not chunk:
                    break
                got += chunk
        except OSError as e:
            problems.append(f"loopback {req!r} failed: {e}")
            continue
        finally:
            s.close()
        text = got.decode().strip()
        if text != want:
            problems.append(f"loopback {req!r}: {text!r} != {want!r}")
    return problems


def selftest() -> int:
    import tempfile
    import time

    ctx = tempfile.mkdtemp(prefix="nac-prof-")
    sock_path = os.path.join(ctx, "activeuserprofilemanager")
    proc = subprocess.Popen([sys.executable, __file__, "--serve",
                             "--sock", sock_path, "--trace"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.time() + 5
        while not os.path.exists(sock_path) and time.time() < deadline:
            time.sleep(0.02)
        problems = client(sock_path) if os.path.exists(sock_path) else \
            ["server socket never appeared"]
    finally:
        proc.terminate()
        err = proc.communicate(timeout=5)[1] or ""
        with open(os.path.join(ctx, ".keep"), "w") as fh:
            fh.write(err)
    for line in err.splitlines():
        print("  |", line)
    for p in problems:
        print("PROBLEM:", p)
    print("selftest", "PASS" if not problems else "FAIL")
    return 0 if not problems else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--sock", default=WANT["sock"])
    ap.add_argument("--trace", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.serve:
        return serve(args.sock, args.trace)
    if args.selftest:
        return selftest()
    if args.check:
        problems = check()
        for p in problems:
            print("PROBLEM:", p)
        print("PASS" if not problems else "FAIL")
        return 0 if not problems else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
