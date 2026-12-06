# SWL / media update verifier — PSA-OVIP-G1 certificate chain (W36, 2026-12-06)

**Scope:** offline static RE of the shipped NAC W4 44.07.33.32 update verifier.
**Host:** owner-Mac class; no QEMU, no gate slot, no build, no guest run.
**Honesty:** `vehicle_tested=false`, `installable=false`. Nothing here is a
runtime observation. Addresses are ELF virtual addresses (vaddrs) in the shipped
artifacts. File offsets: `libswlprodext.so` vaddr == offset (first PT_LOAD at
va 0); `libsecuUtils.so` offset = vaddr − 0x37720000; `libPkiHelper.so`
offset = vaddr − 0x36400000.

---

## 0. Verdict (up front)

**The update verifier pins one 3-certificate chain, and its trust anchor is NOT
in the OTA image:**

```
Root CA  "PSA Peugeot Citroen - Vehicle Certification Authority - G1"
         /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem
         (ecryptfs, provisioned on the unit; bytes absent from the update/rootfs)
              |
              |  signs
              v
CS CA    "PSA - OVIP - Code signing - G1"          (CA:TRUE, pathlen:0)
         shipped in the update: SWL/<id>/Certificates/PSA-OVIP-CS-G1.crt
              |
              |  signs
              v
Leaf     "Continental / NAC / 1"                   (EKU e-mailProtection+codeSigning)
         embedded in SWL/<id>/MediaHeader/MediaVersion.ini (S/MIME/PKCS#7, 1 cert)
```

- **One chain, not two.** The media-header verifier (`SwlProdValidateMedia`) and
  the per-item / SWL verifier (`SwlProdValidateItem` → `dlsDecryptVerify` →
  `secVerifySignature`) both call the **same** `libsecuUtils.so`
  `secVerifySignature` → `0x377724fc` → CMS worker `0x3776f468`. No second root,
  no alternate CA and no compiled-in trust anchor exist in the shipped binaries.
- **Different intermediate source, same anchor.** The media-header path loads
  the CS CA from the update's `Certificates/` directory; the generic CMS path
  can take it from `[ca] csca` on EFS (`psaCS_CA.pem`) or from a 2-cert CMS
  message. Both then anchor at `[ca] cafile` = `psaRootCACert.pem`.
- **Root identity is a no-claim:** the root certificate bytes (serial, validity,
  signature) are not shipped in the OTA tar, in `rootfs-nand`, or in the
  emulator `rootfs-sd.img`. Only its subject CN, its key-id and the fact that it
  issues the CS CA and `PSA-OVIP-G1.crl` are pinned.
- **The shipped 44.07.33.32 `MediaVersion.ini` does not validate under host
  OpenSSL 4.1.1:** its CMS `messageDigest` (`d3687899…`) does not match the
  content part in any plausible S/MIME canonical form (e.g. raw part
  `e3a952b4…`, `4e111b18…`, `5be730d1…`, `1e4fa474…`). That is the known-broken
  official package (P2 case b). Firmware `libcrypto 1.0.2k` verdict is unobserved
  → **no-claim** (labelled in §8).

---

## 1. Artifacts and identities (SHA-256)

| Artifact | Path (in shipped rootfs / package) | SHA-256 |
|---|---|---|
| `libsecuUtils.so` (427 340 B) | `/usr/lib/libsecuUtils.so` | `952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485` |
| `libswlprodext.so` (142 568 B) | `/usr/lib/libswlprodext.so` | `545d757483780036733fd57de4a5dbddcb80fcad5ce61e280b7cf050574a5bd5` |
| `libPkiHelper.so` | `/usr/lib/libPkiHelper.so` | `3f992567af506ff830fe93f7c9de91ebdf1a756044198a9421e833926ea1067c` |
| `swl-manager` (625 424 B) | `/usr/bin/swl-manager` | `914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf` |
| OpenSSL config | `/usr/lib/ssl/openssl.cnf` | `395642be9a4fd2ae4a41d85c0af72e89cf2ee4e531aec172bf9a5ccd8c45102c` |
| `libcrypto.so.1.0.0` | `/lib/libcrypto.so.1.0.0` (OpenSSL 1.0.2k) | `8d74fa9d78f6e71febb4fcd0e34fba5e89c079254bae71dbc53e137314400074` |
| `MediaVersion.ini` (S/MIME) | `SWL/001315031692686757/MediaHeader/MediaVersion.ini` | `ad322b19b5ab5f479e6db3f41c41f29c2007f0cccfb5fae8d0013e808f0e1317` |
| `HashList.ini` | `SWL/001315031692686757/HashList.ini` | `4215b23fa1a94f373fa9b0e8b111d57478f72b757fff1f463f8037e1404a4b4b` (== signed `HashListChecksum`) |
| CS CA cert | `SWL/.../Certificates/PSA-OVIP-CS-G1.crt` | `271533746a08362401794474fe8e5ba4d77f47d5581e2b0b3e7031d77960cbfe` |
| CS CRL | `SWL/.../Certificates/PSA-OVIP-CS-G1.crl` | `330823b2abde8e5b1e7572414fa886d39c7a2701c7bbe0780038294dcb5bc178` |
| Root CRL | `SWL/.../Certificates/PSA-OVIP-G1.crl` | `3346a1e2c0bb1f6ef4319722cb288642e23b4bcd875645c2cfc1dbc108af12b5` |
| Leaf signer, DER | extracted from the MediaVersion CMS (1 cert) | `ca0c4f349f0bb18dfcd634dcecd25c6546c5b85ab91e31bd21af8d404f46f957` |

