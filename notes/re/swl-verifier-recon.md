# SWL update-verifier recon (T-VERIFY-1, offline seed)

**Session:** vibe-cloud 2026-11-27 · **Scope:** static strings/symbol recon of
the shipped update-package verifier, extracted read-only from the emulator
rootfs. No runtime observation yet; all addresses are static ELF offsets.

Artifacts (extracted with `debugfs` from
`firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img`, read-only):

| file | path in rootfs | SHA-256 |
|---|---|---|
| swl-manager | `/usr/bin/swl-manager` (625 424 B) | `914ba876e10ea970082966611c6e345109fd7a74f663a1d7e676b832a69244cf` |
| libsecuUtils | `/usr/lib/libsecuUtils.so` (427 340 B) | `952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485` |
| ProdSwlUtils | `/usr/bin/ProdSwlUtils` (27 232 B) | `2e59cbc1ea95ced84e4851e997ed8ea11be1e9f4c6297a88fd6f6684e2868a85` |

## Observations (exact, reproducible offline)

`strings -a swl-manager | grep -i 'MediaVersion\|HashList\|CMS\|verif'`:
- `HashList.ini`, `HashList file not available!`, `dlsLoadHashListDict`
- `SwlProdGetMediaVersion`, `productMediaVersion`,
  `dlpUpdateInstalledMediaVersions`
- `Source changed, starting verification..`,
  `Image flashed and verified:`,
  `Err @ Invalid signature TOC entry length`,
  `Err @ Try to get signature from invalid section`, `getNextSignature`
  → the swl-manager itself parses the package TOC/sections and drives the
  signature walk; MediaVersion/HashList parsing happens in-proc.

`libsecuUtils.so` imports (dynamic symbols, `nm -D`):
`CMS_verify`, `CMS_sign`, `CMS_decrypt`, `CMS_decrypt_set1_pkey`,
`CMS_get0_SignerInfos`, `CMS_get1_certs`, `CMS_ContentInfo_free`,
`CMS_signed_get_attr{,_by_NID}`, `d2i_X509_bio`, `d2i_X509_CRL_bio`.
Exported verify-side symbols include `secu_VerifyX509CertInChain`,
`pkim_ctmVerifyCertificate`, `pkim_ctmVerifyCaCert`, `pkim_crlVerifyErrorCb`,
`secVerifySigAutoDetectIssuer`.

Useful strings in `libsecuUtils.so`:
- **`CMS_verify failed using flags `** — the flags are printed on the error
  path, so a runtime observation of the exact `CMS_verify` flag set is
  directly available from the console/DLT once a package is fed (this is the
  public issue-#2 claim; the flag print gives us the oracle without RE).
- `Call default X509 verify function...`,
  `Cannot obtain secure time, unable to verify certificate file!`,
  `ERG_OIP_SECURITY_CRYPTOKEY` / `ERG_OIP_SECURITY_CRYPTOKEY_NAME`
  (crypto key material via persistence),
  `ERG_OVIP_SECURE_DATE_AND_TIME` (secure-time dependency — ties to
  `/usr/bin/SecureDateAndTime`),
  `/com/contiautomotive/security/LifeCycleConsumer` (D-Bus consumer API),
  `CRL was not issued by RootCA. Verifying with certificates in: `.

## Plan for T-VERIFY-1 (runtime half, local agent)

1. Boot the stock lane; confirm `swl-manager` runs / is reachable
   (`systemctl`-equivalent OVIP service list, or invoke `/usr/bin/swl-manager`
   with `--help` on the guest console — record actual usage lines).
2. Benign oracle first: point it at the currently-official CloudFront package
   reported to fail cert validation, expect
   `CMS_verify failed using flags <N>` + the "Version not compatible"
   UX string; record `N`.
3. Craft variants: re-zip/repack the official package with a modified
   MediaVersion.ini (value-only change) and observe which stage fails
   (hash list entry vs CMS) — never modify shipped bytes, only our own
   crafted package copies on a snapshot=on disk.
4. If deeper call-site mapping is needed: REA/decompile
   `secVerifySigAutoDetectIssuer` + the `getNextSignature` walk in
   `swl-manager` (static offsets above; addresses move per-build — re-record
   with SHA-256 pins from this note).

Out of scope: any attempt to forge signatures for on-car install;
`installable=false` stands. This lane is verifier-observation only.
