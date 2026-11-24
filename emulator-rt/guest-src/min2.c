extern long write(int, const void *, unsigned long);
__attribute__((constructor)) static void c(void) { write(2, "MIN2_WRITE_OK\n", 14); }