Firmware rootfs root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.
Update tree: `firmware/w4-44.07.33.32/extract/SWL/001315031692686757/`.

**REA evidence (identity / dependencies / exports):**

| Evidence id | Operation | Subject |
|---|---|---|
| `ev_6105ecdc2c93cb675dbdae8c8e1af43d35a44f37fb8ef302e4a059c30e4f09f6` | `inspect_elf_dependencies` | `libswlprodext.so` → needs `libsecuUtils.so`, `libPkiHelper.so`, `libcrypto.so.1.0.0` |
| `ev_8cd8646f9b216450e765091799f4765029c54afa0b31c034e75802322723afcd` | `inspect_elf_dependencies` | `libsecuUtils.so` |
| `ev_23b0dee30fc2f25e4917954a18fad0408dbd80a26bf97a2116b8df642df8bd03` | `inspect_native_exports` | `libsecuUtils.so` (`secVerifySignature` 0x377757b0, `secVerifySigAutoDetectIssuer` 0x37775a5c, `secInit` 0x3776d168, `pkim_caGetX509FromFile` 0x377549f8, `pkim_ctmVerifyCertificate` 0x37746900, `pkim_ctmVerifyCaCert` 0x37749e40, `secu_VerifyX509CertInChain` 0x3774a7d0) |
| `ev_1cd693d2dfad3508b1b2de5bb421b50f51ec30b6c11a1f791eae3440cfcaeaff` | `inspect_native_exports` | `libswlprodext.so` (`SwlProdValidateMedia` 0x11a9c, `SwlProdValidateItem` 0x14d44, `dlsGetCodeSigningCertAndCA` 0x173c4, `dlsImportCRL` 0x192f8, `dlsDecryptVerify` 0x1a45c) |
| `ev_1280581b7314d638013ce516a9abc5b35b08e2b4ca43f46ad88e89f593fc87c5` | `inspect_elf_dependencies` | `libPkiHelper.so` |
| `ev_2a219b44fcdcdb3a3efc27d3c21c2f59687dcb6932026dbecc9ca953dd37971e` | `inspect_elf_dependencies` | `swl-manager` → needs `libswlprodext.so` + `libcrypto/libssl 1.0.0` |

**Method note:** REA had no usable disassembler provider on this host (Ghidra
12.1.4 < required 12.2; IDA/Kuna unconfigured; Hopper missing). Instruction-level
work used the repo's standalone ARM32 decoder `tools/armdis.py` (read-only,
byte-level, literal-pool aware); every address below is re-checkable against the
SHA-256-pinned file.

---

## 2. The chain in detail (static parse of the shipped certs)

### 2.1 Root CA — trust anchor, **bytes not shipped**

| Field | Value | Source |
|---|---|---|
| Subject CN | `PSA Peugeot Citroen - Vehicle Certification Authority - G1` | issuer of `PSA-OVIP-CS-G1.crt`; also `strstr` constant at `libsecuUtils.so` 0x3777d014 compared at 0x3776bfa4 |
| Subject Key Identifier | `5D:B9:CF:8B:BF:E9:CC:BA:AB:48:1E:0C:F6:28:17:E4:BD:0C:89:B9` | AKI of `PSA-OVIP-CS-G1.crt` **and** AKI of `PSA-OVIP-G1.crl` |
| File | `/Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem` | `openssl.cnf` `[ca] cafile`; read by `dlsGetParamsFromOpenSSLConfig` (0x171d8) and by the EFS-side config loader (0x3776b558) |
| Serial / validity / key size / signature | **unknown** — no bytes in OTA tar, `rootfs-nand`, or `rootfs-sd.img` | grep of all three for PEM/DER cert and the CN string |

### 2.2 Intermediate — CS CA (shipped in the package)

`Certificates/PSA-OVIP-CS-G1.crt` (`27153374…`), PEM, 2 829 B:

