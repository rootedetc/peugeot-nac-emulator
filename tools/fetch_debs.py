import json, os, subprocess, sys, concurrent.futures as cf
from pathlib import Path
BASE_URL = "https://archive.debian.org/debian/"
ROOT = Path(__file__).resolve().parents[1]
OUT = str(ROOT / "emulator-rt/debs")
pkgs = json.load(open(ROOT / "repos/psa_NAC-emulator/tools/render-packages.json"))
os.makedirs(OUT, exist_ok=True)
def dl(p):
    fn = p["Filename"].split("/")[-1]
    dest = os.path.join(OUT, fn)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return (fn, "cached")
    url = BASE_URL + p["Filename"]
    r = subprocess.run(["curl", "-sfL", "--max-time", "120", "-o", dest, url], capture_output=True)
    if r.returncode != 0:
        return (fn, "FAIL " + r.stderr.decode()[:120])
    return (fn, "ok %d" % os.path.getsize(dest))
done = 0
with cf.ThreadPoolExecutor(8) as ex:
    for fn, st in ex.map(dl, pkgs):
        done += 1
        print(done, fn, st, flush=True)
print("ALL DONE", done, "of", len(pkgs))
