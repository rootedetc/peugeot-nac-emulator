/* Next-library fixture. Distinct guest names catch host handle leakage. */
#include <assert.h>
#include <string.h>
typedef unsigned U;
typedef void *E;
static float triangle[] = {0,0,1,0,0,1};
U draws, swaps, clears, buffer;
E eglCreateContext(E d,E cfg,E share,const int *attrs) { return (E)42; }
U eglMakeCurrent(E d,E draw,E read,E ctx) { return 1; }
#include "../emulator-rt/guest-src/nac_gles_present.h"
extern struct wl_egl_window *wl_egl_window_create(void *, int, int);
extern void wl_egl_window_destroy(struct wl_egl_window *);
int width = 2, height = 2, stride = 12, format, presented, window_width = 2;
unsigned char target[4224];
U eglSwapBuffers(E d,E s) {
    ++swaps;
    memset(target, 0xab, sizeof target);
    struct wl_egl_window *win = wl_egl_window_create(s, window_width, height);
    presented = nac_wlegl_present(win, s, target, width, height, stride,
                                   format, sizeof target);
    wl_egl_window_destroy(win);
    return 1;
}
void glClearColor(float r,float g,float b,float a) {}
void glClear(U mask) { ++clears; }
U glCreateShader(U type) { return type == 0x8b31 ? 71 : 72; }
void glCompileShader(U id) {}
static const char *source(U id) {
    return id == 71 ? "attribute vec2 position; void main(){gl_Position=vec4(position,0.,1.);}"
                    : "precision mediump float; void main(){gl_FragColor=vec4(0.,1.,0.,1.);}";
}
void glGetShaderiv(U id,U key,int *v) { *v = key == 0x8b81 ? 1 : strlen(source(id)) + 1; }
void glGetShaderSource(U id,int n,int *len,char *s) {
    *len = strlen(source(id));
    assert(n > *len);
    memcpy(s, source(id), *len + 1);
}
void glAttachShader(U p,U s) {}
void glLinkProgram(U p) {}
void glUseProgram(U p) { assert(p == 81); }
void glGetVertexAttribiv(U i,U key,int *v) {
    *v = key == 0x889f ? buffer : key == 0x8622 ? 1 : key == 0x8623 ? 2 :
         key == 0x8625 ? 0x1406 : 0;
}
void glGetVertexAttribPointerv(U i,U key,void **p) { *p = triangle; }
void glDrawArrays(U mode,int first,int count) { ++draws; }
