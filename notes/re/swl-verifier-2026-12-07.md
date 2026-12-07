# SWL update verifier — consolidated static picture (P2), 2026-12-07

**Lane:** `zeron/fleet-re-swl` · worktree `b7cbce/fleet-re-swl`
**Pass:** OFFLINE. No QEMU, no gate slot, no guest, no build, no package crafting.
**Status of this document:** consolidates and *supersedes the disputed points* of
`notes/re/swl-verifier-recon.md` (2026-11-27), `notes/re/swl-verifier-fixtures.md`
(2026-11-28), `notes/re/swl-verifier-2026-12-06.md` (branch
`zeron/orch-re-swl`, `962ce9ad`) and `notes/re/swl-cert-chain-2026-12-06.md`
(branch `zeron/orch-re-swl-certchain`, `c612aa6f`). Those files are **not**
edited here; where they disagree, §1 states which claim survives and why.

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing below is a runtime observation. Every
address is an ELF virtual address in a SHA-256-pinned artifact; every SHA-256
was re-computed in this pass (see §9).

**One-line verdict for the runtime package:** the stock SWL update verifier is a
**single `CMS_verify` call** whose flags are **`0x2040`** for
`MediaVersion.ini` and **`0x40`/`0x41`** for SWEs; it trusts a **transient
per-package store** (package CS-CA + on-target PSA RootCA + CRLs); and the
**PSA RootCA certificate does not exist in the emulator SD image** (proven,
§4.3), so the official package cannot reach a CMS pass in the stock lane even
if its signature were intact.

---

## 1. Corrections to the prior notes (read this first)

| # | Claim | Prior note | **This note (verified)** | How verified |
|---|---|---|---|---|
| C1 | Meaning of the `0x40` bit OR'd into `CMS_verify` flags | `swl-cert-chain-2026-12-06.md` §0/§4.3 says **`0x40` = `CMS_NOVERIFY`** | **wrong — `0x40` is `CMS_DETACHED`**. In OpenSSL, `CMS_NOVERIFY` = **`0x20`**. | Host `openssl/cms.h`: `CMS_NO_SIGNER_CERT_VERIFY 0x20`, `CMS_NOVERIFY 0x20`, `CMS_DETACHED 0x40`, `CMS_NOCRL 0x2000`. The shipped `libcrypto.so.1.0.0` is OpenSSL **1.0.2k** (`strings`), where these values are identical. |
| C2 | So does the verifier skip the signer chain? | cert-chain note implies yes | **No.** With `CMS_DETACHED` (not `NOVERIFY`), `CMS_verify` **does** build and check the signer chain against the store. The chain check is done *inside* `CMS_verify`, plus the app's own post-checks. | C1 + §2.3 store contents (the transient store is populated *before* the call, so a chain check is meaningful). |
| C3 | Effective flags for `MediaVersion.ini` | both notes agree on the value, disagree on names | **`8256` = `0x2040` = `CMS_NOCRL | CMS_DETACHED`** — value confirmed, name now correct. | `mov r14,#0x2000` @ `0x12490`, `str r14,[r13,#8]` @ `0x124a8`; OR `#0x40` @ `0x3776f854`. |
| C4 | "Fixture A (benign oracle) may not exist" | verifier-2026-12-06 §5.4: content digest mismatch | **confirmed independently**, and additionally shown **not** to be a re-pack artifact (the file is byte-identical to the copy inside the official tar, whose sha256 is the published one). Signed digest matches **no** trim/canonicalisation of the content part. | §5, reproduced in `evidence/re-swl-verify-2026-12-07/host-checks.txt`. |
| C5 | Does the SD image carry the PSA RootCA? (U1) | open in both notes | **closed: NO.** The only occurrence of `Vehicle Certification Authority` in `rootfs-sd.img` is the code's CRL-CN compare string; the only 3 real PEM certificates in the image are the **TomTom/GenKit** ones. | §4.3. |
| C6 | Package container format (`.itz`) | absent from all prior notes | **new:** the shipped `swl-manager` carries the `.itz` section/TOC grammar as `SectionTOCHeader::required` / `SectionHeader::required` static tables; decoded in §3. | §3. |
| C7 | Can D-Bus activation start `swl-manager`? (U4) | open | **closed: NO.** `com.contiautomotive.SwLoading.service` has `Exec=/bin/false`; only systemd's `swl-manager.service` can start it. | §6.1. |

The `notes/re/swl-verifier-fixtures.md` fixture matrix is **re-based** in §7:
its "Fixture A = official tree, expect CMS pass" row is **not achievable** in the
stock emulator lane for two independent reasons (§4.3 no anchor, §5 no valid
detached digest). Fixtures B/C/D survive with sharpened expected markers.

---

## 2. Verifier call sites (the whole crypto surface)

### 2.1 The single `CMS_verify` site

Artifact: `/usr/lib/libsecuUtils.so`, 427 340 B, sha256
`952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485`
(ARM32 EABI5, stripped; first `PT_LOAD` at vaddr `0x37720000`, so
file offset = vaddr − `0x37720000`).

