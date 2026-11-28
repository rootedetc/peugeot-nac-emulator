# SWL verifier fixture-craft plan (T-VERIFY-1) — extends `notes/re/swl-verifier-recon.md`

**Session:** lane-re 2026-11-28 · **Scope:** static fixture craft only.
**Rule:** never modify shipped bytes; all fixtures are *our own crafted copies*
on a snapshot=on disk; `installable=false`; nothing here is on-car/flashable.

## Re-verified call sites (this build)

Artifact: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libsecuUtils.so`
(SHA-256 `952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485`,
stripped, ARM 32-bit).

- `ssw_PrintLastSSLError` @ **0x3776f354**, size **0x114** → ends exactly at
  **0x3776f468** (the recon's "worker" pin). Its tail is
  `add sp,#2064; add sp,#12; pop {r4-r11,pc}` followed by a DLT literal pool
  (`0001f4a8`, `00011970`, `000008c4`, `00011dbc`, `00009a94`).
- The next function starts at **0x3776f468** (local, stripped, ~0x117c B) and
  contains the shipped `CMS_verify` call at **0x3776f874**
  (`bl 0x3772ebb4 <CMS_verify@plt>`, `imm = #-0x40cc8`) — **re-verified
  against this build; both recon pins match exactly.**
- Other pinned symbols in this lib (dynsym, for cross-reference):
  `secInit` 0x3776d168, `secDeinit` 0x3776d30c, `secStoreSecItem` 0x3776d4b0,
  `secGetSecDataExpirationDateTime` 0x3776e960,
  `pkim_crlVerifyErrorCb` 0x37750cf8, `pkim_ctmVerifyCaCert` 0x37749e40,
  `pkim_ctmVerifyCertificate` 0x37746900, `secVerifySigAutoDetectIssuer`
  0x37775a5c, `secu_VerifyX509CertInChain` 0x3774a7d0, `ssw_readCfgFile`
  0x377705e4, `ssw_CreateUniqueFileName` 0x37770688, `secSignFile` 0x37770bf0.

## Fixture plan for T-VERIFY-1 (runtime half)

Driver: the stock lane guest; the verifier is driven through
`swl-manager` (`SHA-256 914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf`,
625 424 B) with the update tree exposed read-only to the guest
(`snapshot=on`, no writes to `MediaVersion.ini` / `HashList.ini` shipped
bytes).

### Fixture A — benign oracle (official package, value-only view)

- **Files:** `MediaHeader/MediaVersion.ini` (S/MIME multipart/signed,
  `micalg=sha1`, boundary `----8212EAF7EA49C9AE393CA672E4932A94`),
  `HashList.ini`, `Certificates/PSA-OVIP-CS-G1.crt`,
  `Certificates/PSA-OVIP-G1.crl`, `Firmware/`.
- **Craft:** none — serve the official tree as-is (read-only).
- **Fields to observe:** `MediaVersion=001315031692686757`,
  `MediaCreationDate=20260127153530`, `Description=44.07.33.32_NAC-r0`,
  `HashListChecksum=4215b23fa1a94f373fa9b0e8b111d57478f72b757fff1f463f8037e1404a4b4b`.
- **Expected console oracle:** `CMS_verify` **passes**
  (no `CMS_verify failed using flags <N>` line; no
  `Invalid signature TOC entry length`; no `HashList file not available!`).
  The known benign-failure variant (official CloudFront package with a broken
  cert chain) prints `Version not compatible with hardware` **instead** —
  record `N = 0` failed CMS lines for that oracle.
- **Pass criterion:** verifier reaches the hash-list walk; no error strings.

### Fixture B — value-only MediaVersion edit (clean CMS-vs-HashList split)

- **Craft:** copy the official tree, change **only the value** of one INI key
  (e.g. `Description=44.07.33.32_NAC-r0-x`), keep the S/MIME block byte-identical.
- **Expected oracle (split):**
  1. PKCS#7/CMS stage fails first — console prints
     `CMS_verify failed using flags <N>` (the flags value `N` is the
     observation target; expected `N ≠ 0`, record it),
  2. `HashList.ini` is never consulted — expect
     `HashList file not available!` **absent** (the run stops at CMS).
- **Pass criterion:** exactly one CMS-stage error line, no hash-list lines.

### Fixture C — TOC/section corruption (negative control)

- **Craft:** copy the official tree, corrupt one `HashList.ini` entry length
  field only (value-only edit of our own copy).
- **Expected oracle:** `Err @ Invalid signature TOC entry length` or
  `Err @ Try to get signature from invalid section` (from `getNextSignature`),
  i.e. failure *after* CMS, before/at the hash walk.
- **Pass criterion:** TOC-stage error string, no CMS error string — the
  complement of Fixture B.

## Console oracle summary (CMS_verify flags)

| fixture | CMS stage | expected line |
|---|---|---|
| A benign | pass | *(no error line)* |
| B value-only INI edit | **fail** | `CMS_verify failed using flags <N>` |
| C TOC/length corrupt | pass CMS, fail TOC | `Err @ Invalid signature TOC entry length` / `Err @ Try to get signature from invalid section` |
| D missing HashList | fail late | `HashList file not available!` / `Warning @ HashList file not available!` |

`N` (the flag set printed by `CMS_verify failed using flags`) is the only
unverified constant — it must be captured from the console during the runtime
half; this static pass cannot produce it (no runtime observation in this
session).

## swl-manager / libsecuUtils call-site summary

- `swl-manager` drives the walk: `SwlProdGetMediaVersion` →
  `productMediaVersion` → `dlpUpdateInstalledMediaVersions` →
  `dlsLoadHashListDict` (strings pinned in
  `notes/re/swl-verifier-recon.md`).
- `libsecuUtils.so` does the crypto: `CMS_verify` (the single `CMS_verify@plt`
  site at 0x3776f874 in the stripped worker), `X509_STORE_set_flags`
  (0x3776f7c8/#4 and 0x3776f7d4/#8 — the two flag stores), `BIO_new_file`
  (0x3776f824), `BIO_free` (0x3776f80c), `dlt_user_log_write_*`
  (0x3776f400–0x3776f440) inside `ssw_PrintLastSSLError`.

## Safety/consistency

- All fixtures are crafted from **copies**; the extracted rootfs tree and the
  official package remain untouched (checked by SHA-256 before/after).
- `vehicle_tested=false`, `installable=false` — unchanged by this plan.
- Snapshot=on for any guest-facing drive; no shipped byte is ever written.
