# SWL update-verifier — static RE update (P2), 2026-12-06

**Lane:** `zeron/orch-re-swl` · worktree `b7cbce/orch-re-swl` · **pass:** OFFLINE,
static only (no QEMU, no gate, no guest, no package crafting).
**Extends, does not replace** `notes/re/swl-verifier-recon.md` (2026-11-27) and
`notes/re/swl-verifier-fixtures.md` (2026-11-28). Both are left untouched; the
2026-11-27 note is referenced from `INDEX`/board and is not edited in place.

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is a static observation on the
shipped read-only rootfs tree (`firmware/w4-44.07.33.32/unpacked/…`), except
where explicitly marked *host-tool observation*. **No runtime claim is made**:
the verifier has never been observed running in the emulator (§6).

---

## 0. Artifacts pinned (this build)

All paths below are inside
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` unless stated.

| artifact | sha256 | why it matters |
|---|---|---|
| `/usr/lib/libsecuUtils.so` | `952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485` | the only update-path `CMS_verify` caller; PKI/CRL/secure-time code |
| `/usr/lib/libswlprodext.so` | `545d757483780036733fd57de4a5dbddcb80fcad5ce61e280b7cf050574a5bd5` | `SwlProdValidateMedia` / `SwlProdValidateItem` / `dls*` stage driver |
| `/usr/bin/swl-manager` | `914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf` | SWL daemon, D-Bus name owner, calls `SwlProd*` |
| `/usr/bin/ProdSwlUtils` | `2e59cbc1ea95ced84e4851e997ed8ea11be1e9f4c6297a88fd6f6684e2868a85` | `com.contiautomotive.ssw.ovip.swl` — **not** a verifier (no crypto imports) |
| `/usr/lib/libPkiHelper.so` | `3f992567af506ff830fe93f7c9de91ebdf1a756044198a9421e833926ea1067c` | CN validation only (`pki_ValidateCommonName`), no embedded CA |
| `/lib/libcrypto.so.1.0.0` | `8d74fa9d78f6e71febb4fcd0e34fba5e89c079254bae71dbc53e137314400074` | **OpenSSL 1.0.2k 26 Jan 2017** |
| `/usr/lib/ssl/openssl.cnf` | `395642be9a4fd2ae4a41d85c0af72e89cf2ee4e531aec172bf9a5ccd8c45102c` | where the on-target trust anchor path is configured |
| `/usr/bin/GenKit` | `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790` | separate TomTom map-package verifier (second surface) |
| `/etc/navkit/ca_bundle_package-prod-pub-dea.pem` | `6c37f6bdc477a92c59bc684f1d9ab58f23628d247099d5fe08fd5e35e3f989f3` | GenKit CA bundle (only trust store in the tree that is an actual file) |
| `/etc/navkit/package-prod-pub-dea.pem` | `dfb90c1ccc3ee671e7fcc9b28873ac9fa2e934a53e9b586b83ac9db616e57bf1` | GenKit leaf/pub cert (unused unless the bundle misses it) |
| `/usr/bin/openssl` | `5cdeec875409979ff6087c9c41421578fa517be66e22c4fddc3cb9bf9073ab70` | generic CLI; `CMS_verify`/`PKCS7_verify` only in its `cms`/`smime` applets |

Official package (the "official / currently-broken" artifact — see §5.4):
`firmware/w4-44.07.33.32/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar`,
6 312 212 480 B, sha256 `5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c`
(re-hashed this pass; equals `FIRMWARE.md`).

`MediaHeader/MediaVersion.ini` inside it: 4524 B, sha256
`ad322b19b5ab5f479e6db3f41c41f29c2007f0cccfb5fae8d0013e808f0e1317`
(byte-identical between the tar stream and the owner's `extract/` copy — checked).

Helper used for VA→offset/string resolution: `tools/re_elf.py` (new, no external
deps; see Appendix A).

---

## 1. Every `CMS_verify` / PKCS#7 call site, with flags

### 1.1 The update-path verifier: one call site, one function

`libsecuUtils.so` imports `CMS_verify` and calls it from exactly **one**
instruction, inside the local function `ssw_SSLVerifyFile`
at `0x3776f468` (ends `0x37770460`, size `0xFF8`):

| item | value |
|---|---|
| PLT stub | `0x3772ebb4` (`CMS_verify@plt`) |
| call instruction | `bl 0x3772ebb4` at **`0x3776f874`**, function `0x3776f468` |
| OpenSSL call shape | `CMS_verify(cms /*r0=r9*/, certs /*r1=NULL*/, store /*r2=[r4+0x10]*/, dcont /*r3*/, out /*stack[0]=r7*/, flags /*stack[4]=r11*/)` |
| flags construction | `0x3776f850: ldr lr,[r4,#0x20]` → `0x3776f854: orr r11,lr,#0x40` → `0x3776f858: str r11,[r4,#0x20]` → passed at `0x3776f870` |
| **effective flags** | **caller flags OR `0x40` (`CMS_DETACHED`)** — always forced |
| inputs | `cms` from `SMIME_read_CMS(BIO_new_file(param[0],"r"))` at `0x3776f4b4`/`0x3776f4c8`; `dcont` = content BIO from `SMIME_read_CMS`, or `BIO_new_file(param[2],"r")` at `0x3776f824` when an explicit content file is given; `out` = `BIO_new_file(param[5],"w")` at `0x3776f4e0` (temp path created by `ssw_CreateUniqueFileName`, see §1.2) |
| store setup | `X509_STORE_set1_param` `0x3776f7ac` (param time = secure time, `0x3776f7a0`), `X509_STORE_set_verify_cb(pkim_crlVerifyErrorCb)` `0x3776f7bc`, `X509_STORE_set_flags(store, 4 /*CRL_CHECK*/)` `0x3776f7c8`, `X509_STORE_set_flags(store, 8 /*CRL_CHECK_ALL*/)` `0x3776f7d4` |
| `certs` argument | always `NULL` (`0x3776f86c mov r1,#0`) — signer certs come from the message (`CMS_get1_certs`) and the store |

Callers of `ssw_SSLVerifyFile` (2 call sites, both via the exported wrappers):

| wrapper | wrapper addr | call to `ssw_SSLVerifyFile` | caller flags passed in `param[8]` | **effective `CMS_verify` flags** |
|---|---|---|---|---|
| `secVerifySignature` | `0x377757b0` | `0x377759a8` | 7th argument | caller-controlled |
| `secVerifySigAutoDetectIssuer` | `0x37775a5c` | `0x37775c5c` | 5th argument | caller-controlled |

(`ssw_prepareIntermCa` `0x377724fc` is not a caller — it is the store/temp-file
helper invoked by `secVerifySignature` before the verify; see §1.2.)

**Callers of the wrappers, and the actual flag values used by the update path:**

| caller (artifact) | call site | symbol | 7th arg (flags) | **effective flags at `CMS_verify`** |
|---|---|---|---|---|
| `libswlprodext.so` `SwlProdValidateMedia` | `0x124b8` | `secVerifySignature@plt` (`0x5978`) | `0x2000` (`mov lr,#8192` @ `0x12490`, `str lr,[sp,#8]` @ `0x124a8`) | **`0x2040` = `CMS_NOCRL`\|`CMS_DETACHED` = 8256** |
| `libswlprodext.so` `dlsVerifyDecrypt` | `0x19e80` | `secVerifySignature` | `0` (`str lr,[sp,#8]` @ `0x19e70`) | `0x40` = `CMS_DETACHED` = 64 |
| `libswlprodext.so` `dlsVerifyDecrypt` (retry) | `0x19ec8` | `secVerifySignature` | `1` (`str r5,[sp,#8]` @ `0x19ebc`) | `0x41` = `CMS_TEXT`\|`CMS_DETACHED` = 65 |
| `libswlprodext.so` `dlsDecryptVerify` | `0x1ab60` | `secVerifySignature` | `0` (`str lr,[sp,#8]` @ `0x1ab50`) | `0x40` |
| `libswlprodext.so` `dlsDecryptVerify` (retry) | `0x1aba8` | `secVerifySignature` | `1` (`str r10,[sp,#8]` @ `0x1ab9c`) | `0x41` |
| `libCeaOvipSecurityProvider.so.1.0.0` (`cea::COvipSignSecurity::verify`) | `0x4480` | `secVerifySigAutoDetectIssuer@plt` | `0` (`mov r12,#0` @ `0x445c`, `str r12,[sp]` @ `0x4478`) | `0x40` |

*Reading of the flags: `CMS_DETACHED=0x40`, `CMS_TEXT=0x1`, `CMS_NOCRL=0x2000`
(OpenSSL 1.0.2 `cms.h`; the shipped `libcrypto.so.1.0.0` reports
`OpenSSL 1.0.2k 26 Jan 2017`).* The `CMS_TEXT` retry at `0x19ec8`/`0x1aba8` is
the shipped workaround for S/MIME text canonicalisation; `MediaVersion.ini` is
**not** verified with `CMS_TEXT`. That matters in §5.4.

### 1.2 Where the store gets its anchors (`ssw_prepareIntermCa`, `0x377724fc`)

| step | instruction |
|---|---|
| unique output temp file from `param[5]`/`param[6]` | `0x377726f8` `ssw_CreateUniqueFileName` |
| read signer certs embedded in the message | `0x3777276c` `CMS_get1_certs` |
| new transient store | `0x3777287c` `X509_STORE_new` |
| per-issuer CRLs into the store | `0x37772a5c` `pkim_crlGetCrlPathForIssuer`, `0x37772a78` `pkim_crlAddCrlToStore` (second pair `0x37772aa8`/`0x37772ac4`) |
| **package CA cert** → store (trusted) | `0x377738a4` `pkim_caGetX509FromFile(param[10][0])`, `0x377738b4` `X509_STORE_add_cert` |
| **on-target RootCA** → store (trusted) | `0x37773fa0` `pkim_caGetX509FromFile(RootCA path)`, `0x37773fb4` `X509_STORE_add_cert` |
| CRLs added again as X509 objects | `0x377740cc`/`0x37774434` `pkim_crlGetX509CrlFromFile` + `X509_STORE_add_crl` |
| failure strings | `0x3778242c` “RootCA: X509_STORE_add_cert()-> NULL”, `0x37782454` “Certs added in Store!” |

So the verifier builds a **transient per-package store**: signer leaf (from the
PKCS#7) → package CA cert → on-target RootCA, plus CRLs at X509 level. It never
relies on an OpenSSL default trust store: `/usr/lib/ssl/openssl.cnf` has no
`[default] CAfile`/`CApath`, and the only anchor is the app-read `[ca] cafile`
(§2.2).

### 1.3 Second, separate surface: TomTom map packages (`GenKit`)

`/usr/bin/GenKit` (7.7 MB, TomTom NavKit, `genkit.service`,
`WorkingDirectory=/media/datastore_rw/nav/navengine/etc`) imports
`CMS_verify`, `PEM_read_bio_CMS`, `X509_STORE_set_flags` and calls:

| item | value |
|---|---|
| call instruction | `bl 0x4bbe0 <CMS_verify@plt>` at **`0x50c8c8`** |
| shape | `CMS_verify(cms /*[r4+0x10]*/, certs /*[r4+0xc]*/, store /*[r4+8]*/, dcont /*[r4+0x14]*/, NULL /*out*/, flags)` |
| **flags** | **`0x10` = `CMS_NOINTERN`** (`mov r12,#16` @ `0x50c8ac`, `str r12,[sp,#4]` @ `0x50c8c4`) |
| trust | relative paths `./ca_bundle_package-prod-pub-dea.pem` and `./package-prod-pub-dea.pem` (strings), i.e. `/media/datastore_rw/nav/navengine/etc/ca_bundle_package-prod-pub-dea.pem` (shipped copy `/etc/navkit/ca_bundle_package-prod-pub-dea.pem`, sha256 in §0) |
| role | map/content package verification (`iMapUpdate.*`, TomTomPackage) — **not** the firmware update path; separate component, separate trust store |

### 1.4 Not verifier call sites

* `/usr/bin/openssl` — `CMS_verify`, `CMS_verify_receipt`, `PKCS7_verify`,
  `SMIME_read_CMS` appear only in the generic `cms`/`smime` applets (used to
  build the command-line oracle in §7, not by any shipped service).
* `PKCS7_verify` has **no** importer other than the `openssl` CLI. The SWL path
  is CMS/S/MIME only.
* `/usr/bin/ProdSwlUtils`, `ApplicationInstaller` (`CMS_sign` only),
  `PkiManager` (cert download/management) are not package verifiers.

---

## 2. Expected chain and anchor store (paths in the rootfs)

### 2.1 Package side — source of candidate certs, not the root

`libswlprodext.so` `SwlProdValidateMedia` (`0x11a9c`) composes:

* `pszMediaCertificatesPath = snprintf("%s/%s", mediaPath, "Certificates/")` — `snprintf` @ `0x11b74` (stack arg `0x1f408`)
* `pszMediaVersionPath = snprintf("%s/%s", mediaPath, "MediaHeader/MediaVersion.ini")` — `snprintf` @ `0x11cec` (stack arg `0x1f444`)
* then `dlsGetCodeSigningCertAndCA(MediaVersion.ini, <media>/Certificates/, &ctx, caPathBuf, 0x301)` @ `0x11f58`
  — enumerates the message’s certs (`CMS_get1_certs`) and the `Certificates/`
  directory, validating CNs and the CA against the on-target RootCA
  (`dlsValidateCSCACert`: `PEM_read_bio_X509`, `pki_ValidateCommonName`,
  `pkim_ctmVerifyCertificate`).
* `dlsImportCRL(<media>/Certificates/, ctx)` @ `0x12464`
* `secVerifySignature(MediaVersion.ini, 0, caPathBuf, <media>/Certificates/, outBuf, 0x301, 0x2000)` @ `0x124b8`

Official package `Certificates/` (from the tar, sha256 pinned):

| file | sha256 | subject / issuer (host `openssl x509`) |
|---|---|---|
| `PSA-OVIP-CS-G1.crt` (2829 B) | `271533746a08362401794474fe8e5ba4d77f47d5581e2b0b3e7031d77960cbfe` | subj `CN=PSA - OVIP - Code signing - G1`; iss `CN=PSA Peugeot Citroen - Vehicle Certification Authority - G1`; 2014-01-20 → 2060-12-31 |
| `PSA-OVIP-CS-G1.crl` (860 B) | `330823b2abde8e5b1e7572414fa886d39c7a2701c7bbe0780038294dcb5bc178` | issuer = the CS cert; thisUpdate 2026-10-20, next 2027-10-20 |
| `PSA-OVIP-G1.crl` (889 B) | `3346a1e2c0bb1f6ef4319722cb288642e23b4bcd875645c2cfc1dbc108af12b5` | issuer = the VCA; thisUpdate 2020-06-04, next 2028-06-02 |

The PKCS#7 in `MediaVersion.ini` carries **one** certificate (host
`openssl cms -cmsout -print`): the leaf
`CN=Continental / NAC / 1`, issuer `CN=PSA - OVIP - Code signing - G1`,
notBefore 2025-11-18, notAfter 2028-11-18 (time-valid on 2026-12-06).
No intermediate CA is embedded; the CA must come from `Certificates/`, the root
from the unit.

Expected chain, therefore:
`Continental / NAC / 1` (in PKCS#7) → `PSA - OVIP - Code signing - G1`
(`Certificates/PSA-OVIP-CS-G1.crt`) → `PSA Peugeot Citroen - Vehicle
Certification Authority - G1`. The last link is **presumed** to be the on-target
`psaRootCACert.pem` (the file is not in the shipped rootfs tree — §2.2, §6 U5).

### 2.2 On-target root — configured in `/usr/lib/ssl/openssl.cnf`

```
dir      = /Data/mnt-wt/public/efs
[ ca ]
cafile  = $dir/SecurityFwkInstaller/ca/psaRootCACert.pem
icca    = $dir/SecurityFwkInstaller/ca/psaIC_CA.pem
ecca    = $dir/SecurityFwkInstaller/ca/psaEC_CA.pem
csca    = $dir/SecurityFwkInstaller/ca/psaCS_CA.pem
crl_dir = $dir/crl
cea_crl = $dir/cea_crl
root_crl= $cea_crl/rootCrl.crl   (+ icCaCrl/ecCaCrl/csCaCrl.crl)
[ oip_device ]
cert    = $dir/certs/ovip_cert.pem
private_key = $dir/SecurityFwkInstaller/keys/ovip_rsa_2048.key
```

Resolution code: `libsecuUtils.so` `sfi_OpenCnfFile` `0x377673e8`
(`NCONF_load` `0x37767424`, `NCONF_get_string` `0x377675f0`; strings
`/usr/lib/ssl/openssl.cnf` @ `0x37779180`, `oip_device` @ `0x3777919c`,
`cafile` @ `0x3777f2cc`, “Using CRL storage path from openssl.cnf!” @
`0x3778253c`); `libswlprodext.so` `dlsGetParamsFromOpenSSLConfig` (`0x16c8c`)
reads the same file (`private_key`, `cert`, `cafile`, `crl_dir`, `dir`), and its
caller `dlsGetCodeSigningCertAndCA` logs **`rootCA found: <path>`** after reading
the `cafile` entry.

So the expected anchor paths in the rootfs are:

* **RootCA:** `/Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem`
* **PKI CAs:** `…/ca/psaIC_CA.pem`, `…/ca/psaEC_CA.pem`, `…/ca/psaCS_CA.pem`
* **CRLs:** `/Data/mnt-wt/public/efs/crl`, `…/cea_crl/{root,icCa,ecCa,csCa}Crl.crl`
* **device cert/key:** `…/certs/ovip_cert.pem`, `…/SecurityFwkInstaller/keys/ovip_rsa_2048.key`
* PCL keys consulted at runtime: `ERG_OVIP_RAW_EFS` (EFS path),
  `ERG_OVIP_SSW_PKI_MODE`, `ERG_OVIP_SECURE_DATE_AND_TIME`,
  `ERG_OVIP_SSW_LAST_CRL_CHECK`, `ERG_OIP_SECURITY_CRYPTOKEY`.
* runtime staging (created by the code, not shipped): `/tmp/intermCACert.crt_XXXXXX`
  (string `0x3777a5b0`), `/tmp/Security/Cert` (`%s/%s` staging for
  downloaded certs), `/tmp/SecurityIF`.

`/Data/mnt-wt/public/efs` is an **ecryptfs mount**
(`Data-mnt\x2dwt-public-efs.mount`: What `=/Data/mnt-wt/public/.efs`,
Type `ecryptfs`, `Requires=keyprovider.service`). In the shipped ubifs tree it is
an empty mount point (only `Data/mnt-wt/public/efs` exists); whether the emulator
SD image carries `psaRootCACert.pem` there is **unverified** (§6, unknown U1).

### 2.3 Revocation callback behaviour (`pkim_crlVerifyErrorCb`, `0x37750cf8`)

Reads `ctx->error` (`[r5+0x64]`) and returns "accept" with `error=0` for:

* `9` = `X509_V_ERR_CERT_NOT_YET_VALID` (clock-skew tolerance)
* `11` = `X509_V_ERR_CRL_NOT_YET_VALID`
* `26` = `X509_V_ERR_INVALID_PURPOSE`

Everything else — including `10 CERT_HAS_EXPIRED`, `12 CRL_HAS_EXPIRED`,
`23 CERT_REVOKED`, `20 UNABLE_TO_GET_ISSUER_CERT_LOCALLY`,
`21 UNABLE_TO_VERIFY_LEAF_SIGNATURE`, `19 SELF_SIGNED_CERT_IN_CHAIN` — is logged
(`… error: %d (%s)` via `X509_verify_cert_error_string`) and **rejected**. The
`pkim_crlVerifyErrorCb` is installed on the store at `0x3776f7bc`.

---

## 3. Failure branches: which one an “invalid cert” package hits

`ssw_SSLVerifyFile` (`0x3776f468`) has these exit branches
(decomp cross-checked against disassembly):

| # | condition | PC | return | observable (DLT `[SecuIF]/ssw_SSLVerifyFile`, console) |
|---|---|---|---|---|
| F0 | can’t open `param[0]` | `0x3776f4bc` | `-15` (`mvn #14`) | “BIO_new_file()-> NULL” + path |
| F1 | `SMIME_read_CMS` fails | `0x3776f4d0` | `-10` | “SMIME_read_CMS()-> verification failed” |
| F2 | can’t open out temp file | `0x3776f4e8` | `-15` | “BIO_new_file <path> OUT-> NULL” |
| **F3** | **secure time unavailable** | `0x3776f4fc`→`0x3776f504` | **`-1`** | **“Failed to read secure date and time”** (`0x377818a8`) |
| F4 | `X509_VERIFY_PARAM_new` fails | `0x3776f78c` | `-15` | “Can not allocate Param Verification memory” |
| **F5** | **`CMS_verify()==0`** | `0x3776f874`→`0x3776f87c` | **`-13`** on the CA-healthy path (`mvn r11,#12` @ `0x3776ff14`); `-1` if the CA is revoked (tree 3); other negative codes if the CA is expired | **“CMS_verify failed using flags ”** (`0x37781800`) + `uint32` = **8256** for `MediaVersion.ini`, **64/65** for SWE items; then `ssw_PrintLastSSLError(3)` (`0x3776f8a8`) dumps the OpenSSL error stack; then `ssw_checkCertValidity` on the package CA file |

Post-F5 the code also checks the package CA file
(`pkim_caGetX509FromFile(param[10][0])` @ `0x3776f8cc`, `X509_cmp_time`
@ `0x3776f8f8`, `pkim_ctmVerifyCaCert` @ `0x3776fec8`) and logs
“Certificate time valid” / “Certificate expired” / “revoked CA cert: …” /
“X509_V_ERR_ERROR_IN_CERT_NOT_AFTER_FIELD”. The caller only tests `== 1`
(`SwlProdValidateMedia`), so the numeric return is not surfaced to D-Bus.

**Which branch does the “invalid cert” package hit?** Statically there are three
candidates, and they are distinguishable only by the runtime oracle:

1. **F5** — bad signer chain/signature (the literal “invalid cert” case).
   Only reached if `dlsValidateCSCACert` already accepted the package CA.
2. **Pre-CMS CA rejection** — `dlsGetCodeSigningCertAndCA`/`dlsValidateCSCACert`
   return ≠ 1 (string oracle: absence of `CA Certificate for CS successfully
   found: ` `0x20b69`, presence of `No (more) entries available! CS CA
   Certificate not found!` `0x20a70` / `rootCA found: ` `0x20a3c` absent).
   `CMS_verify` is then never called.
3. **F3** — no secure time, before any CMS/x509 work.

The %-format UART line that brackets all three is
**`MediaHeader verification status = %d`** (`libswlprodext.so` string `0x1f4e0`,
`SwlProdPrintOnUART` → `printf`+`fflush(stdout)` at `0x1b8a4`/`0x1b8bc`; it
prints `1` only when `secVerifySignature` returned exactly 1).

---

## 4. Stage map: which component runs which stage, and what is observable

### 4.1 Components

| component | unit / bus | role in the update path |
|---|---|---|
| `swl-manager` | `swl-manager.service` → BusName `com.contiautomotive.SwLoading` (`/usr/share/dbus-1/system-services/com.contiautomotive.SwLoading.service`, `SystemdService=swl-manager.service`) | owns the SWL state machine, media discovery (udev, `MountPath:`), calls `SwlProd*`, sets/prints status, writes `/run/swl`, `/tmp/SWLM`, `/SWL` |
| `libswlprodext.so` | in-process in `swl-manager` | **all validation stages**: MediaVersion/`Certificates` handling, CA selection, CRL import, per-SWE `dlsVerifyDecrypt`/`dlsDecryptVerify`, HashList walk |
| `libsecuUtils.so` | in-process | CMS/X509/CRL crypto, secure time, temp files |
| `libPkiHelper.so` | in-process | CN validation (`pki_ValidateCommonName`) against hw/brand config |
| `ProdSwlUtils` | `ovip-core-ssw-swl-utils.service` → `com.contiautomotive.ssw.ovip.swl` (`/com/contiautomotive/ssw/ovip/swl`, iface `…swl.DataUpdate`, `BeginDataUpdate`) | post-install data update only; **no crypto imports** |
| `MotherboardLoader` | `ovip-core-ssw-swloading.service` (`com.contiautomotive.ssw.swl.IMotherboardLoader`) | bootloader/flash orchestration (never exercised here; writes are forbidden) |
| `ApplicationInstaller` | `ovip-sys-swl-app-installer.service` (Before `swl-manager`) | SWE/app install after SWL; imports `CMS_sign` (signing), not `CMS_verify` |
| `PkiManager` | `ovip-core-ssw-security-pkim.service` (`com.contiautomotive.security.deviceCertificateControl`) | device-certificate download/renewal from the PSA server; not the package verifier |
| `GenKit` | `genkit.service` | TomTom map-package verifier (§1.3) — separate surface |

### 4.2 Stage sequence (one media validation)

1. **Media detect/mount** — udev → `dlsrc_SetActiveSourceByMountPath` →
   `MountPath:` (swl-manager); media root is `/media/<label>` (string
   `/media/%s`). The validated media path is the `SWL/<id>` directory *inside*
   that mount (inferred from `SwlProdValidateMedia` composing
   `<mediaPath>/MediaHeader/MediaVersion.ini` and `<mediaPath>/Certificates/`).
2. **`SwlProdValidateMedia(mediaPath)`** (`0x11a9c`), called by swl-manager:
   a. path build (`…/MediaHeader/MediaVersion.ini`, `…/Certificates/`)
   b. `dlsGetCodeSigningCertAndCA` — pick CS cert from the message
      (`CMS_get1_certs`), validate its CN (`pki_ValidateCommonName`), find the
      CA in `Certificates/`, validate the CA against the on-target RootCA
      (`pkim_ctmVerifyCertificate`); write the CA path out
   c. `dlsImportCRL(Certificates/)`
   d. `secInit()` — `seclCtx_Init` → `pkim_ctmMgrInit` → `pkim_crlMgrInit`
      (`0x3776d288`…), loads openssl.cnf anchors
   e. `secVerifySignature(MediaVersion.ini, 0, CA, Certificates/, tmpOut, 0x301, 0x2000)`
      → `ssw_prepareIntermCa` + `ssw_SSLVerifyFile` → `CMS_verify` flags 0x2040
   f. **UART**: `MediaHeader verification status = <0|1>`
   g. on 1: parse INI (`SwlProdOpenIniFile`), read `MediaHeader/HashListChecksum`,
      hash `HashList.ini` (`dlsComputeFileHash`) and compare; then per-SWE
      `SwlProdValidateItem` → `dlsVerifyDecrypt`/`dlsDecryptVerify`
      (`CMS_verify` 0x40 then 0x41 retry) for each signed/encrypted item.
3. **Version/HW gates** — `dlmultiarchCompareVersions`,
   `dlmultiarchValidateHwProjMapping`, `dlshValidateHwPrj`, `ERG_OIP_HWI_*`;
   `swl-manager` prints `Hardware Type: NAC|RCC`, `| Expected version:` etc.
4. **Install** — `ssw_SwlPH_*` package handler (`/Data/mnt-wt/opkg` database),
   `dlsSecureUpdateSwlKernel`; **out of scope here (writes; never run)**.
5. **Status** — `dlsthpriv_SetSwlStatus`/`StoreSwlStatus`, HMI status via D-Bus,
   `[SWL STATUS] > StructVers:` / `***** SWL cycle complete ******` on console.

### 4.3 Observable surfaces per stage

| surface | exact members / strings |
|---|---|
| **D-Bus** `com.contiautomotive.SwLoading` | objects `/com/contiautomotive/SwLoading/{Hmi,Nsm,PkgHandler}`; ifaces `…SwLoading.Hmi`, `…SwLoading.PkgHandler`, `…SwLoading.ModuleLoader`. Names read from the generated gdbus strings (signatures are adjacent `.rodata`, therefore approximate): Hmi methods `StartLoading`, `GetStatus`, `CheckForMedia`, `StartLoadingFlex`, signal `MediaAvailable`, property `media-available`; PkgHandler `InstallPackage`, `RemovePackage`, `ListPackages`, `GetPackageVersion`, `InstallEmptyPackage`; ModuleLoader `StartUpdate`, `GetCurrentStatus`, `GetSwVersion`, `GetHwVersion`, `PerformRollback`, property `CurrentStatus`; status fields `Percentage`, `DownloadStatus`, `ErrorStatus`, `SwType`, `VersionString`, `hashValue`, `InstallFlag`, `Path`, `SWEStatus`, `OverallStatus`, `OverallPcent` |
| **Console/UART (stdout)** | `MediaHeader verification status = %d`; `CN (expected:%s) validation status=%d`; `[SWL STATUS] > StructVers:`; `****** SWL WAITING FOR USER INPUT ****`; `Hardware Type: NAC`; `| Expected version:` |
| **DLT** | contexts `SWL:PDXT:` (`SwlProd*`), `SWL:PDXT_S:` (`dls*`), `[SecuIF]` (`ssw_*`), `[PKI][CrlMgr]`, `[PKIM][CertificateMgr]`; exact verifier lines: `CMS_verify failed using flags <u32>`, `Failed to read secure date and time`, `rootCA found: <path>`, `Retrieving Code Signing certificate from Media Version.`, `Number of certificates found in Media Version: <n>`, `Searching for CA of Code Signing certificate...`, `CA Certificate for CS successfully found: <file>`, `Check if the file is signed first. Try Verifying.`, `CRL was (not) issued by RootCA…` |
| **Filesystem side effects** | `/tmp/intermCACert.crt_XXXXXX` (removed on success/flag), `/run/swl`, `/tmp/SWLM`, `/Data/mnt-wt/opkg` (package DB), `/SWL` |

---

## 5. Verdict: what the emulator can prove without crafting packages

### 5.1 What is proven statically (this note)

* The update-path verifier is a **single** `CMS_verify` call in
  `libsecuUtils.so` `ssw_SSLVerifyFile` `0x3776f468` at `0x3776f874`, always with
  `CMS_DETACHED` forced and **flags 8256** for `MediaVersion.ini` (0x2000 caller
  flag) and **64 / 65** for SWE items (0/1 + `CMS_TEXT` retry).
* The trust chain is **package-supplied CA + on-target RootCA**, not a fixed
  OpenSSL CA bundle: RootCA from
  `/Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem`
  (`openssl.cnf` `[ca] cafile`), package CA from `<media>/Certificates/`.
* The distinct failure branches and their **exact oracle lines** are enumerated
  (§3). “Invalid cert” can only be F5 if the package CA passed CN/root
  validation first.
* GenKit is a second, independent CMS verifier with its own CA bundle; it is not
  on the firmware path.
* `/usr/lib/ssl/openssl.cnf` has no OpenSSL-default `[default] CAfile`/`CApath`
  and `/usr/lib/ssl/certs` is empty — there is no silently-trusted system store;
  the only anchor is the app-read `[ca] cafile` above. An unanchored OpenSSL
  “system trust” does not exist on this image.

### 5.2 What the emulator can prove **without** crafting any package

Driving the shipped verifier on the **unmodified official tree, read-only** is
enough to observe, over console/DLT:

1. whether the verifier is reachable at all in the lane (swl-manager or the
   library entry points);
2. the secure-time branch (F3) — this may fire in the emulator because the
   verifier reads the PCL key `ERG_OVIP_SECURE_DATE_AND_TIME` and no writer for
   it was found in this static pass (whether the lane populates it is U2);
3. the RootCA presence branch (`rootCA found: <path>` vs missing) — the shipped
   tree only has the empty mount point; whether the SD image carries the file is
   U1;
4. if 2 and 3 pass: the actual `CMS_verify` outcome and the OpenSSL error stack
   for the official artifact — i.e. whether the failure is chain, expiry,
   revocation or content digest.

That is a complete answer to P2 (a) and (b) for the official artifact **without
writing a single package byte**. Crafted variants (Fixture B/C in
`notes/re/swl-verifier-fixtures.md`, P2 (c)) remain out of scope for this lane.

### 5.3 What it cannot prove

* It cannot prove installability or on-car behaviour (`installable=false`).
* It cannot prove the root of trust on a real unit (the RootCA file lives on a
  unit-specific encrypted partition; only the owner/unit has it).
* It cannot distinguish “broken signature” from “broken cert chain” until the
  shipped verifier’s error stack is captured (§7).

### 5.4 New, material observation about the official package (host-tool)

While validating the chain inputs I verified the official `MediaVersion.ini`
signature with the **host** OpenSSL (`openssl cms -verify -noverify`, OpenSSL
4.1.1; the shipped armhf lib is 1.0.2k):

* `cms -verify -noverify` fails with
  `CMS_verify: content verify error` / `CMS_SignerInfo_verify_ex: verification failure`
  (both `-binary` and default text mode);
* the CMS is detached (`eContent ABSENT`), one signer, `digestAlgorithm sha256`;
* the `messageDigest` signed attribute is
  `d3687899c18e66b88950d1c2a23908b73deacb0330fb8c8ee3ba1cd695d68235`;
* **no byte range of the shipped file hashes to it** (brute-forced all
  `[s,e]` ranges of the file; also tried LF↔CRLF and CRLF→CRCRLF transforms).
  The content is 4524 B, CRLF intact (80 CRLF), and byte-identical to the file
  inside the official tar (sha256 `ad322b19…`), whose tar sha256 is the official
  `5bb9de22…`.

So, under a modern OpenSSL, the **official package’s content does not match its
own detached signature**, independent of certificates and of any CA. If the
shipped 1.0.2k parser behaves the same, the “currently-broken official package”
fails at **F5 with an OpenSSL content-verify error**, not at certificate
validation. This is a **host-tool observation, not a shipped-verifier claim** —
1.0.2k vs 4.1.1 MIME handling differs, so §7 is the discriminator.

Consequence for the old fixture plan: **Fixture A (“official tree, expect CMS
pass”) may not pass at all.** The runtime must first record
`MediaHeader verification status = 0|1` for the untouched official tree. If it
is 0 with “CMS_verify failed using flags 8256” plus a content-verify error, then
the fixture matrix in `swl-verifier-fixtures.md` needs re-basing (the “benign
oracle” does not exist in the artifact in hand).

---

## 6. No-claim / unknowns (timeboxed)

| id | unknown | why it matters | next discriminating observation |
|---|---|---|---|
| U1 | Does the emulator SD rootfs carry `psaRootCACert.pem` (and the VCA CRLs) under `/Data/mnt-wt/public/efs`? | without it every chain fails `20 UNABLE_TO_GET_ISSUER_CERT_LOCALLY` | one boot: `ls -l /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/` + `openssl x509 -in …/psaRootCACert.pem -noout -subject -issuer` (shipped `openssl`) |
| U2 | Is `ERG_OVIP_SECURE_DATE_AND_TIME` populated in the lane? | F3 short-circuits before CMS; a missing value looks like “invalid package” | one boot: run the verifier and look for `Failed to read secure date and time`; or `pclKeyReadData` probe |
| U3 | Does the shipped OpenSSL 1.0.2k accept the official `MediaVersion.ini` content? | decides §5.4 (content bug) vs a pure cert-chain bug | the verifier run in §7; capture the OpenSSL stack from `ssw_PrintLastSSLError(3)` |
| U4 | Is `swl-manager` even started in the stock lane? | the lane has no real systemd; the systemd shim only executes `luc@*` units, and D-Bus activation maps to `SystemdService=swl-manager.service` | `pgrep -af swl-manager`, `dbus-send … NameHasOwner com.contiautomotive.SwLoading`; if absent, start it explicitly (§7) |
| U5 | Real RootCA subject (is VCA G1 self-signed or does a higher root exist?) | chain length | `openssl x509` on the unit file (U1) |
| — | no runtime claim of any kind for the verifier | — | `evidence/` has **zero** `[SecuIF]`/`SWL:PDXT` lines today (checked) |

---

## 7. Exact next runtime observation (needs a slot; not run in this pass)

**Why a slot is needed:** `swl-manager` is not started by the emulator lane
(§6 U4), and the verifier needs PCL/secure-time context that only exists in the
guest. This is a *runtime* step; the orchestrator must grant `GO slot=<1|2|3>`
and parse discipline applies (`NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1`, ports
`5555+100*(slot-1)`, no build concurrency > 2 guests).

**Transport (no package crafting, no shipped-byte edits):** expose the
*unmodified* official `SWL/001315031692686757` tree read-only to the guest
(same pattern as the nav OD1 map disk: a read-only ext4/USB image built
host-side, `-drive …,readonly=on`, source tar opened read-only, `snapshot=on`).

**Driver — option A (preferred, minimal):** an opt-in guest helper
`nac_swl_verify` (emulator-side, `dlopen`+`dlsym`, documented, no shipped bytes
changed) that calls the shipped entry point exactly once:

```
NAC_SWL_VERIFY media=/mnt/swlmedia/SWL/001315031692686757
  -> SwlProdValidateMedia("/mnt/swlmedia/SWL/001315031692686757")   # 0x11a9c
```

**Driver — option B (fallback, stock daemon):** start `/usr/bin/swl-manager`
with the system bus up, then drive the stock D-Bus surface
(`CheckForMedia`, `Hmi.GetStatus`); the media path comes from udev, so this needs
a mount that udev/udisks reports (`MountPath:`), which is the fragile part.

**Gated command skeleton (proposal; the helper does not exist yet):**

```
# host, worker worktree, after READY + GO slot=<n>
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_DLT=1 \
SIX_TILES=apps SIX_EVIDENCE=$PWD/evidence/re-swl-verify-2026-12-06/run1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
# guest (console), after the read-only media is mounted:
mount -t ext4 -o ro /dev/sda /mnt/swlmedia
/mnt/nac/nac_swl_verify /mnt/swlmedia/SWL/001315031692686757
```

**Markers to capture (pass/fail matrix):**

| marker | meaning |
|---|---|
| `MediaHeader verification status = 1` | official tree passes the shipped verifier (Fixture A benign oracle exists) |
| `MediaHeader verification status = 0` | fails; branch from the lines below |
| `Failed to read secure date and time` | **F3** (U2) |
| `rootCA found: /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem` then `CMS_verify failed using flags 8256` | **F5 with anchor present** → cert-chain/signature issue; the OpenSSL stack decides chain vs content |
| no `rootCA found:` / `CS CA Certificate not found!` | pre-CMS CA rejection (U1) |
| `CMS_verify failed using flags 8256` **without** a chain error but with `content verify error`/`digest failure` in the stack | confirms §5.4 on the shipped 1.0.2k |

Only after that run can P2 (a)/(b) be re-labelled; (c) crafted variants stay
out of scope for this lane.

---

## Appendix A — reproduction (read-only, host)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
sha256sum $R/usr/lib/libsecuUtils.so $R/usr/lib/libswlprodext.so $R/usr/bin/swl-manager

# call site + flags
objdump -d --start-address=0x3776f84c --stop-address=0x3776f880 \
  $R/usr/lib/libsecuUtils.so          # CMS_verify flags construction + call
objdump -d --start-address=0x12490 --stop-address=0x124bc \
  $R/usr/lib/libswlprodext.so         # 0x2000 caller flag

# PLT symbol resolution (avoids stale objdump labels)
python3 tools/re_elf.py dynsym $R/usr/lib/libsecuUtils.so 'CMS_verify'
# -> 0x3772ebb4

# official package signature (host OpenSSL; not the shipped verifier)
tar -xOf firmware/w4-44.07.33.32/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar \
  SWL/001315031692686757/MediaHeader/MediaVersion.ini > /tmp/mv.ini
sha256sum /tmp/mv.ini                 # ad322b19…
openssl cms -verify -noverify -binary -in /tmp/mv.ini -out /dev/null  # content verify error
openssl cms -cmsout -print -in /tmp/mv.ini | grep -A4 messageDigest
```

Cross-references: `notes/re/swl-verifier-recon.md` (2026-11-27, unchanged),
`notes/re/swl-verifier-fixtures.md` (2026-11-28, fixture plan — see §5.4 caveat),
`GOALS.md` §3 P2 row, `FIRMWARE.md` §1.
