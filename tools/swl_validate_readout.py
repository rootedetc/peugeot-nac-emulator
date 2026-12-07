#!/usr/bin/env python3
"""Read out the SWL verifier probe: the §6.3 ordered marker ladder.

Source of truth for the ladder and for every marker string below:
`notes/re/swl-verifier-2026-12-07.md` §6.3 (static RE, pinned artifact
libswlprodext.so sha256 545d7574... / libsecuUtils.so sha256 952dbf6e...).
This tool only *classifies text a run produced*; it never invents a marker and
never claims the verifier passed unless the stock text says so.

Usage
  python3 tools/swl_validate_readout.py <console.log> [--json out.json]
                                       [--media PATH]

Two console shapes are understood:

* the stock text is printed by the guest (what the helper's held stdout does):
      ...helper markers...
      NAC_SWL_HELPER_BUILD_END file=/media/swl-pkg/.../MediaHeader/MediaVersion.ini ...
      pExt: MediaHeader verification status = 0
      pExt: CN (expected:Continental / NAC /) validation status=1
      ...helper markers...
* a plain log that interleaves everything (used by the offline tests and by
  hand-collected logs).

Ordered ladder (§6.3) - the FIRST marker present, top-down, names the branch:

  1  Invalid SWL Media: Media header not found:          (fixture/layout bug)
  2  Failed to init Security Interface!                  (secInit failed; NOT on
                                                          the SwlProdValidateMedia
                                                          path - see note)
  3  Failed to read secure date and time                 (F3 / U2)
     Failed to read secure time from persistence key.
  4  Retrieving Code Signing certificate from Media Version.   (CMS parse reached)
  5  SMIME_read_CMS()-> verification failed              (not S/MIME)
     No certificates found in Media Version !
  6  Number of certificates found in Media Version:      (count must be 1)
  7  Could NOT validate Common Name for CS! Retrieved CN: (pre-CMS reject, §4.2)
     CN (expected:<s>) validation status=0
  8  rootCA found:                                       (anchor path read)
  9  No (more) entries available! CS CA Certificate not found!
  10  CA Certificate for CS successfully found:          (about to verify)
  11  CMS_verify failed using flags 8256                 (F5 on MediaVersion.ini)
  12  MediaHeader verification status = 0                (stage verdict)
  13  Checksum for HashList.ini does not match:          (post-CMS)
      Hash List file not found:
  14  Media Header successfully validated!               (the only P2(a) marker)
  15  MediaHeader processing status = %d (with value 1)  (end of processing)
"""
import argparse
import json
import re
import sys
from pathlib import Path

HELPER_PREFIX = "NAC_SWL_HELPER_"
BUILD_END_RE = re.compile(rb"^NAC_SWL_HELPER_BUILD_END\b.*\r?$", re.M)
HELPER_DIRECT = re.compile(rb"^NAC_SWL_[A-Z_]+ ", re.M)

