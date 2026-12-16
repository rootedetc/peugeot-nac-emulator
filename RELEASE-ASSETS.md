# RELEASE-ASSETS — private `boot-assets` release

Private release: <https://github.com/rootedetc/peugeot-nac-emulator/releases/tag/boot-assets>

It contains the owner-provided boot subset and the Linux Zig toolchain, so a
remote runner needs no mount and no ziglang.org download:

| Asset | Size | SHA-256 |
|---|---:|---|
| `nac-boot-bundle.tar.zst` | 259 MB | `0a4931f94a45afe63938f5788f56b82aebcd6cb3b8389548de6f3843789ecd6e` |
| `rt.cpio.gz` | 47 MB | `476c38047ccb3f06d04cdee31aba1b6135ca9e2a5108b7746388d8723a9f0853` |
| `rt-stock.cpio.gz` | 2.2 MB | `b94e9135f770b880c06004ad7de91ac513c38a72683de9ec8519b34a33453730` |
| `zig-x86_64-linux-0.14.1.tar.xz` | 47 MB | `24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c` |
| `zig-aarch64-linux-0.14.1.tar.xz` | 43 MB | `f7a654acc967864f7a050ddacfaa778c7504a0eca8d2b678839c21eea47c992b` |

The bundle contains: `rootfs-sd.img`, `zImage`, `board-rt.dtb`,
`board-headless.dtb`, the stock initramfs, `busybox`/`libc`/`libdl`/`libdbus`,
the small `readwrite-data`/app-data tars, and the pre-extracted Pixel/Pixel_hd
assets. It does **not** contain the 13 GB source tree or the 800 MB universe
tars.

`rt.cpio.gz` / `rt-stock.cpio.gz` are the **prebuilt initrds** built from this
repo's guest sources; using them skips the Zig build (`--skip-build`).

## Remote commands

```sh
# authenticated as rootedetc (or a token with repo access)
gh release download boot-assets -R rootedetc/peugeot-nac-emulator   # all assets
tools/fetch_boot_bundle.sh                                        # bundle only + verify/unpack
tools/fetch_prebuilt_initrd.sh                                    # prebuilt rt*.cpio.gz + verify
tools/setup_remote.sh                                             # Zig from release, Python deps
sh tools/qemu_gate.sh ./run-real.sh                               # macOS, with the staged prebuilt initrds
```

`tools/fetch_boot_bundle.sh` verifies the bundle SHA-256 by default
(`NAC_BOOT_SHA256` overrides). `tools/setup_remote.sh` tries the release Zig
asset first, then ziglang.org.
For an Ubuntu source rebuild, the patched native QEMU and the separate stock
initrd, see [Linux x86_64 build and boot](ASSETS.md#linux-x86_64-build-and-boot).

## QEMU

QEMU is **not** in the release. Options:

- an environment image with `qemu-system-arm` preinstalled (best);
- `tools/install_qemu_local.sh` — no-sudo `.deb` extraction into
  `~/.local/qemu` (works only if the base has apt lists and the needed libs);
- set `NAC_QEMU=/path/to/qemu-system-arm`.

If none is possible, the remote agent cannot boot; it should do host-only work
(T0/T1) and leave boots to the owner.

## Privacy

The bundle contains a proprietary Peugeot firmware subset. The release is
private; do not redistribute, mirror, or make it public.