| Field | Value |
|---|---|
| Subject | `C=FR, L=Paris, O=PSA Peugeot Citroen, OU=Certificate Authorities, OU=(c) PSA Peugeot Citroen - For authorized use only, OU=0002 319187308, CN=PSA - OVIP - Code signing - G1` |
| Issuer | `…, CN=PSA Peugeot Citroen - Vehicle Certification Authority - G1` |
| Serial | `3` (`0x03`) |
| Validity | `Jan 20 15:42:36 2014 GMT` → `Dec 31 15:24:38 2060 GMT` |
| Public key | RSA 4096-bit |
| Signature algorithm | `sha256WithRSAEncryption` |
| Basic Constraints | critical, `CA:TRUE, pathlen:0` |
| Key Usage | critical, `Certificate Sign, CRL Sign` |
| SKI / AKI | `AF:3B:43:A2:F8:8F:63:3F:A8:8E:15:88:FE:53:1A:91:85:1F:62:6F` / `5D:B9:CF:8B:…:B9` (root) |
| CRL DP | `http://pki.p3cs.com/PSA-OVIP-G1.crl` |
| AIA caIssuers | `http://pki.p3cs.com/PSA-OVIP-G1.crt` |
| Policy | `1.2.250.1.23.10000.2.1.1` (`PSA Peugeot Citroen - Vehicle Certification Authority - G1 Certificate policy`) |

### 2.3 Leaf — signer of `MediaVersion.ini` (embedded in the CMS)

DER `ca0c4f34…`, extracted from the S/MIME message (exactly **1** cert; a 2-cert
variant is handled by separate code, see §4):

| Field | Value |
|---|---|
| Subject | `C=FR, L=Paris, O=PSA Peugeot Citroen, OU=Open Vehicle Infotainment Platform, OU=(c) PSA Peugeot Citroen - For authorized use only, CN=Continental / NAC / 1` |
| Issuer | `…, CN=PSA - OVIP - Code signing - G1` |
| Serial | `249E3D5346ADB252C70F7CBE9CE0870F7A11D661` |
| Validity | `Nov 18 17:07:52 2025 GMT` → `Nov 18 17:07:52 2028 GMT` |
| Public key | RSA 2048-bit |
| Signature algorithm | `sha256WithRSAEncryption` |
| Key Usage | critical, `Digital Signature` |
| Extended Key Usage | `E-mail Protection, Code Signing` |
| Basic Constraints | **absent** (no `CA:FALSE` extension) |
| SKI / AKI | `B0:BC:D7:22:D9:75:1E:7F:37:AE:C2:BA:F5:8B:23:86:72:D8:52:1A` / `AF:3B:43:A2:…:6F` (CS CA) |
| CRL DP | `http://pki.p3cs.com/PSA-OVIP-CS-G1.crl` |
| Policy | `1.2.250.1.23.10000.2.1.3` (`PSA - OVIP - Code signing - G1 Certificate policy`) |

The chain links are exact: leaf AKI = CS-CA SKI (`AF3B…`), CS-CA AKI = root SKI
(`5DB9…`), and both CRLs carry the matching AKIs.

### 2.4 CRLs shipped in the package

| File | Issuer | AKI | CRL number | Last / next update | Revoked |
|---|---|---|---|---|---|
| `PSA-OVIP-CS-G1.crl` (`330823b2…`) | `CN=PSA - OVIP - Code signing - G1` | `AF3B…` | 11272 | 2026-10-20 → 2027-10-20 | none |
| `PSA-OVIP-G1.crl` (`3346a1e2…`) | `CN=PSA Peugeot Citroen - Vehicle Certification Authority - G1` | `5DB9…` | 11 | 2020-06-04 → 2028-06-02 | none |

The CS-CRL signature verifies against the CS CA (`openssl crl -verify -CAfile
PSA-OVIP-CS-G1.crt` → `verify OK`). The root CRL cannot be verified offline
(root bytes unavailable) → no-claim.

---

## 3. Trust store location (the important finding)

`/usr/lib/ssl/openssl.cnf` (`395642be…`) is the only OpenSSL config in the
rootfs. Its relevant content:

```ini
dir      = /Data/mnt-wt/public/efs

[ ca ]
cafile  = $dir/SecurityFwkInstaller/ca/psaRootCACert.pem
icca    = $dir/SecurityFwkInstaller/ca/psaIC_CA.pem
ecca    = $dir/SecurityFwkInstaller/ca/psaEC_CA.pem
csca    = $dir/SecurityFwkInstaller/ca/psaCS_CA.pem
crl_dir = $dir/crl
cea_crl = $dir/cea_crl
root_crl = $cea_crl/rootCrl.crl
icCaCrl  = $cea_crl/icCaCrl.crl
ecCaCrl  = $cea_crl/ecCaCrl.crl
csCaCrl  = $cea_crl/csCaCrl.crl

[ oip_device ]
cert = $dir/certs/ovip_cert.pem
private_key = $dir/SecurityFwkInstaller/keys/ovip_rsa_2048.key
```