# (row, kind, pattern, label, meaning). `kind`:
#   'dlt'   -> printed only through the DLT user macros (SWL:PDXT/... , [SecuIF])
#   'uart'  -> printed by SwlProdPrintOnUART (printf, always visible)
# Absence of a 'dlt' row is evidence of absence ONLY when the run proves the
# connection was not opened (see classify()) or when a LATER row is present.
LADDER = [
    (1, "dlt", rb"Invalid SWL Media: Media header not found:",
     "Invalid SWL Media: Media header not found:",
     "mediaPath/MediaHeader/MediaVersion.ini not where the stock code looks - "
     "a fixture/layout bug, NOT a verifier verdict"),
    (2, "dlt", rb"Failed to init Security Interface!",
     "Failed to init Security Interface!",
     "secInit() failed (PKI/CRL managers). NOTE: this string is in "
     "SwlProdValidateItem, not on the SwlProdValidateMedia path, so on the "
     "driver-A helper it can only show up from a different call"),
    (3, "dlt", rb"Failed to read secure date and time|"
                rb"Failed to read secure time from persistence key\.",
     "Failed to read secure date and time",
     "F3: the secure clock (PCL key ERG_OVIP_SECURE_DATE_AND_TIME) is "
     "unavailable, so the verifier returns -1 BEFORE any CMS work (U2)"),
    (4, "dlt", rb"Retrieving Code Signing certificate from Media Version\.",
     "Retrieving Code Signing certificate from Media Version.",
     "dlsGetCodeSigningCertAndCA() reached the S/MIME parse - secure time was "
     "available (U2 answered: populated)"),
    (5, "dlt", rb"SMIME_read_CMS\(\)-> verification failed|"
                rb"No certificates found in Media Version !",
     "SMIME_read_CMS()-> verification failed",
     "the MediaVersion.ini is not a readable S/MIME/CMS message, or carries "
     "no certificate"),
    (6, "dlt", rb"Number of certificates found in Media Version: ",
     "Number of certificates found in Media Version:",
     "CMS carries signer certs; the official layout has exactly 1"),
    (7, "dlt", rb"Could NOT validate Common Name for CS! Retrieved CN: |"
                rb"CN \(expected:[^)]*\) validation status=0",
     "Could NOT validate Common Name for CS! Retrieved CN:",
     "pre-CMS reject (§4.2): the signer CN is not 'Continental / NAC / ...'"),
    (8, "dlt", rb"rootCA found: ",
     "rootCA found:",
     "the on-target PSA RootCA path from /usr/lib/ssl/openssl.cnf was read "
     "(we print it: the anchor FILE is reported present; it is not proof the "
     "chain validates)"),
    (9, "dlt", rb"No \(more\) entries available! CS CA Certificate not found!",
     "No (more) entries available! CS CA Certificate not found!",
     "the package Certificates/ directory has no usable CS CA"),
    (10, "dlt", rb" CA Certificate for CS successfully found: ",
     "CA Certificate for CS successfully found:",
     "the package CS CA was accepted; the verifier is about to call "
     "CMS_verify"),
    (11, "dlt", rb"CMS_verify failed using flags \d+",
     "CMS_verify failed using flags",
     "F5: CMS_verify returned 0; the number names the stage - 8256 is "
     "MediaVersion.ini, 64/65 is an SWE item"),
    (12, "uart", rb"MediaHeader verification status = \d+",
     "MediaHeader verification status =",
     "the stock stage verdict (0 = media header not verified)"),
    (13, "dlt", rb"Checksum for HashList\.ini does not match:|"
                 rb"Hash List file not found:",
     "Checksum for HashList.ini does not match:",
     "post-CMS hash stage: only reachable after a CMS pass"),
    (14, "dlt", rb"Media Header successfully validated!",
     "Media Header successfully validated!",
     "THE only true positive P2(a) marker: the stock verifier accepted this "
     "package"),
    (15, "uart", rb"MediaHeader processing status = (\d+)",
     "MediaHeader processing status =",
     "end of media processing; 1 = success (printed unconditionally)"),
]

# The complements §6.3 says a witness must also grep, because their ABSENCE is
# part of the claim.
COMPLEMENTS = [
    (rb"rootCA found: ", "rootCA found"),
    (rb"Media Header successfully validated!", "Media Header successfully validated!"),
    (rb"MediaHeader verification status = 1", "MediaHeader verification status = 1"),
]