| item | value |
|---|---|
| PLT stub | `0x3772ebb4` (`CMS_verify@plt`; from `nm -D -u`: `U CMS_verify`) |
| **only** call instruction in the library | `bl 0x3772ebb4` at **`0x3776f874`** |
| containing function | local (stripped), entry **`0x3776f468`**, ends `0x37770460` (size `0xFF8`) |
| flags construction | `0x3776f850 ldr r14,[r4,#0x20]` → `0x3776f854 orr r11,r14,#0x40` → `0x3776f858 str r11,[r4,#0x20]` → `0x3776f85c mov r14,r11` → `0x3776f870 str r14,[r13,#4]` |
| **effective flags** | **`caller_flags | 0x40`**, i.e. `CMS_DETACHED` is **always** forced |
| OpenSSL call shape | `CMS_verify(cms=r9, certs=0 /*r1,NULL @0x3776f86c*/, store=[r4+0x10] /*r2 @0x3776f860*/, dcont=r3, out=r7 /*[sp] @0x3776f868*/, flags /*[sp+4] @0x3776f870*/)` |
| return test | `0x3776f878 cmp r0,#0`; `0x3776f87c bne` → on **fail** falls into `ssw_PrintLastSSLError` |

Verified by direct disassembly (`tools/armdis.py`, §9) and by a
`bl`-target scan of every executable segment that returns **exactly one**
caller of `0x3772ebb4` and **exactly two** callers of `0x3776f468`.

### 2.2 The two callers of the worker (both exported wrappers)

| wrapper | entry | call to `0x3776f468` | flag source |
|---|---|---|---|
| `secVerifySignature` | `0x377757b0` | `bl` @ **`0x377759a8`** (after `ssw_prepareIntermCa` @ `0x37775994`) | 7th argument (stack `[sp+8]` at the wrapper's own frame) |
| `secVerifySigAutoDetectIssuer` | `0x37775a5c` | `bl` @ **`0x37775c5c`** | 5th argument |

`secVerifySignature` takes 7 arguments: 4 in `r0..r3` (`str r3,[r13,#28]` @
`0x377757e0`, `str r0,#16`, `str r2,#20`, `str r1,#24`) and 3 on the stack
(`ldr r9,[r13,#2168]` @ `0x377757c8`, `ldr r8,[r13,#2172]` @ `0x377757d0`,
`ldr r7,[r13,#2176]` @ `0x377757d8` → `[r13,#36]/[#40]/[#48]`). The 7th
(`[r13,#48]`, i.e. the third stack argument) is the flag word.

### 2.3 Every caller of the wrappers, with the flags actually passed

`libswlprodext.so` — 142 568 B, sha256
`545d757483780036733fd57de4a5dbddcb80fcad5ce61e280b7cf050574a5bd5`
(vaddr == file offset).

| function (exported) | entry | wrapper call site | flag value stored | **effective `CMS_verify` flags** |
|---|---|---|---|---|
| `SwlProdValidateMedia` | `0x11a9c` | `secVerifySignature` @ **`0x124b8`** | `mov r14,#0x2000` @ `0x12490`; `str r14,[r13,#8]` @ `0x124a8` | **`0x2040` = 8256** (`CMS_NOCRL|CMS_DETACHED`) |
| `dlsVerifyDecrypt` | `0x19bfc` | `secVerifySignature` @ **`0x19e80`** | `mov r14,#0` @ `0x19e64`; `str r14,[r13,#8]` @ `0x19e70` | **`0x40` = 64** |
| `dlsVerifyDecrypt` (retry) | — | `secVerifySignature` @ **`0x19ec8`** | `mov r5,#1` @ `0x19eb4`; `str r5,[r13,#8]` @ `0x19ebc` | **`0x41` = 65** (`CMS_TEXT` retry) |
| `dlsDecryptVerify` | `0x1a45c` | `secVerifySignature` @ **`0x1ab60`** | (0 flag) | **`0x40` = 64** |
| `dlsDecryptVerify` (retry) | — | `secVerifySignature` @ **`0x1aba8`** | (1 flag, `str r10,[r13,#8]` @ `0x1ab9c`) | **`0x41` = 65** |
| CarEasyApps `cea::COvipSignSecurity::verify` (out of the firmware path) | — | `secVerifySigAutoDetectIssuer@plt` @ `0x4480` | `mov r12,#0` @ `0x445c`, `str r12,[sp]` @ `0x4478` | **`0x40`** |

**Consequence for a witness:** the console/DLT line
`CMS_verify failed using flags <N>` prints the **effective** value (it is the
same `[r4+0x20]` word), so `N = 8256` is the only value the *media-header* stage
can ever print. A capture showing `8256` proves the failure was
`MediaVersion.ini`; `64`/`65` prove it was an SWE item.

`swl-manager` — 625 424 B, sha256
`914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf`
— imports `SwlProd*` and calls `SwlProdValidateMedia`; it contains **no**
`CMS_verify` import, so it cannot verify anything itself.

### 2.4 Trust store assembly (why `CMS_DETACHED` chain checking is meaningful)

`ssw_prepareIntermCa` = local function ending at `0x377724fc`; called by
`secVerifySignature` @ `0x37775994` immediately before the worker. It builds the
`X509_STORE` that lands at `[ctx+0x10]`:

| step | evidence |
|---|---|
| signer certs from the message (`CMS_get1_certs`) | imported `CMS_get1_certs` |
| per-issuer CRLs added (`pkim_crlGetCrlPathForIssuer`, `pkim_crlAddCrlToStore`) | imported, see §8 |
| **package CS-CA → trusted** (`pkim_caGetX509FromFile` + `X509_STORE_add_cert`) | `X509_STORE_add_cert` imported (`U`) |
| **on-target PSA RootCA → trusted** (same pair, different path) | string `RootCA: X509_STORE_add_cert()-> NULL` @ vaddr `0x3778242c` |
| CRLs added as X509 CRLs (`X509_STORE_add_crl`) | imported |

Store flags set right after: `X509_STORE_set_flags(store,4)` @ **`0x3776f7c8`**
(`CRL_CHECK`) and `X509_STORE_set_flags(store,8)` @ **`0x3776f7d4`**
(`CRL_CHECK_ALL`); verify callback `pkim_crlVerifyErrorCb`
(`0x37750cf8`) installed @ **`0x3776f7bc`**; param time (secure time) @
`0x3776f7a0` via `X509_STORE_set1_param` @ `0x3776f7ac`.

### 2.5 §2.4 anchor paths (config, not code)

`/usr/lib/ssl/openssl.cnf`, sha256
`395642be9a4fd2ae4a41d85c0af72e89cf2ee4e531aec172bf9a5ccd8c45102c`:

```ini
dir      = /Data/mnt-wt/public/efs
[ ca ]
cafile   = $dir/SecurityFwkInstaller/ca/psaRootCACert.pem   # PSA RootCA (anchor)
csca     = $dir/SecurityFwkInstaller/ca/psaCS_CA.pem        # CS CA (generic path)
icca     = $dir/SecurityFwkInstaller/ca/psaIC_CA.pem
ecca     = $dir/SecurityFwkInstaller/ca/psaEC_CA.pem
crl_dir  = $dir/crl
cea_crl  = $dir/cea_crl
root_crl = $cea_crl/rootCrl.crl    (+ icCaCrl / ecCaCrl / csCaCrl .crl)
[ oip_device ]
cert        = $dir/certs/ovip_cert.pem
private_key = $dir/SecurityFwkInstaller/keys/ovip_rsa_2048.key
```

Read by `sfi_ReadCnfValue`/`ssw_readCfgFile` (`0x377705e4`) in
`libsecuUtils.so` and by `dlsGetParamsFromOpenSSLConfig` (`0x16c8c`) in
`libswlprodext.so`. The verifier never falls back to an OpenSSL *system* store:
`/usr/lib/ssl/certs` and `/usr/lib/ssl/private` are empty in the shipped tree.

---

## 3. Package container format (`.itz`) — the section/TOC grammar

This is the part the container on the USB stick is built from. Two C++ static
tables live in `swl-manager`'s `.rodata` (they are the `required` members of the
header classes, exported as `R` because they are `const`):

