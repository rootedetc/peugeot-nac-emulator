# W83 live filter rectangles

Slot 3 ran once with a temporary tracing override on c3cf401a. The witness finalized with pass=false (exit 1). The observed command used snapshot=on. Independent SHA-256 checks matched, the slot lock cleared and no QEMU remained. No rendering change or input acceptance is claimed.

All 61 ABI records decoded. C records SetClipping input. F records FilterBlitEx2 entry before locking, including current clip, absolute destination and relative destination subrectangle. E1 replaces the sole observed engine pointer. Get2DEngine in the shim always returns &g_2d, so native engine ownership remains unknown. Console byte offsets are zero-based. Translation adds the destination origin to both corners. Overlap columns intersect the full destination with the current clip, independently of damage. They predict geometry only, without observing stores.

* Events 1 and 2 set page 1 then page 0. All 59 filters retained event 2's clip. All 29 page-one calls had zero vertical overlap, including six of twelve centre calls. No horizontal disjointness occurred here.
* Event 44 has destination [320,1600) × [720,1440) and relative damage [0,960) × [0,720). The translated right edge is 1280. Preserve the final 320 columns and the original source scaling in any comparison. The other eleven centre calls have full relative damage.
* Events 25 and 26 target the same right strip through different origins. One uses full width and relative x=[1600,1920), the other starts at 1600 with relative x=[0,320). This agrees with the plugin subtraction at 0x6830 and 0x6850 and pointer stores at 0x6a58 and 0x6a5c.

A filter-only comparison should test translated damage bounded by destination and allocation, with ordinary Blit clipping unchanged. Whether stock GAL additionally applies engine clipping remains unresolved. The probe diff applies only to a temporary source copy. The Python wrapper samples LCDIF through the witness QMP connection. Raw logs and frames are retained locally outside Git.