# Branch -> verdict wording. Keyed by the FIRST ladder row present.
VERDICTS = {
    1: ("no-claim", "layout",
        "The package tree did not sit where the stock code looks. This is a "
        "harness/mount bug, not a verifier verdict: fix the mount and rerun "
        "before reading anything into it."),
    2: ("no-claim", "secinit",
        "secInit()-class failure. On the SwlProdValidateMedia helper this can "
        "only come from a different entry point, so treat it as a harness "
        "finding, not a package verdict."),
    3: ("answered", "U2-secure-time-unset",
        "U2 answered: ERG_OVIP_SECURE_DATE_AND_TIME is NOT readable in the "
        "lane, so the verifier short-circuits at F3 (return -1) before any "
        "CMS. P2(b) wording must say 'rejected before signature processing "
        "because the secure clock is unset', NOT 'invalid certificate'. U7 "
        "stays open for the CMS question; the next run must seed the key "
        "through the stock PCL path and repeat."),
    4: ("answered", "U2-secure-time-ok-row4-first",
        "U2 answered: secure time WAS available (the code got past F3). Row 4 "
        "is the first ladder entry, which means the run's DLT detail stopped "
        "after it OR the next rows produced no line. Check the stock block for "
        "rows 5-11 before concluding."),
    5: ("answered", "s-mime-parse",
        "MediaVersion.ini did not parse as S/MIME/CMS (or carries no cert). "
        "The official file IS multipart/signed, so this would contradict the "
        "static picture and must be re-checked before being claimed."),
    6: ("answered", "cert-count",
        "CMS parsed and certs were counted. Read the count: 1 is the official "
        "layout; a different number means a different package/content."),
    7: ("answered", "cn-reject",
        "Pre-CMS reject: the signer CN is not 'Continental / NAC / ...'. The "
        "official package's leaf IS 'Continental / NAC / 1' (static), so this "
        "first-marker means the CN check itself failed at runtime (e.g. the "
        "hardware-type branch did not pick the NAC needle)."),
    8: ("answered", "anchor-path-present",
        "rootCA found: fired, i.e. the anchor path from openssl.cnf was read. "
        "Read the value: it is the CONFIGURED path (/Data/mnt-wt/public/efs/"
        "SecurityFwkInstaller/ca/psaRootCACert.pem). If the file does not "
        "exist in the image the store gets no PSA anchor, and the next rows "
        "decide whether the run still reached CMS_verify."),
    9: ("answered", "no-cs-ca",
        "The package's Certificates/ has no usable CS CA. The official tree "
        "ships PSA-OVIP-CS-G1.crt, so this means the certificates path or its "
        "contents were wrong at runtime - check the mount/list before a "
        "package claim."),
    10: ("answered", "cs-ca-accepted",
        "The CS CA was accepted and CMS_verify was about to run. If no "
        "CMS_verify line follows in the stock block, the block was truncated - "
        "do not read that as success."),
    11: ("answered", "F5-cms-verify",
        "F5: CMS_verify returned 0. Read the flags number and the OpenSSL "
        "stack right below it: 8256 = MediaVersion.ini; the stack text "
        "distinguishes chain failure (U1: no PSA anchor) from content/digest "
        "failure (U3: the official content does not match its detached "
        "digest). This is the expected official-package outcome and is the "
        "P2(b) verdict."),
    12: ("answered", "stage-verdict-0",
        "The stock stage verdict says 0 and no CMS_verify line was captured: "
        "the header was not verified, but the failing branch is not visible in "
        "this log. Rerun with the DLT detail visible before claiming a "
        "branch."),
    13: ("answered", "hashlist",
        "Post-CMS hash mismatch: the CMS step passed and HashList.ini did not "
        "match its checksum. With the official package this is NOT expected "
        "(its signature is invalid), so verify the package before claiming."),
    14: ("answered", "P2a-validated",
        "The stock verifier ACCEPTED the package ('Media Header successfully "
        "validated!'). This is the only marker that supports a P2(a) claim. "
        "If it fires on the untouched official tree, the static conclusion "
        "(no rootfs-sd anchor, invalid detached signature) is wrong and the "
        "evidence must be re-derived before anything is said publicly."),
    15: ("answered", "processing-status",
        "Only the end-of-processing line with value 1 was found. That is the "
        "stock success value, but the media-header verdict (row 12) and the "
        "success line (row 14) are missing - the log was most likely cut. "
        "Treat as no-claim until the full block is present."),
}