| symbol | vaddr | bytes |
|---|---|---|
| `_ZN16SectionTOCHeader8requiredE` | `0x8ba10` | `56 55 55 55 00 01 01 03 01 00 00 00` ×4 |
| `_ZN13SectionHeader8requiredE` | `0x8ba40` | `55 55 55 55 00 00 01 03 01 00 00 00` ×4 |

Decoded as one record of 12 bytes, little-endian magic + 4 BE-ish field bytes +
1 byte:

| record | magic (LE u32) | bytes[4..7] | bytes[8..11] |
|---|---|---|---|
| SectionHeader #1 | `0x55555555` | `00 00 01 03` | `01 00 00 00` |
| SectionHeader #2 | `0x55555655` | `00 00 02 03` | `01 00 00 00` |
| SectionHeader #3 | `0x55555955` | `00 00 03 03` | `01 00 00 00` |
| SectionHeader #4 | `0x555a5555` | `00 00 04 03` | `01 00 00 00` |
| SectionTOCHeader #1 | `0x56555555` | `00 01 01 03` | `01 00 00 00` |
| SectionTOCHeader #2 | `0x56555655` | `00 01 02 03` | `01 00 00 00` |
| SectionTOCHeader #3 | `0x56555955` | `00 01 03 03` | `01 00 00 00` |
| SectionTOCHeader #4 | `0x565a5555` | `00 01 04 03` | `01 00 00 00` |

**Reading:** `UUUU` = `0x55555555` is the shared 4-byte section/TOC magic; the
1-byte at offset `1` distinguishes **section header (`0x00`)** from **TOC
header (`0x01`)**; the byte at offset `3` is a **version = `3`**; the last word
is a **required-flag = 1** for all four section types (1..4). So the format is
magic `55 55 55 55`, kind, id 1..4, version 3 — and four section kinds exist.

The parser's full error vocabulary (exact strings, all in `swl-manager`) is the
witness set for a malformed container:

```
: Err @ Invalid section header id 
: Err @ Invalid section header 
: Err @ Fragment too short to obtain section header
: Err @ Invalid pointer to section header
: Err @ Fragment header id 
: Err @ Invalid fragment TOC offset/length available 
: Err @ Fragment TOC structure not supported 
: Err @ Invalid fragment TOC header 
: Err @ Fragment too short to obtain fragment TOC header or invalid start 
: Err @ Buffer too small to store fragment TOC entry
: Err @ Buffer too small to store fragment header
: Err @ Invalid signature TOC entry length        <- signature section
: Err @ Try to get signature from invalid section  <- getNextSignature()
: Err @ Invalid script TOC entry length
: Err @ Try to get script from invalid section
: Err @ Invalid section pointer or section 
: Err @ Invalid section ID 
: Err @ Call of getNextSignature() with unparsed fragment
FragmentTOC:: / FragmentTOCHeader:: / SectionTOC:: / SectionTOCHeader:: / FragmentHeader::
Valid fragment header found
```

