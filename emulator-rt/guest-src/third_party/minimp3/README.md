# minimp3 (vendored)

Single-header MPEG audio decoder used by `nac_mp3_decode.c`, the guest-side
`nac-mp3-decode` staged by the native-audio overlay.

| Field | Value |
|---|---|
| Upstream | https://github.com/lieff/minimp3 |
| Pinned commit | `1e6bba12c4e0a9dbe6f6df3f2b63948afd408a13` |
| Files | `minimp3.h` (SHA-256 `4cad6217a2aacbe0a0b3daef92832dc8b3c9157fead653b22d8e725708fb49a1`), `LICENSE` |
| License | CC0 1.0 (public domain dedication); see `LICENSE` |
| Local modification | none — `minimp3.h` is byte-identical to upstream at the pinned commit |

The header is vendored instead of fetched at build time so a clean checkout
builds `nac-mp3-decode` offline with the repo's pinned Zig toolchain.