Observations:

- `/Data/mnt-wt/public/efs` is an **ecryptfs** mount over
  `/Data/mnt-wt/public/.efs`, key from `keyprovider.service`
  (`Data-mnt\x2dwt-public-efs.mount`). The update image only creates the empty
  directory `Data/mnt-wt/public/efs`; the CA/CRL files are provisioned at
  manufacture / by the EFS validation flow (`efsValidator`, `ssw_efsck`).
- `usr/lib/ssl/certs` and `usr/lib/ssl/private` are **empty** in the rootfs.
- A second, unrelated consumer uses `/Data/mnt-c/public/efs/…` (WebBrowser
  `NetworkPlugin` in `usr/share/brw/uid0bcid*.ini`); the SWL verifier uses
  `mnt-wt`.
- The verifier's own config reads were pinned by disassembly
  (`ssw_readCfgFile` → `sfi_ReadCnfValue("/usr/lib/ssl/openssl.cnf", section,
  key, out, 0x64)`):
  `dir` (default section), `ca.csca`, `ca.icca`, `ca.ecca`, `ca.csCaCrl`,
  `ca.icCaCrl`, `ca.ecCaCrl`, `oip_device.private_key`, `oip_device.cert`,
  `ca.cafile`, `ca.root_crl`, `ca.crl_dir`, `ca.cea_crl`.
  (`libswlprodext`'s own reader `dlsGetParamsFromOpenSSLConfig` reads `dir`,
  `ca.crl_dir`, `oip_device.cert`, `oip_device.private_key`, `ca.cafile` via
  `NCONF_get_string`.)

**Consequence:** a naked OTA image cannot supply its own trust anchor. Update
verification therefore depends on the unit's EFS state, not just on the package.

---

## 4. Call sites and verification order (addresses in the SHA-256-pinned files)

### 4.1 Entry points

`swl-manager` (`914ba876…`) imports and calls `libswlprodext.so` (REA
`ev_2a219b44…`):

| swl-manager call site | Callee |
|---|---|
| 0x022d10, 0x045008, 0x045d60 | `SwlProdValidateMedia` |
| 0x018484, 0x01e420 | `SwlProdValidateItem` |
| 0x045d78 | `SwlProdGetMediaVersion` |

`libswlprodext.so` (`545d7574…`):

| vaddr | Function | Role |
|---|---|---|
| 0x11a9c | `SwlProdValidateMedia` | media-header verifier |
| 0x14d44 | `SwlProdValidateItem` | per-item verifier |
| 0x173c4 | `dlsGetCodeSigningCertAndCA` | extract CMS leaf; locate/validate CS CA |
| 0x192f8 | `dlsImportCRL` | import package `Certificates/*.crl` into CRL storage |
| 0x1a45c / 0x19bfc | `dlsDecryptVerify` / `dlsVerifyDecrypt` | detached CMS verify for items |
| 0x16c8c | `dlsGetParamsFromOpenSSLConfig` | read `openssl.cnf` (NCONF) |
| 0x1106c | local item-validate wrapper | calls `dlsDecryptVerify` (0x110f0) |

`libsecuUtils.so` (`952dbf6e…`):

| vaddr | Function / call | Role |
|---|---|---|
| 0x377757b0 | `secVerifySignature` (exported) | public verify entry |
| 0x377724fc | local resource-prep (store assembly) | extracts CMS cert(s), builds `X509_STORE`, selects CA/CRL paths |
| 0x3776f468 | CMS worker (local, 0x117c B) | secure time + CMS_verify + CA checks |
| **0x3776f874** | **`bl CMS_verify@plt`** | the **only** `CMS_verify` call site in the library |
| 0x3776f7c8 / 0x3776f7d4 | `X509_STORE_set_flags(4)` / `(8)` | `CRL_CHECK` / `CRL_CHECK_ALL` |
| 0x3776f7bc | `X509_STORE_set_verify_cb(pkim_crlVerifyErrorCb)` | CRL/expiry error mapping |
| 0x3776f8cc | `pkim_caGetX509FromFile` | load root/CA cert file |
| 0x3776fec8 | `pkim_ctmVerifyCaCert` | verify CA against root + CRLs |
| 0x37775a5c | `secVerifySigAutoDetectIssuer` (exported) | 2-cert / issuer-auto-detect CMS path |
| 0x3776d168 | `secInit` → `OPENSSL_config(NULL)`, `pkim_ctmMgrInit`, `pkim_crlMgrInit` | global init |
| 0x3776b32c | local config loader → 12× `ssw_readCfgFile` (0x3776b450…0x3776b5c0) | EFS paths, CA/CRL trees |
| 0x3776bf94 | local CRL-path-by-CN (called by `ssw_GetCrlPathInStorage*` 0x37776f4c / 0x3777718c) | root-CN match `PSA Peugeot Citroen - Vehicle Certification Authority` |
| 0x37746900 | `pkim_ctmVerifyCertificate` | chain verify with per-cert CRL lookup (`ssw_GetCrlPathInStorageForCert` 0x37746ccc → `pkim_crlGetX509CrlFromFile` 0x37746cd8) |
| 0x3774a7d0 | `secu_VerifyX509CertInChain` | `X509_STORE_CTX_set_time` → `X509_verify_cert` (0x3774aa44) |
| 0x37749e40 | `pkim_ctmVerifyCaCert` | `X509_STORE_new` + `X509_STORE_load_locations` + `X509_STORE_CTX_init` + `X509_STORE_CTX_set_flags` |