Other container-level names present: `FragmentInfo`, `FragmentData`,
`Fragment` (`_ZTV*`), `dliGetImageHeaderFromBuffer`, `dlfhValidateFragmentHeader`,
`dlfhValidateFragment`, `ssw_Tar_UncompressArchive`
(`libswl-tar-installer.so.0.0.0`, sha256
`d92c424b74aff7a42215bd4543f60e4613a20384fafece9a8f3e4f531acc303f`, 14 748 B),
`OrderingScript`, `dlsPreprocessOrderingScript`, `dlsRunShellScript`.

**Honest limit:** the *byte offsets inside* each section header (where the
offset/length fields sit) are **not** proven here — only the magic/kind/version
and the required flags, plus the parser's error vocabulary. To get the field
layout you must either trace `SectionTOCHeader`/`SectionHeader` ctor/index math
or feed the stock parser a crafted container at runtime. Recorded as **U6**.

**Where the verifier is *not* used:** the media-tree path validated by
`SwlProdValidateMedia` consumes an **unpacked directory**
(`<mediaPath>/MediaHeader/MediaVersion.ini`, `<mediaPath>/Certificates/`,
`<mediaPath>/HashList.ini`) — proven by the `snprintf("%s/%s", mediaPath,
"Certificates/")` at **`0x11b74`** and `… "MediaHeader/MediaVersion.ini"` at
**`0x11cec`**. The `.itz` section/TOC path is the *inner* firmware/SWE
container carried inside that tree, handled by different code. For the P2
runtime package the directory layout is what matters.

---

## 4. Certificate chain and trust anchor (what the verifier expects)

### 4.1 The pinned 3-cert chain

```
Root  CN=PSA Peugeot Citroen - Vehicle Certification Authority - G1
      /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem   <- NOT IN IMAGE (§4.3)
        └── CS CA  CN=PSA - OVIP - Code signing - G1      (CA:TRUE, pathlen:0, RSA-4096)
              shipped in the package: Certificates/PSA-OVIP-CS-G1.crt
                └── Leaf  CN=Continental / NAC / 1         (EKU e-mailProtection+codeSigning, RSA-2048)
                      embedded in MediaVersion.ini (exactly 1 cert)
```

Package files (re-hashed this pass):

| file | bytes | sha256 |
|---|---|---|
| `Certificates/PSA-OVIP-CS-G1.crt` | 2829 | `271533746a08362401794474fe8e5ba4d77f47d5581e2b0b3e7031d77960cbfe` |
| `Certificates/PSA-OVIP-CS-G1.crl` | 860 | `330823b2abde8e5b1e7572414fa886d39c7a2701c7bbe0780038294dcb5bc178` |
| `Certificates/PSA-OVIP-G1.crl` | 889 | `3346a1e2c0bb1f6ef4319722cb288642e23b4bcd875645c2cfc1dbc108af12b5` |
| `MediaHeader/MediaVersion.ini` | 4524 | `ad322b19b5ab5f479e6db3f41c41f29c2007f0cccfb5fae8d0013e808f0e1317` |
| `HashList.ini` | 10628 | `4215b23fa1a94f373fa9b0e8b111d57478f72b757fff1f463f8037e1404a4b4b` (== signed `HashListChecksum`) |

### 4.2 The two leaf-CN checks

`libswlprodext.so` `dlsGetCodeSigningCertAndCA` (`0x173c4`) hard-checks the
signer subject CN against `"Continental / NAC / "` (string @ `0x20720`;
`"Continental / RCC / "` @ `0x20734`), then validates the CA CN with
`pki_ValidateCommonName` (`libPkiHelper.so`, `0x364014ac`) before
`pkim_ctmVerifyCertificate` (**`0x17b94`** in `libswlprodext.so`).

**Consequence for crafted variants:** any package whose CMS signer CN does not
start with `Continental / NAC /` is rejected **before** `CMS_verify` ever runs.
A "replace the leaf" variant therefore predicts the pre-CMS marker set, not the
CMS marker set.

### 4.3 U1 **closed** — the PSA RootCA is not in the emulator image

`emulator/images/rootfs-sd.img`, 1 073 741 824 B, sha256
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.

| probe | result |
|---|---|
| occurrences of `Vehicle Certification Authority` | **1**, at file offset `0x1760e02a`, inside a code string run: `… Does not match crl CN : … PSA Peugeot Citroen - Vehicle Certification Authority \0 … Failed to read file !` |
| occurrences of `psaRootCACert` | 4 — **all** inside the `openssl.cnf` text block at `0x19431209` (the config, not a cert) |
| `-----BEGIN CERTIFICATE-----` markers | 6 — 3 are empty format strings in code (`0x496d854`, `0x496d8e0`, `0xdef6e3c`); **3 are real certs**, at `0x28e98000`, `0x28e98877`, `0x28e9f000` |
| identity of those 3 real certs | **TomTom / GenKit**, not PSA: subjects `TomTom DEA Certificate Signing Root CA G1`, `TomTom DEA Digital-Signature-Certificate Signing CA G1`, `TomTom DEA Content Signing G1`; DER sizes 1559 / 1607 / 1576 B = exactly the 3 certs in `/etc/navkit/ca_bundle_package-prod-pub-dea.pem` + `/etc/navkit/package-prod-pub-dea.pem` |
| any PSA/OVIP cert in the image | **none** |

`unpacked/rootfs-nand/ubifs-root/Data/mnt-wt/public/efs/` is an **empty
directory** in the shipped tree, and the partition is an **ecryptfs** mount
(`Data-mnt\x2dwt-public-efs.mount`, key from `keyprovider.service`) whose
contents are provisioned on the unit, not in the OTA image or the emulator SD.

