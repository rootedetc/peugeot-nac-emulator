/* The stock ARM ld-2.18 combines DT_RELSZ and DT_PLTRELSZ under NOW.
 * Keep unwind metadata out of that contiguous relocation walk. */
SECTIONS {
    .ARM.exidx : { *(.ARM.exidx*) }
}
INSERT AFTER .rel.plt;
ASSERT(ADDR(.rel.dyn) + SIZEOF(.rel.dyn) == ADDR(.rel.plt),
       "stock loader requires contiguous HOME observer REL tables")