`libPkiHelper.so` (`3f992567…`):

| vaddr | Function | Role |
|---|---|---|
| 0x36400fcc | `pki_GetPkiTree` | HW/brand → PKI tree (`EUROPE`/`CAPSA`/`DPCA`/AIO) |
| 0x364014ac | `pki_ValidateCommonName` | CN → tree via `ERG_OVIP_SSW_PKI_MODE` (prod vs `PP - …`) |

### 4.2 Exact order in `SwlProdValidateMedia` (0x11a9c)

1. Build `…/Certificates/` and `…/MediaHeader/MediaVersion.ini`
   (strings at 0x1f408 / 0x1f444).
2. **`dlsGetCodeSigningCertAndCA` @0x11f58** — parse the S/MIME CMS of
   `MediaVersion.ini`: `SMIME_read_CMS` (0x1749c) → `CMS_get1_certs` (0x174a8)
   → signer leaf. Validate signer subject CN contains
   `"Continental / NAC /"` (0x17560 `memmem`). Scan `Certificates/`
   (`opendir` 0x17608 / `readdir` 0x17680) → load CA PEM
   (`PEM_read_bio_X509` 0x17b1c) → `pki_ValidateCommonName` 0x17b3c →
   **`pkim_ctmVerifyCertificate` @0x17b94** against root/CRLs.
3. **`dlsImportCRL` @0x12464** — `pkim_crlMgrInit` 0x19338, read config
   0x19374, iterate `Certificates/` and **`pkim_crlCopyToStore` @0x19664**
   for every CRL (this is where `PSA-OVIP-CS-G1.crl` and `PSA-OVIP-G1.crl` land
   in CRL storage).
4. `secInit` @0x12480 → **`secVerifySignature` @0x124b8** → `secDeinit`
   @0x124ec.
5. `secVerifySignature` → local prep **0x377724fc** → CMS worker
   **0x3776f468**.

### 4.3 What the CMS worker does (0x3776f468)

1. `BIO_new_file` + `SMIME_read_CMS` on the signed file (0x3776f4b4 /
   0x3776f4c8); `BIO_new_file` on the detached content (0x3776f4e0).
2. `pkim_crlGetSecureTime` (0x3776f4f8) — secure time source
   (`ERG_OVIP_SECURE_DATE_AND_TIME` / `SecureDateAndTime`).
3. `X509_VERIFY_PARAM_new` (0x3776f780), `pkim_crlInitTimeOffset` (0x3776f794),
   `X509_VERIFY_PARAM_set_time` (0x3776f7a0), `X509_STORE_set1_param`
   (0x3776f7ac), `X509_STORE_set_verify_cb(pkim_crlVerifyErrorCb)`
   (0x3776f7bc), **`X509_STORE_set_flags(4)` (0x3776f7c8)**,
   **`X509_STORE_set_flags(8)` (0x3776f7d4)** →
   `CRL_CHECK | CRL_CHECK_ALL`.
4. **`CMS_verify` (0x3776f874)** with the register setup at 0x3776f850–0x3776f870:
   - `r0` = CMS content, `r1` = **0** (no extra cert stack),
   - `r2` = `X509_STORE*` at `[ctx+0x10]` (root + CAs + CRLs),
   - `r3` = detached content BIO,
   - stack `[sp]` = output BIO, `[sp+4]` = **flags = `[ctx+0x20] | 0x40`**.
   0x40 is `CMS_NOVERIFY` in OpenSSL 1.0.2 (`libcrypto.so.1.0.0` is
   `OpenSSL 1.0.2k`): CMS checks the signature/signed attributes but does
   **not** do the signer certificate chain check; the chain/CRL check is done
   by the app's own `X509_verify_cert` paths (`pkim_ctmVerifyCertificate`,
   `pkim_ctmVerifyCaCert`, `secu_VerifyX509CertInChain`).
5. `ssw_PrintLastSSLError` (0x3776f8a8) on failure → prints
   **`CMS_verify failed using flags <N>`**; the `<N>` is the same OR-0x40 value
   (so a runtime capture should show at least `64`).