**Therefore, in the stock emulator lane, on the untouched official package:**
the transient store gets no PSA anchor ⇒ the chain cannot validate ⇒ the media
header stage cannot return 1, *independent of* the signature defect in §5. This
is one of the two reasons P2 case (a) ("valid official package") is **not
reachable** without either (i) supplying a RootCA our own crafted test tree
accepts, or (ii) an app-side bypass we do not claim exists.

**What this does NOT claim:** that the real unit's EFS lacks the anchor. The
real unit very probably has it; only the emulator image is proven empty. And
closing U1 does **not** prove the exact first failing branch — see §6.3 for
which of the possible branch markers to grep, in order.

---

## 5. State of the official package (P2 case b) — independently reproduced

The official `MediaVersion.ini` is an S/MIME `multipart/signed` message with a
**detached** PKCS#7 (`eContent ABSENT`), one signer, `sha256`, and
`micalg=sha1` in the MIME header (a signer-side inconsistency, but not the
cause). Its signed `messageDigest` is:

```
d3687899c18e66b88950d1c2a23908b73deacb0330fb8c8ee3ba1cd695d68235
```

The content part (between the two boundaries) hashes to **none** of these:

| transform | sha256 | match |
|---|---|---|
| raw part (incl. leading/trailing CRLF) | `e3a952b4…` | ✗ |
| strip leading CRLF | `4e111b18…` | ✗ |
| strip both CRLFs | `5be730d1…` | ✗ |
| LF-normalised, ± trailing LF | `2679c3e6…` / `6a91a82d…` | ✗ |
| comments (`;`) stripped, 3 joinings | `c9975605…` / `ace6b5d9…` / `1115b713…` | ✗ |
| every prefix/suffix trim of 0..7 bytes (72 combos) | — | ✗ |

Host OpenSSL 4.1.1 agrees: `openssl cms -verify -noverify -binary -inform SMIME`
→ `CMS_SignerInfo_verify_ex: verification failure` then
`CMS_verify: content verify error`.

**This is a signer-side defect, not a re-pack artifact:** the file on disk is
byte-identical to the copy inside
`PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar`
(6 312 212 480 B, sha256
`5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c`, re-hashed;
same file sha256 `ad322b19…` in both).

**Prediction (static, not observed):** if the shipped 1.0.2k parser reaches the
same content-verify step, the official package fails at **F5 with `N = 8256`**
plus an OpenSSL error stack whose last line is a content/digest failure — not a
chain failure. See **U3** in §6.3 for the residual 1.0.2-vs-4.1 divergence.

---

## 6. Failure branches, predictions, and what a witness should grep

### 6.1 Reachability of the verifier in the stock lane (U4 **closed**)

| fact | evidence |
|---|---|
| `swl-manager` is the only owner of `com.contiautomotive.SwLoading` | unit `BusName=com.contiautomotive.SwLoading`, `ExecStart=/usr/bin/swl-manager` |
| D-Bus activation **cannot** start it | `/usr/share/dbus-1/system-services/com.contiautomotive.SwLoading.service` → `SystemdService=swl-manager.service`, **`Exec=/bin/false`** |
| only systemd can start it | unit `WantedBy=unfocussed.target`, `OnFailure=recovery@%p:7.service` |
| nothing in the emulator tree starts it | `grep -rn "swl-manager\|SwLoading\|swlprodext" emulator-rt/ tools/` → only `tools/ghidra_decomp.sh` |
| media discovery is udev-based | imports `libudev.so.1`, `udev_monitor_new_from_netlink`, `udev_enumerate_add_match_subsystem`, … → a plain bind-mount/staging dir is **not** discovered |

So a runtime package that wants the **stock D-Bus surface** must both start the
daemon and make udev report a block device. A package that wants only the
**verifier** can call `SwlProdValidateMedia` directly (option A in §7).

### 6.2 Branch table (`ssw_SSLVerifyFile`, entry `0x3776f468`)

| # | condition | PC | return | exact marker (context/string) |
|---|---|---|---|---|
| F0 | cannot open `param[0]` | `0x3776f4bc` | `-15` | `BIO_new_file()-> NULL` + path |
| F1 | `SMIME_read_CMS` fails | `0x3776f4d0` | `-10` | `SMIME_read_CMS()-> verification failed` (vaddr `0x37781744`) |
| F2 | cannot open out temp | `0x3776f4e8` | `-15` | `BIO_new_file … OUT-> NULL` |
| **F3** | **secure time unavailable** | `0x3776f4fc`→`0x3776f504` | **`-1`** | **`Failed to read secure date and time`** (vaddr `0x377818a8`) / `Failed to read secure time from persistence key.` (`0x3777cf20`) |
| F4 | `X509_VERIFY_PARAM_new` fails | `0x3776f78c` | `-15` | `Can not allocate Param Verification memory` |
| **F5** | **`CMS_verify()==0`** | `0x3776f874`→`0x3776f87c` | `-13` typical | **`CMS_verify failed using flags `** (vaddr `0x37781800`) + **u32 = `8256`** ‖ `64` ‖ `65`, then `ssw_PrintLastSSLError(3)` dumps the OpenSSL stack, then `ssw_checkCertValidity` on the package CA: `Certificate time valid` / `revoked CA cert: …` |

Pre-CMS CA rejection happens **before** the worker (in
`dlsGetCodeSigningCertAndCA`), with its own markers (§6.3).

