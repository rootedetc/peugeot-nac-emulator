/*
 * nac_sdl_nograb.c — host-side SDL2 pointer-grab guard for SDL lanes.
 *
 * Why this exists (ui/sdl2.c, pinned QEMU 11.1.4, read-only reference):
 *
 *   SDL_WINDOWEVENT_ENTER / SDL_WINDOWEVENT_FOCUS_GAINED
 *     -> absolute_mouse_grab()            (ui/sdl2.c:287)
 *     -> sdl_grab_start()                 (ui/sdl2.c:251)
 *     -> SDL_SetWindowGrab(SDL_TRUE)      (ui/sdl2.c:274)
 *
 * i.e. QEMU grabs the host pointer the moment the pointer merely *enters* the
 * window, with no click at all. On the SDL2 Wayland driver SDL_SetWindowGrab()
 * is implemented with zwp_pointer_constraints_v1, so that "grab" confines the
 * pointer to the QEMU window (and, with show-cursor unset, sdl_hide_cursor()
 * additionally calls SDL_ShowCursor(SDL_DISABLE) and SDL_SetRelativeMouseMode()
 * and swaps in the guest cursor sprite). The result on a Wayland desktop is a
 * window that swallows the pointer on hover.
 *
 * Nothing in that path is needed for the -device usb-tablet this lane attaches:
 * an absolute pointer is delivered as absolute coordinates from the window
 * geometry, so QEMU keeps sending motion/clicks while the window is focused even
 * when it never owns a grab. So this tiny LD_PRELOAD shim makes the four SDL
 * grab entry points no-ops, for the QEMU process only. It touches the host UI
 * layer only: no guest byte, no firmware, no evidence, no argv/runtime change
 * inside the VM, and removing the preload restores stock behaviour exactly.
 *
 * Build (the launcher does this at run time into its private temp dir):
 *   cc -shared -fPIC -O2 -o nac_sdl_nograb.so tools/nac_sdl_nograb.c
 */
typedef struct SDL_Window SDL_Window;

/* SDL2: void SDL_SetWindow{Grab,MouseGrab,KeyboardGrab}(SDL_Window*, SDL_bool) */
void SDL_SetWindowGrab(SDL_Window *window, int grabbed)
{
    (void)window;
    (void)grabbed;
}

void SDL_SetWindowMouseGrab(SDL_Window *window, int grabbed)
{
    (void)window;
    (void)grabbed;
}

void SDL_SetWindowKeyboardGrab(SDL_Window *window, int grabbed)
{
    (void)window;
    (void)grabbed;
}

/* SDL2: int SDL_SetRelativeMouseMode(SDL_bool) — 0 == accepted, and on a Wayland
 * surface "accepted" means pointer lock + a hidden host cursor. Refuse it. */
int SDL_SetRelativeMouseMode(int enabled)
{
    (void)enabled;
    return -1;
}