6. `pkim_crlGetSecureTime` (0x3776f8b8) → **`pkim_caGetX509FromFile` @0x3776f8cc**
   (loads the CA/root file path supplied by the caller) → expiry via
   `X509_cmp_time` (0x3776f8f8) → **`pkim_ctmVerifyCaCert` @0x3776fec8**.
7. Certificate expiry / revocation errors are mapped by
   `pkim_crlVerifyErrorCb` (`ssw_mapCertError`, `ssw_getCertExpiredErr`,
   `ssw_getCrlExpiredErr`, `ssw_getCrlMissingErr`), with the exact strings
   `Certificate is expired`, `Cannot obtain secure time, unable to verify
   certificate file!`, `CRL was issued by RootCA.`,
   `CRL was not issued by RootCA. Verifying with certificates in: `.

### 4.4 2-certificate CMS variant

The prep function 0x377724fc contains both certificate-count branches; the
exported `secVerifySigAutoDetectIssuer` (0x37775a5c) is a second entry that also
parses the CMS and calls the same worker (0x3776f468) at 0x37775c5c:

- 1 cert: `Only the usecase containing 1 certificate is valid! Number of
  certificates found in CMS file: ` (libsecuUtils 0x37781e54).
- 2 certs: `Found 2 certificates in CMS message. Try to find which is the
  intermediate CA!` (0x3778207c, referenced at 0x37774e84); the code compares
  subject/issuer CNs, extracts the CA to `/tmp/intermCACert.crt_XXXXXX` or
  `/tmp/localIntermCert_XXXXXX`, and loads the matching CA/CRL from the EFS
  PKI tree (`pkim_crlGetCrlPathForIssuer`, `pkim_crlAddCrlToStore`,
  `X509_STORE_add_cert`, `X509_STORE_add_crl`).

The shipped 44.07.33.32 `MediaVersion.ini` is the **1-cert** case, so its
intermediate is the package's `PSA-OVIP-CS-G1.crt`, not an embedded CA.

### 4.5 PKI tree / CN mapping

- `pki_GetPkiTree` (0x36400fcc) selects the brand/HW tree
  (`EUROPE`, `CAPSA`, `DPCA`, `AIO`) from `scGetHwConfig`/`scGetBrand`.
- `pki_ValidateCommonName` (0x364014ac) validates the certificate CN against
  the CN families below and reads `ERG_OVIP_SSW_PKI_MODE` (prod vs `PP - …`):

| CN family (prod) | OVIP role → `[ca]` key |
|---|---|
| `PSA - OVIP - Code signing` | code-signing CA (`csca`) |
| `PSA - OVIP - Embedded component` | embedded CA (`ecca`) |
| `PSA - OVIP - Infrastructure component` | infrastructure CA (`icca`) |
| `PP - PSA …`, `CAPSA …`, `DPCA …` | pre-prod / brand variants |

- Inside `libsecuUtils.so`, the local CN→CA/CRL path selectors
  (`ssw_getTreeFromCN`, `ssw_getIntermCaForTree`, `ssw_getCrlPathForCN`, reached
  through the 0x3776c58c/0x3776c6a8/0x3776c8e0 helpers) choose the
  `csca`/`icca`/`ecca` file and the matching `csCaCrl`/`icCaCrl`/`ecCaCrl`.
  (Function names are the shipped DLT/string names; the local bodies are
  stripped, so the mapping is inferred from the CN strings and the config
  keys they are paired with.)

---

## 5. What the SWL verifier vs the media verifier pin

| | Media-header verifier | SWL / per-item verifier |
|---|---|---|
| Entry | `SwlProdValidateMedia` 0x11a9c | `SwlProdValidateItem` 0x14d44 → 0x1106c → `dlsDecryptVerify` 0x1a45c |
| CMS leaf | signer embedded in `MediaVersion.ini` | signer embedded in each detached CMS item |
| Intermediate source | **`Certificates/PSA-OVIP-CS-G1.crt` from the update** (scanned dir) | **`[ca] csca` = EFS `psaCS_CA.pem`** (config key read by 0x3776b32c; tree selector 0x3776c6a8), or an intermediate carried in a 2-cert CMS (inference, see §7.6) |
| Root source | **`[ca] cafile` = EFS `psaRootCACert.pem`** | **same** |
| CRLs | package `Certificates/*.crl` imported by `dlsImportCRL`, plus EFS `csCaCrl`/`root_crl` | same storage |
| Crypto | `CMS_verify` + `pkim_ctmVerifyCertificate`/`pkim_ctmVerifyCaCert` | `secVerifySignature` → same CMS worker |
| Verdict | **same trust anchor and same pinning logic; no separate root** | |

So the answer to "which chain does each pin" is: **the same root, the same
code-signing tree (CSCA), and the same CRL storage**. The only divergence is
where the intermediate cert object comes from (package file vs EFS `csca`).