`SwlProdValidateMedia` returns exactly `1` on success (`cmp r0,#1` @ `0x11f5c`);
anything else is a failure the caller only tests as `== 1`, so **the numeric
code is not surfaced** — the console/DLT text is the only oracle.

### 6.3 The marker ladder a witness should grep, in order

A run that feeds a package tree should be read **top-down**; the first marker
present names the branch.

| order | marker (exact text) | source | meaning |
|---|---|---|---|
| 1 | `Invalid SWL Media: Media header not found:` | `libswlprodext` `0x1f48c` | `mediaPath`/`MediaHeader/MediaVersion.ini` wrong — **fixture layout bug, not a verifier verdict** |
| 2 | `Failed to init Security Interface!` | `0x20018` | `secInit` failed (PKI/CRL managers) |
| 3 | `Failed to read secure date and time` / `Failed to read secure time from persistence key.` | `libsecuUtils` `0x377818a8` / `0x3777cf20` | **F3** — PCL key `ERG_OVIP_SECURE_DATE_AND_TIME` unset (U2) |
| 4 | `Retrieving Code Signing certificate from Media Version.` | `libswlprodext` `0x207c0` | reached CMS parse |
| 5 | `SMIME_read_CMS()-> verification failed` / `No certificates found in Media Version !` | `0x207f8` / `0x20820` | package is not S/MIME / carries no cert |
| 6 | `Number of certificates found in Media Version: ` | `0x2084c` | count (must be 1 for the official layout) |
| 7 | `Could NOT validate Common Name for CS! Retrieved CN: ` / `CN (expected:%s) validation status=%d` | `0x20974` / `0x209ac` | **pre-CMS reject** (§4.2) — crafted leaf variants land here |
| 8 | `rootCA found: ` | `0x20a3c` | the on-target anchor path **was** read — its **absence** is the direct evidence for §4.3 |
| 9 | `No (more) entries available! CS CA Certificate not found!` | `0x20a70` | package `Certificates/` has no usable CS CA |
| 10 | ` CA Certificate for CS successfully found: ` | `0x20b68` | package CA accepted, about to verify |
| 11 | `CMS_verify failed using flags ` + **`8256`** | `libsecuUtils` `0x37781800` | **F5 on `MediaVersion.ini`** — the expected official-package outcome |
| 12 | `MediaHeader verification status = 0` | `libswlprodext` `0x1f4e0` | stage verdict, printed unconditionally |
| 13 | `Checksum for HashList.ini does not match:` / `Hash List file not found:` | `0x1f68c` / `0x1f670` | post-CMS hash stage (only reachable after a CMS pass) |
| 14 | `Media Header successfully validated!` | `0x1fc98` | **would be the only true P2(a) marker** |
| 15 | `MediaHeader processing status = %d` | `0x1fe80` | end of media processing |

A witness should **also** grep the complements, because their absence is part of
the claim: `rootCA found:`, `Media Header successfully validated!`,
`MediaHeader verification status = 1`.

### 6.4 Exit codes

There is **no process exit code oracle** for the verifier: `swl-manager` is a
daemon, and `SwlProdValidateMedia`'s return is consumed only by `cmp r0,#1`.
The only numeric exit that a helper driver can report is
`SwlProdValidateMedia`'s return itself (`0`/other = fail, `1` = pass), printed by
our own helper — that must be labelled as *helper* output, not stock output.

---

## 7. Variant matrix for the runtime package (re-based)

Driver options, in order of preference:

- **A (minimal, recommended for the verifier):** an opt-in guest helper
  `nac_swl_verify` that `dlopen`s `/usr/lib/libswlprodext.so` and calls the
  shipped entry point once:
  `SwlProdValidateMedia(mediaPath)` → `int` (`1` = pass). No shipped bytes
  change; `mediaPath` is the `SWL/<id>` directory. This bypasses udev/systemd
  (§6.1) and is the only driver that produces a reliable numeric verdict.
- **B (stock D-Bus):** start `/usr/bin/swl-manager` from our own unit shim, then
  drive `com.contiautomotive.SwLoading` (`/…/SwLoading/Hmi` methods
  `CheckForMedia`, `StartLoading`, `GetStatus`, signal `MediaAvailable`) — but
  media discovery is udev-only, so this needs a reported block device. Higher
  risk, no numeric verdict.

Transport: the unmodified package tree exposed **read-only** (a read-only
ext4/USB image or bind-mount), QEMU `snapshot=on`, source tar opened read-only.
No shipped byte is ever written.

| variant | craft | first marker expected | never expected | interpretation if it fires |
|---|---|---|---|---|
| **A — official tree, untouched** | none | whichever of §6.3 rows 3/8/11 fires first | `Media Header successfully validated!`; `MediaHeader verification status = 1` | proves the *reachability + anchor* half of P2(b); combined with §4.3 + §5 this is the "currently-broken official package" verdict |
| **B — value-only INI edit** (e.g. `Description=…-x`), S/MIME block byte-identical | copy tree, edit one value | row 11 (`CMS_verify failed using flags 8256`) — *if* A also reaches row 11 | `Checksum for HashList.ini does not match:` | **no longer a distinguishing variant.** The official content is already signature-invalid (§5), so B and A both fail at F5. B only distinguishes once a *validly signed* baseline exists (i.e. our own crafted CA, below). |
| **C — TOC/section corruption** | copy tree, corrupt one `HashList.ini` entry | row 13 (`Checksum for HashList.ini does not match:` / `Hash List file not found:`) — only reachable **after** a CMS pass, so **unreachable** with the official signature | row 11 | needs a validly-signed baseline first |
| **D — missing `HashList.ini`** | copy tree, delete it | row 13 | — | same dependency on a CMS pass |
| **E — leaf CN mismatch** | swap in a CMS whose signer CN ≠ `Continental / NAC / …` | row 7 (CN validation) | `rootCA found:` (may still print) → **no** `CMS_verify failed` | clean **pre-CMS** marker, reachable **today**, no anchor needed |
| **F — anchor-positive baseline (the only path to P2(a))** | our own crafted tree: our own root CA in the store position the package CA chain uses, our own CS-CA and leaf, validly signed `MediaVersion.ini`, matching `HashList.ini` + `HashListChecksum` | row 14 `Media Header successfully validated!` | any `CMS_verify failed` | this is the **only** way to demonstrate a *passing* verifier in the emulator. It is our trust anchor, **not** PSA's — it proves the verifier's logic, never the official package |

