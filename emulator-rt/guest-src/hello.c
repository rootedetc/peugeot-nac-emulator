extern long write(int, const void *, unsigned long);
extern void _exit(int);
void _start(void) {
    write(1, "HELLO_FROM_ARM\n", 15);
    _exit(42);
}