---

## 6. Observations

1. The only `CMS_verify` call site in `libsecuUtils.so` is 0x3776f874, with
   `flags = ctx_flags | 0x40` (`CMS_NOVERIFY`).  (Observed: disassembly.)
2. `X509_STORE_set_flags` is called with `4` then `8` immediately before
   `CMS_verify` (0x3776f7c8 / 0x3776f7d4) → `CRL_CHECK | CRL_CHECK_ALL`.
   (Observed.)
3. The verifier reads `/usr/lib/ssl/openssl.cnf`, `dir` (default section) and
   `[ca]`/`[oip_device]` keys; `dir` = `/Data/mnt-wt/public/efs`, `cafile` =
   `$dir/SecurityFwkInstaller/ca/psaRootCACert.pem`, `csca` =
   `$dir/SecurityFwkInstaller/ca/psaCS_CA.pem`, CRLs under `$dir/cea_crl/`.
   (Observed: literals + NCONF calls.)
4. `libswlprodext.so` DT_NEEDED contains `libsecuUtils.so` and
   `libPkiHelper.so`; `swl-manager` DT_NEEDED contains `libswlprodext.so`.
   (Observed: REA `ev_6105ecdc…`, `ev_2a219b44…`.)
5. The package's CS CA is `CA:TRUE, pathlen:0`, RSA-4096/SHA-256, valid
   2014→2060; the leaf is RSA-2048/SHA-256, valid 2025-11-18→2028-11-18, no
   BasicConstraints, EKU emailProtection+codeSigning; the leaf's issuer and
   AKI match the CS CA exactly. (Observed: `openssl x509 -text`.)
6. The package's CS CRL is signed by the CS CA (`openssl crl -verify` → OK),
   has no revoked entries, and is current (next update 2027-10-20). The root
   CRL is issued by the root CN with AKI `5DB9…`, no revoked entries, next
   update 2028-06-02. (Observed.)
7. `HashList.ini`'s SHA-256 equals the `HashListChecksum` printed in
   `MediaVersion.ini` (`4215b23f…`), so the hash list is internally consistent.
   (Observed.)
8. Host OpenSSL 4.1.1 `cms -verify -noverify` on the shipped
   `MediaVersion.ini` fails at `CMS_SignerInfo_verify_ex` (digest failure); the
   signed `messageDigest` is `d3687899…`, while the content part hashes to
   `e3a952b4…` raw (and `4e111b18…`/`5be730d1…`/`1e4fa474…` for the obvious
   canonicalizations). (Observed; see no-claim 8.)
9. No `X509_STORE_CTX_set_purpose` / `X509_VERIFY_PARAM_set_purpose` import
   exists in `libsecuUtils.so` or `libswlprodext.so`; the leaf's EKU is present
   but is not gated by an explicit purpose in the traced calls. (Observed
   imports; bounded to these two libraries.)
10. The leaf has no Basic Constraints extension (no `CA:FALSE`). (Observed.)

## 7. Inferences (not directly proven)

1. The root CA file holds the self-signed certificate whose subject is
   `PSA Peugeot Citroen - Vehicle Certification Authority - G1` and whose SKI is
   `5DB9…`; this is inferred from the CS-CA issuer/AKI and the root-CRL
   issuer/AKI. Self-signedness itself is **not** observed.
2. The 0x40 bit in the CMS flags is `CMS_NOVERIFY` because the shipped
   `libcrypto.so.1.0.0` reports `OpenSSL 1.0.2k` and 0x40 is that constant in
   OpenSSL 1.0.2's `cms.h`; the numeric OR is observed, the name is the
   well-known mapping.
3. Because `CMS_NOVERIFY` skips the signer chain inside CMS, the leaf's trust
   binding is intended to be the separate `pkim_ctmVerifyCertificate` /
   `pkim_ctmVerifyCaCert` path; the exact cert passed in `r0`/`r1` at
   `pkim_ctmVerifyCertificate` (0x17b94) was not fully register-traced beyond
   the CA load and stack push, so "leaf is verified against the CS CA" is an
   inference, not a proven fact.
4. The two CRLs are intended to be used as: CS-CRL for the leaf (issuer = CS
   CA) and root-CRL for the CS CA (issuer = root), because
   `pkim_ctmVerifyCertificate` resolves a CRL per certificate by issuer CN
   (`ssw_GetCrlPathInStorageForCert` → `pkim_crlGetX509CrlFromFile`).
5. The absence of the root cert from the OTA image means a fresh unit's EFS (or
   a factory provisioning step) is required before update verification can
   succeed. This is the natural reading of the paths and the empty EFS staging
   dir, but the emulator's runtime EFS contents were not observed.