def _classify_text(console_text: str):
    data = console_text.encode("utf-8", "replace")

    # ---- split the stock block (if the helper's held stdout was used) -------
    stock_block = None
    build_end = None
    for m in BUILD_END_RE.finditer(data):
        build_end = m
        stock_block = data[m.end():m.end() + 65536]
    if build_end is not None:
        # The helper prints `file=<...>` on the BUILD_END line; the stock text
        # follows it. Everything after the block is helper text again.
        # A stock block ends at the next direct helper line.
        nxt = HELPER_DIRECT.search(stock_block)
        if nxt is not None:
            stock_block = stock_block[:nxt.start()]
    scope = stock_block if stock_block is not None else data
    scope_text = scope.decode("utf-8", "replace")

    # ---- helper markers ----------------------------------------------------
    helper = {}
    for key in ("LOAD", "FILE", "DLT", "DLOPEN", "DLSYM", "CALL", "EXIT"):
        hits = re.findall(rf"^NAC_SWL_HELPER_{key} (.*)$", console_text, re.M)
        helper[key] = hits
    dlt_line = helper["DLT"][-1] if helper["DLT"] else ""
    dlt_open = "state=opened" in dlt_line
    dlt_refused = dlt_line.startswith("state=not-open") or "state=skipped" in dlt_line

    media = None
    for line in helper["LOAD"]:
        m = re.search(r"media=(\S+)", line)
        if m:
            media = m.group(1)
    version_path = None
    for line in helper["FILE"]:
        m = re.search(r"path=(\S+)", line)
        if m:
            version_path = m.group(1)
    file_state = None
    for line in helper["FILE"]:
        m = re.search(r"video=(\S+)", line)
        if m:
            file_state = m.group(1)
    rc_values = []
    for line in helper["CALL"]:
        m = re.search(r"rc=(\d+)", line)
        if m:
            rc_values.append(int(m.group(1)))

    # ---- ladder ------------------------------------------------------------
    positions = []
    found = []
    for row, kind, pattern, label, meaning in LADDER:
        m = re.search(pattern, scope)
        if m is None:
            continue
        line_start = scope.rfind(b"\n", 0, m.start()) + 1
        line_end = scope.find(b"\n", m.start())
        if line_end < 0:
            line_end = len(scope)
        raw = scope[line_start:line_end].decode("utf-8", "replace")
        positions.append((m.start(), row))
        found.append({
            "row": row,
            "marker": label,
            "kind": kind,
            "offset": m.start(),
            "line": raw.strip(),
        })
    positions.sort()
    order = [row for _, row in positions]
    # first_marker = the EARLIEST position in the log (what a top-down read of
    # one console actually sees); the ladder order is reported alongside it so
    # an interleaved log (rows printed out of §6.3 order) is visible, not hidden.
    first_by_pos = sorted(found, key=lambda f: f["offset"])[0] if found else None
    first = (sorted(found, key=lambda f: f["row"])[0] if found else None)
    if found:
        offsets = [f["offset"] for f in found]
        out_of_order = offsets != sorted(offsets)

    complements = []
    for pattern, label in COMPLEMENTS:
        complements.append({"marker": label,
                            "present": re.search(pattern, scope) is not None})

    # ---- classification ----------------------------------------------------
    if first is None:
        # no ladder row at all
        if file_state == "not-readable":
            verdict = ("harness", "media-file-missing",
                       "The helper could not read the MediaVersion.ini path it "
                       "was given, so the verifier was never pointed at a real "
                       "tree. Mount/harness failure, no package verdict.")
        elif dlt_refused and stock_block is None:
            verdict = ("inconclusive", "no-stock-text",
                       "No stock text and no DLT connection: the verifier's "
                       "one-line verdicts (pExt:) go to stdout, so an empty "
                       "stock block means the call produced nothing at all - "
                       "check the helper's CALL rc before reading anything "
                       "into it.")
        elif rc_values:
            verdict = ("inconclusive", "call-made-no-marker",
                       "The call was made (rc=%s) but no ladder marker "
                       "appeared. The DLT detail lines are invisible in this "
                       "process, so absence of rows 1-11 is NOT evidence of "
                       "absence. Decide on the stock block (rows 12/15) and on "
                       "the complements before making any claim."
                       % ",".join(str(v) for v in rc_values))
        else:
            verdict = ("no-run", "no-helper-markers",
                       "No helper markers and no ladder markers: the helper "
                       "did not run in this log.")
    else:
        row = first_by_pos["row"]
        verdict = VERDICTS.get(row, ("answered", "row%d" % row, ""))
        # A row found only through the uart family (12, 15) with the preceding
        # dlt rows invisible is a weak first-marker: say so.
        if row in (12, 15) and not out_of_order:
            verdict = (verdict[0], verdict[1],
                       verdict[2] + " (The detailed DLT rows are invisible in "
                       "this process, so this stdout line is the strongest "
                       "direct evidence available.)")

    return {
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
        "media_path": media,
        "media_version_path": version_path,
        "media_version_readable": file_state,
        "helper": helper,
        "helper_call_rc": rc_values,
        "helper_dlt": dlt_line or None,
        "dlt_detail_visible": dlt_open,
        "stock_block_delimited": stock_block is not None,
        "first_marker": first_by_pos,
        "first_marker_by_ladder_order": first,
        "ladder_hits": found,
        "ladder_order": order,
        "ladder_out_of_order": out_of_order if found else False,
        "complements": complements,
        "verdict": {"class": verdict[0], "id": verdict[1], "text": verdict[2]},
    }