**Honest framing for the lead:** P2's "a later runtime package can drive (a) a
valid official package" is **not achievable** as literally worded, for two
independent, proven reasons (no PSA anchor in the image §4.3; official content
does not match its own detached digest §5). What *is* achievable is:
(b) the broken official package, fully characterised (§6.3 markers), and (c)
crafted variants, of which **E** and **F** are reachable and **B/C/D** are
not until **F** exists. A witness for P2 should therefore be scoped as
"verifier logic exercised + official package verdict observed", not "official
package verified".

---

## 8. Artifact and address index (all re-hashed this pass)

| artifact | sha256 | key addresses |
|---|---|---|
| `/usr/lib/libsecuUtils.so` (427 340 B) | `952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485` | worker `0x3776f468`; **`CMS_verify` call `0x3776f874`**; PLT `0x3772ebb4`; flags OR `0x3776f854`; `set_flags(4)` `0x3776f7c8`; `set_flags(8)` `0x3776f7d4`; `set_verify_cb` `0x3776f7bc`; `set1_param` `0x3776f7ac`; prep `0x377724fc`; `secVerifySignature` `0x377757b0` (→worker `0x377759a8`); `secVerifySigAutoDetectIssuer` `0x37775a5c` (→worker `0x37775c5c`); `secInit` `0x3776d168`; `ssw_readCfgFile` `0x377705e4`; `ssw_PrintLastSSLError` `0x3776f354`; `pkim_ctmVerifyCertificate` `0x37746900`; `pkim_ctmVerifyCaCert` `0x37749e40`; `pkim_crlVerifyErrorCb` `0x37750cf8`; `secu_VerifyX509CertInChain` `0x3774a7d0`; strings `CMS_verify failed using flags ` `0x37781800`, `Failed to read secure date and time` `0x377818a8`, `Failed to read secure time from persistence key.` `0x3777cf20`, `SMIME_read_CMS()-> verification failed` `0x37781744`, `RootCA: X509_STORE_add_cert()-> NULL` `0x3778242c` |
| `/usr/lib/libswlprodext.so` (142 568 B) | `545d757483780036733fd57de4a5dbddcb80fcad5ce61e280b7cf050574a5bd5` | `SwlProdValidateMedia` `0x11a9c` (ret `cmp #1` @ `0x11f5c`); certs path `0x11b74`; MediaVersion path `0x11cec`; `secVerifySignature` call `0x124b8` with `#0x2000` @ `0x12490`; `dlsGetCodeSigningCertAndCA` `0x173c4`; `pkim_ctmVerifyCertificate` call `0x17b94`; `dlsImportCRL` `0x192f8`; `dlsVerifyDecrypt` `0x19bfc` (calls `0x19e80` flag 0, `0x19ec8` flag 1); `dlsDecryptVerify` `0x1a45c` (calls `0x1ab60`, `0x1aba8`); `SwlProdValidateItem` `0x14d44`; `dlsGetParamsFromOpenSSLConfig` `0x16c8c`; `dlsComputeFileHash` `0x1af10`; `SwlProdPrintOnUART` `0x1b848`; markers `MediaHeader verification status = %d` `0x1f4e0`, `rootCA found: ` `0x20a3c`, `CA Certificate for CS successfully found: ` `0x20b68`, `Media Header successfully validated!` `0x1fc98`, `Continental / NAC / ` `0x20720` |
| `/usr/bin/swl-manager` (625 424 B) | `914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf` | `SectionTOCHeader::required` `0x8ba10`; `SectionHeader::required` `0x8ba40`; no `CMS_verify` import; udev media discovery; D-Bus `com.contiautomotive.SwLoading` |
| `/usr/lib/libswl-tar-installer.so.0.0.0` (14 748 B) | `d92c424b74aff7a42215bd4543f60e4613a20384fafece9a8f3e4f531acc303f` | `ssw_Tar_Init` `0x1ebc`, `ssw_Tar_UncompressArchive` `0x200c`, `ssw_Tar_UncompressFile` `0x24f0`, `TarCtx` `0xb458` |
| `/lib/libcrypto.so.1.0.0` | `8d74fa9d78f6e71febb4fcd0e34fba5e89c079254bae71dbc53e137314400074` | `OpenSSL 1.0.2k  26 Jan 2017` (string) — fixes the CMS flag constants |
| `/usr/lib/ssl/openssl.cnf` | `395642be9a4fd2ae4a41d85c0af72e89cf2ee4e531aec172bf9a5ccd8c45102c` | `[ca] cafile/csca/...`, `dir=/Data/mnt-wt/public/efs` |
| `/usr/lib/libPkiHelper.so` | `3f992567af506ff830fe93f7c9de91ebdf1a756044198a9421e833926ea1067c` | `pki_ValidateCommonName` `0x364014ac` |
| `/usr/bin/ProdSwlUtils` | `2e59cbc1ea95ced84e4851e997ed8ea11be1e9f4c6297a88fd6f6684e2868a85` | **not** a verifier (no crypto imports) |
| `emulator/images/rootfs-sd.img` (1 GiB) | `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` | no PSA RootCA (§4.3) |
| official tar (6 312 212 480 B) | `5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c` | — |
| package `MediaVersion.ini` | `ad322b19b5ab5f479e6db3f41c41f29c2007f0cccfb5fae8d0013e808f0e1317` | signed digest `d3687899…` matches no content form (§5) |