6. The generic SWL path uses the EFS `csca` (`psaCS_CA.pem`) rather than the
   media's `Certificates/PSA-OVIP-CS-G1.crt`: this follows from the `[ca] csca`
   key being read by the config loader (0x3776b32c) and the tree selector
   (0x3776c6a8) choosing a CA path per CN, but the exact pointer flow into
   `pkim_caGetX509FromFile` was not register-traced end to end.

## 8. No-claim (explicit)

1. **Root CA bytes / serial / validity / signature** — not present in the OTA
   tar, `rootfs-nand` (`Data/mnt-wt/public/efs` empty) or `rootfs-sd.img`:
   no PEM certificate was found in any of them, and no DER/immediate byte
   sequence bearing the CN `Vehicle Certification Authority` was found outside
   the code/compare strings themselves. The EFS is ecryptfs and was not
   unlocked/read offline.
2. **Firmware-side CMS verdict on 44.07.33.32** — host OpenSSL 4.1.1 fails the
   signature; the shipped verifier uses OpenSSL 1.0.2k and was not run. The
   digest mismatch is observed, but the exact firmware error line is not.
3. **Runtime flags value** — the exact `CMS_verify failed using flags <N>` value
   (predicted to include 64) is not observed; no QEMU/package drive was done.
4. **Exact cert object passed to `pkim_ctmVerifyCertificate` at 0x17b94** — not
   fully register-traced; see inference 3.
5. **Whether EFS `psaCS_CA.pem` is byte-identical to the package's
   `PSA-OVIP-CS-G1.crt`** — subject/G1 name matches; bytes unobserved.
6. **Whether the root CN string match at 0x3776bf94 is a full-DN comparison or
   a prefix** — `strstr` on `PSA Peugeot Citroen - Vehicle Certification
   Authority` (no ` - G1`) is observed; the caller's full-DN handling was not
   exhaustively traced.
7. **CarEasyApps** — `libCeaOvipSecurityProvider.so.1.0.0` also imports
   `secVerifySigAutoDetectIssuer`/`secSignFile`; its chain was not analysed
   (out of this lane's scope).
8. **S/MIME canonicalization** — the host digest mismatch could be affected by
   line-ending canonicalization differences between OpenSSL 4.1.1 and 1.0.2k;
   the raw content digest does not match the signed digest, but the definitive
   firmware verdict remains open.

## 9. Single next observation that moves the parent blocker

**One stock-lane boot (no package needed), then read the EFS trust store:**

```sh
ls -l /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/ \
      /Data/mnt-wt/public/efs/cea_crl/ /Data/mnt-wt/public/efs/crl/
sha256sum /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem \
          /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaCS_CA.pem
openssl x509 -in /Data/mnt-wt/public/efs/SecurityFwkInstaller/ca/psaRootCACert.pem \
      -noout -subject -issuer -serial -dates -fingerprint -sha256
```

Outcome A: files exist → the root identity no-claim closes (hash/serial), and
the QEMU lane can verify packages. Outcome B: files absent/unreadable → the
verifier necessarily fails before any signature logic (`Cannot obtain secure
time…` or `Error loading the CA file or directory`), which explains the broken
package behaviour without any CMS defect.

The second observation (only if the package verdict is still open) is a runtime
drive of `swl-manager` on the stock lane with the official package and a capture
of the exact `CMS_verify failed using flags <N>` / `MediaHeader verification
status = %d` lines.

---

## 10. Reproduction (offline, read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
sha256sum $R/usr/lib/libsecuUtils.so $R/usr/lib/libswlprodext.so \
          $R/usr/lib/libPkiHelper.so $R/usr/bin/swl-manager \
          $R/usr/lib/ssl/openssl.cnf
# certificate chain (package is read-only input)
C=firmware/w4-44.07.33.32/extract/SWL/001315031692686757
openssl x509 -in $C/Certificates/PSA-OVIP-CS-G1.crt -noout -text
openssl crl  -in $C/Certificates/PSA-OVIP-CS-G1.crl -noout -text
openssl crl  -in $C/Certificates/PSA-OVIP-G1.crl    -noout -text
# leaf extraction (writes only to a temp dir, never to the shipped tree)
openssl cms -verify -noverify -inform SMIME -in $C/MediaHeader/MediaVersion.ini \
        -certsout /tmp/allcerts.pem -out /dev/null
openssl x509 -in /tmp/allcerts.pem -noout -subject -issuer -serial -dates
# address-level check (repo helper, read-only)
python3 tools/armdis.py $R/usr/lib/libsecuUtils.so 0x3776f468 0x3776fa00 --symbols
python3 tools/armdis.py $R/usr/lib/libswlprodext.so 0x16c8c 0x173c4 --symbols
```

**Safety:** no shipped byte was written; the package and rootfs were opened
read-only; no QEMU, no gate slot, no build. `vehicle_tested=false`,
`installable=false`.