def readout(console_path, media=None):
    text = Path(console_path).read_text(errors="replace")
    if media and not re.search(r"^NAC_SWL_HELPER_LOAD", text, re.M):
        # A bare log (no helper): classify it as a stock-only text.
        pass
    return _classify_text(text)


def accept_line(result):
    """The one line the lead should read first."""
    if result["first_marker"] is None:
        return ("ACCEPT none class=%s first-marker=absent"
                % result["verdict"]["class"])
    return ("ACCEPT row=%d marker=%r class=%s id=%s"
            % (result["first_marker"]["row"], result["first_marker"]["marker"],
               result["verdict"]["class"], result["verdict"]["id"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("console", help="console.log (or any captured log) to classify")
    ap.add_argument("--json", help="write the machine-readable result here")
    ap.add_argument("--media", help="expected media path (recorded only)")
    ap.add_argument("--quiet", action="store_true", help="print only the accept line")
    args = ap.parse_args(argv)

    result = readout(args.console, args.media)
    if args.media:
        result["expected_media_path"] = args.media
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2) + "\n")

    if not args.quiet:
        print("SWL_READOUT console=%s" % args.console)
        print("SWL_READOUT media_path=%s" % (result["media_path"] or "?"))
        print("SWL_READOUT media_version_readable=%s"
              % (result["media_version_readable"] or "?"))
        print("SWL_READOUT helper_rc=%s dlt=%s"
              % (result["helper_call_rc"] or "[]",
                 "opened" if result["dlt_detail_visible"] else "not-open/unproven"))
        print("SWL_READOUT stock_block_delimited=%s"
              % result["stock_block_delimited"])
        print("SWL_READOUT ladder=" + (",".join(str(r) for r in result["ladder_order"])
                                       or "none"))
        if result["ladder_hits"]:
            for hit in result["ladder_hits"]:
                print("SWL_LADDER row=%02d kind=%s line=%s"
                      % (hit["row"], hit["kind"], hit["line"]))
        for comp in result["complements"]:
            print("SWL_COMPLEMENT %r present=%s"
                  % (comp["marker"], comp["present"]))
        print("SWL_VERDICT class=%s id=%s"
              % (result["verdict"]["class"], result["verdict"]["id"]))
        print("SWL_VERDICT_TEXT " + result["verdict"]["text"])
    print(accept_line(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