Firmware tree root used read-only:
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

---

## 9. Reproduction (offline, read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 $R/usr/lib/libsecuUtils.so $R/usr/lib/libswlprodext.so \
              $R/usr/bin/swl-manager $R/usr/lib/libswl-tar-installer.so.0.0.0 \
              $R/lib/libcrypto.so.1.0.0 $R/usr/lib/ssl/openssl.cnf

# the single CMS_verify site, its flags, and its two callers
python3 tools/armdis.py $R/usr/lib/libsecuUtils.so 0x3776f840 0x3776f880
python3 tools/armdis.py $R/usr/lib/libsecuUtils.so 0x377757a0 0x377759b0

# the caller flag values in libswlprodext
python3 tools/armdis.py $R/usr/lib/libswlprodext.so 0x12480 0x124c0
python3 tools/armdis.py $R/usr/lib/libswlprodext.so 0x19e60 0x19ed0

# the .itz section/TOC constants
python3 -c "d=open('$R/usr/bin/swl-manager','rb').read(); \
  print(d[0x8ba10:0x8ba40].hex(' ')); print(d[0x8ba40:0x8ba70].hex(' '))"

# P2(b): the official detached signature does not cover the content
C=firmware/w4-44.07.33.32/extract/SWL/001315031692686757
openssl cms -verify -noverify -binary -inform SMIME \
        -in $C/MediaHeader/MediaVersion.ini -out /dev/null   # -> content verify error

# U1 closed: no PSA RootCA in the emulator image
python3 -c "d=open('firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img','rb').read(); \
  print(d.count(b'Vehicle Certification Authority'), d.count(b'-----BEGIN CERTIFICATE-----'))"
```

`tools/armdis.py` is a standalone ARM32 decoder and is correct for this work.

**Caveat on `tools/re_elf.py` (branch `zeron/orch-re-swl`):** it unpacks the
ELF32 header with `struct.unpack_from(...HHIIIIIHHHHHH, 16)` and then reads
`phnum=e[8]` / `shnum=e[10]` / `shstrndx=e[11]`, but for that format string the
fields land at `e_phentsize=e[8]`, `e_phnum=e[9]`, `e_shentsize=e[10]`,
`e_shnum=e[11]`, `e_shstrndx=e[12]`. On `libsecuUtils.so` it therefore reports
**32 program headers** instead of 5 and prints bogus segments (`type=0x3f7`,
`type=0x0`). Its `phdrs()` field mapping itself is correct. The obvious
consequence — if that tool's `va2off` is used for VA→offset resolution, it can
resolve into the wrong segment — does **not** affect anything in this note,
because every address here was produced with `tools/armdis.py` (which parses the
ELF header with a different, correct layout) and cross-checked against
`strings -t x` (file offset) + `0x37720000` / `0x0` bases. Worth fixing on that
branch, but no claim above depends on it.

---

## 10. No-claim / unknowns

| id | unknown | why it matters | next discriminator |
|---|---|---|---|
| **U2** | Is `ERG_OVIP_SECURE_DATE_AND_TIME` populated in the lane? | F3 (`Failed to read secure date and time`) short-circuits **before** CMS and would masquerade as "bad package" | one helper run: absence/presence of `Failed to read secure date and time` before any `Retrieving Code Signing certificate` line |
| **U3** | Does the shipped OpenSSL **1.0.2k** reject the official content the same way 4.1.1 does? | decides whether P2(b) fails at CMS *content* or at the *chain* | the OpenSSL stack dumped by `ssw_PrintLastSSLError(3)` right after `CMS_verify failed using flags 8256` |
| **U5** | Real PSA RootCA subject/serial/validity | chain length on a real unit | `openssl x509` on the unit's `psaRootCACert.pem` (owner only) |
| **U6** | Byte offsets of the offset/length fields inside `SectionHeader`/`SectionTOCHeader` | needed to *emit* a valid `.itz` | trace the ctor/index math, or feed the stock parser a crafted container under the runtime slot |
| **U7** | Which exact §6.3 row fires **first** for the official tree | the anchor absence (§4.3) and the signature defect (§5) both apply; order decides the verdict wording | one helper run, read top-down |
| — | **no runtime observation of any kind** | — | `grep -rl "SWL:PDXT\|\[SecuIF\]\|MediaHeader verification status" evidence/` → **0 files** (checked 2026-12-07) |
| — | no `installable` claim | — | `installable=false` stands; nothing here is on-car or flashable |

**Timebox note:** U6/U7 are the two items that need a runtime slot and were not
reachable in this offline pass; they are recorded above with the exact
discriminator rather than guessed.
