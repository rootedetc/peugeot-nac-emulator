# W83 experimental FilterBlit comparison

One gated slot 3 snapshot run of dec5ea870994964c7a31489f95ad43662a0c4f18 passed the native P0 witness. The same-slot [baseline](../w83-clip-abi-2026-12-15/README.md) on c3cf401a used temporary ABI logging and failed. Both used the same probe.py from that directory and the same click at (109,142). Timing and instrumentation differ. The comparison combines relative damage with an experimental exception for completely disjoint engine clips. It cannot isolate either change or establish generic GAL semantics.

All ten baseline input-window centres were black. The candidate's six pre/control frames and pointer-only probe were RGB-identical across framebuffer flips, with 14,112 lit centre pixels and the LOADING panel. All three post-click captures showed 7,175 lit centre pixels with identical centre hashes on both pages. Visual inspection of post-3 shows the date and “Empty list”. Both edges remained lit. Two HOME signals do not demonstrate a visible six-tile carousel.

The guest bridge logged one press and release at (1861,6471), with no QMP errors. Independent Pillow RGB comparison against either control-3 or probe-1 gives 55,619 / 55,619 / 20,988 changed pixels, above the 20,000 threshold with zero control variation. The witness reported 58,570 / 58,570 / 23,825. Its diff_pixels groups the entire PPM file in triples including the header. Prefixing decoded RGB with the 16-byte P6 header reproduces its exact counts. The independent result still passes. No witness code changed.

All 59 bounded trace records precede copying and do not count stores. One records x=[320,1280) on page one. The shim uses declared surface dimensions and pitch, with no independent mapping-length query. There were no invalid-view markers. No default change is recommended from one run.

The gate limited capacity to three and pinned slot 3. No prepare_rt build was observed. Live argv contained snapshot=on, before/after independent base hashes matched, the slot lock cleared and no QEMU remained. Vehicle and installation flags remain false. Raw screenshots, logs and hashes are retained locally outside Git. Run compare.py with the baseline and candidate capture roots to regenerate the CSV and JSON. Counts exclude black RGB pixels and the scanout columns bracket each screendump.

Offline checks passed 8 soft2d and 64 overlay tests, with 2,626 host assertions. The 470 new assertions passed isolated ASan/UBSan. Full-suite ASan stopped at a gcoSURF_Destroy heap use-after-free also reproduced on the unchanged baseline.
