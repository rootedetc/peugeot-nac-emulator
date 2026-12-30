"""Optional native ANGLE scalar batch executor. Python owns sockets and resources."""
import ctypes as c
from pathlib import Path
import subprocess
import sys
import tempfile

from .schema import SIGNATURES, TYPES


def source():
    yield """
#include <stdint.h>
#include <string.h>
#include <dlfcn.h>
typedef unsigned U;
static void *gl, *egl;
static float as_float(U n) { float v; memcpy(&v,&n,4); return v; }
int init(const char *e, const char *g) {
    egl=dlopen(e,RTLD_NOW|RTLD_LOCAL);
    gl=dlopen(g,RTLD_NOW|RTLD_LOCAL);
    return egl && gl && dlsym(egl,"eglMakeCurrent") && dlsym(gl,"glGetError");
}
int replay(const unsigned char *src, U size) {
    U pos=0, head[2], a[8];
    U (*error)(void)=dlsym(gl,"glGetError");
    while (size-pos >= 8) {
        memcpy(head,src+pos,8);
        if (head[1]) break;
        switch (head[0]) {
"""
    for index, (name, sig) in enumerate(SIGNATURES.items(), 1):
        if ('p' in sig or 'o' in sig or name.startswith(
                ('Bind', 'Uniform', 'Delete', 'Create', 'Framebuffer', 'Attach', 'Detach'))
                or name in ('LinkProgram', 'UseProgram', 'PixelStorei')):
            continue
        params = ','.join(TYPES[t] for t in sig) or 'void'
        args = ','.join(f'as_float(a[{i}])' if t == 'f' else f'a[{i}]'
                        for i, t in enumerate(sig))
        yield f"""
        case {index}: {{
            if (size-pos < {8+4*len(sig)}) return -1;
            memcpy(a,src+pos+8,{4*len(sig)});
            void (*fn)({params})=dlsym(gl,"gl{name}");
            if (!fn) return -1;
            fn({args});
            pos += {8+4*len(sig)};
            break;
        }}"""
    yield """
        default: return pos;
        }
        if (error()) return -1;
    }
    return pos;
}
int bgra(U width, U height, unsigned char *dst, unsigned char *scratch) {
    void (*read)(int,int,int,int,U,U,void*)=dlsym(gl,"glReadPixels");
    U (*error)(void)=dlsym(gl,"glGetError");
    if (!read) return 0;
    read(0,0,width,height,0x1908,0x1401,scratch);
    if (error()) return 0;
    for (U y=0;y<height;y++) {
        unsigned char *p=scratch+(height-1-y)*width*4;
        for (U x=0;x<width;x++,p+=4,dst+=4) {
            dst[0]=p[2]; dst[1]=p[1]; dst[2]=p[0]; dst[3]=p[3];
        }
    }
    return 1;
}
"""


def build(directory):
    if sys.platform != 'darwin' or not directory:
        return None
    root = Path(directory).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'ng.dylib'
        try:
            subprocess.run(['cc', '-O3', '-Wall', '-Werror', '-dynamiclib', '-x', 'c',
                            '-', '-o', path], input=''.join(source()), text=True, check=True)
            lib = c.CDLL(str(path))
            lib.replay.argtypes = [c.c_void_p, c.c_uint]
            lib.bgra.argtypes = [c.c_uint, c.c_uint, c.c_void_p, c.c_void_p]
            lib.init.argtypes = [c.c_char_p, c.c_char_p]
            if lib.init(bytes(root / 'libEGL.dylib'), bytes(root / 'libGLESv2.dylib')):
                return lib
        except (OSError, subprocess.CalledProcessError):
            pass
    return None
