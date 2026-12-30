"""Opt-in offscreen GLES2 backend. No display, network listener or HMI substitution."""
import ctypes as c
from pathlib import Path
import sys

P, I, U, S = c.c_void_p, c.c_int, c.c_uint, c.c_char_p
END = 0x3038


def _ints(*values):
    return (I * (len(values) + 1))(*values, END)


def _bind(lib, name, result, *args):
    f = getattr(lib, name)
    f.argtypes, f.restype = args, result
    return f


class Offscreen:
    """One thread, one pbuffer. Call close on that thread before unloading EGL."""

    def __init__(self, width, height, library_dir=None):
        if type(width) is not int or type(height) is not int:
            raise ValueError("integer pbuffer dimensions required")
        if not (0 < width <= 4096 and 0 < height <= 4096 and width * height <= 4194304):
            raise ValueError("invalid pbuffer dimensions")
        self.width, self.height = width, height
        self.vbo = U()
        self.display = self.surface = self.context = None
        if sys.platform == "darwin" and not library_dir:
            raise ValueError("provide a trusted ANGLE library directory")
        def load(name, version):
            if library_dir:
                suffix = ".dylib" if sys.platform == "darwin" else ".so"
                return c.CDLL(str(Path(library_dir).resolve() / ("lib" + name + suffix)))
            return c.CDLL(f"lib{name}.so.{version}")
        # Firefox-family ANGLE builds use @rpath/libmozglue.dylib.
        if sys.platform == "darwin" and library_dir:
            glue = Path(library_dir).resolve() / "libmozglue.dylib"
            if glue.is_file():
                self.glue = c.CDLL(str(glue))
        self.gl = load("GLESv2", 2)
        self.egl = load("EGL", 1)
        try:
            self._open()
        except BaseException:
            self.close()
            raise

    def _open(self):
        egl, gl = self.egl, self.gl
        get = _bind(egl, "eglGetProcAddress", P, S)
        initialize = _bind(egl, "eglInitialize", U, P, P, P)
        ptr = get(b"eglGetPlatformDisplayEXT")
        displays = []
        if ptr:
            platform = c.CFUNCTYPE(P, U, P, P)(ptr)
            if sys.platform == "darwin":
                # EGL_PLATFORM_ANGLE_ANGLE, TYPE_ANGLE, TYPE_METAL_ANGLE
                displays.append(lambda: platform(0x3202, None, _ints(0x3203, 0x3489)))
            else:
                displays.append(lambda: platform(0x31DD, None, None))  # SURFACELESS_MESA
        elif sys.platform == "darwin":
            raise RuntimeError("no EGL platform display extension")
        if sys.platform != "darwin":
            # Headless Linux EGL implementations may lack the platform extension.
            default_display = _bind(egl, "eglGetDisplay", P, P)
            displays.append(lambda: default_display(None))
        d = None
        for make_display in displays:
            candidate = make_display()
            if candidate and initialize(candidate, None, None):
                d = candidate
                break
        if not d:
            raise RuntimeError("cannot initialize EGL display")
        self.display = d
        config, count = P(), I()
        attrs = _ints(0x3033, 1, 0x3040, 4, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3021, 8,
                      0x3025, 16, 0x3026, 8)  # depth and stencil
        choose = _bind(egl, "eglChooseConfig", U, P, P, P, I, P)
        if not choose(d, attrs, c.byref(config), 1, c.byref(count)) or count.value != 1:
            raise RuntimeError("no RGBA8 GLES2 pbuffer configuration")
        self.surface = _bind(egl, "eglCreatePbufferSurface", P, P, P, P)(
            d, config, _ints(0x3057, self.width, 0x3056, self.height))
        self.context = _bind(egl, "eglCreateContext", P, P, P, P, P)(
            d, config, None, _ints(0x3098, 2))
        if not self.surface or not self.context or not _bind(
                egl, "eglMakeCurrent", U, P, P, P, P)(d, self.surface, self.surface, self.context):
            raise RuntimeError("cannot activate GLES2 pbuffer")
        self.renderer = (_bind(gl, "glGetString", S, U)(0x1F01) or b"").decode(errors="replace")
        if sys.platform == "darwin" and "metal" not in self.renderer.lower():
            raise RuntimeError("ANGLE did not select Metal")
        self._read_pixels = _bind(gl, "glReadPixels", None, I, I, I, I, U, U, P)
        self._get_error = _bind(gl, "glGetError", U)

    def make_current(self, active):
        surface = self.surface if active else None
        context = self.context if active else None
        if not self.context or not _bind(self.egl, "eglMakeCurrent", U, P, P, P, P)(
                self.display, surface, surface, context):
            raise RuntimeError("cannot change current pbuffer")

    def clear_rgba8(self, *channels):
        if not self.context:
            raise RuntimeError("closed context")
        color = _bind(self.gl, "glClearColor", None, *([c.c_float] * 4))
        color(*(v / 255 for v in channels))
        _bind(self.gl, "glClear", None, U)(0x4000)
        if _bind(self.gl, "glGetError", U)():
            raise RuntimeError("GLES clear failed")

    def _check(self):
        error = _bind(self.gl, "glGetError", U)()
        if error:
            raise RuntimeError(f"GLES error {error:#x}")

    def compile_shader(self, kind, source):
        gl = self.gl
        shader = _bind(gl, "glCreateShader", U, U)(kind)
        _bind(gl, "glShaderSource", None, U, I, P, P)(shader, 1, c.byref(S(source)), None)
        _bind(gl, "glCompileShader", None, U)(shader)
        status = I()
        _bind(gl, "glGetShaderiv", None, U, U, P)(shader, 0x8B81, c.byref(status))
        self._check()
        if not status.value:
            _bind(gl, "glDeleteShader", None, U)(shader)
            return 0
        return shader

    def link_program(self, vertex, fragment):
        gl = self.gl
        program = _bind(gl, "glCreateProgram", U)()
        attach = _bind(gl, "glAttachShader", None, U, U)
        attach(program, vertex)
        attach(program, fragment)
        _bind(gl, "glBindAttribLocation", None, U, U, S)(program, 0, b"position")
        _bind(gl, "glLinkProgram", None, U)(program)
        status = I()
        _bind(gl, "glGetProgramiv", None, U, U, P)(program, 0x8B82, c.byref(status))
        self._check()
        if not status.value:
            _bind(gl, "glDeleteProgram", None, U)(program)
            return 0
        return program

    def use_program(self, program):
        _bind(self.gl, "glUseProgram", None, U)(program)
        self._check()

    def position2f(self, data):
        # One context-owned VBO. The pointer is a byte offset, never a guest address.
        gl = self.gl
        if not self.vbo.value:
            _bind(gl, "glGenBuffers", None, I, P)(1, c.byref(self.vbo))
            self._check()
        _bind(gl, "glBindBuffer", None, U, U)(0x8892, self.vbo)
        _bind(gl, "glBufferData", None, U, c.c_ssize_t, P, U)(0x8892, len(data), data, 0x88E4)
        _bind(gl, "glVertexAttribPointer", None, U, I, U, c.c_ubyte, I, P)(
            0, 2, 0x1406, 0, 0, None)
        _bind(gl, "glEnableVertexAttribArray", None, U)(0)
        self._check()

    def draw_triangles(self, first, count):
        _bind(self.gl, "glViewport", None, I, I, I, I)(0, 0, self.width, self.height)
        _bind(self.gl, "glDrawArrays", None, U, I, I)(4, first, count)
        self._check()

    def read_rgba(self):
        """Synchronous top-down RGBA8 readback."""
        if not self.context:
            raise RuntimeError("closed context")
        _bind(self.gl, "glPixelStorei", None, U, I)(0x0D05, 4)  # GL_PACK_ALIGNMENT
        stride = self.width * 4
        total = stride * self.height
        if total > 16 << 20:
            raise RuntimeError("readback exceeds bound")
        src = bytearray(total)
        pixels = (c.c_ubyte * total).from_buffer(src)
        self._read_pixels(0, 0, self.width, self.height, 0x1908, 0x1401, pixels)
        error = self._get_error()
        if error:
            raise RuntimeError(f"GLES error {error:#x}")
        return b"".join(memoryview(src)[y:y+stride]
                        for y in range(total - stride, -1, -stride))

    def read_bgra(self):
        """Synchronous top-down BGRA8 for a little-endian ARGB8888 shm buffer."""
        if getattr(self, 'native', None):
            _bind(self.gl, "glPixelStorei", None, U, I)(0x0D05, 4)
            size = self.width*self.height*4
            if not hasattr(self, '_scratch'):
                self._scratch = (c.c_ubyte * size)()
            target = (c.c_ubyte * size)()
            if not self.native.bgra(self.width, self.height, target, self._scratch):
                raise RuntimeError("native readback")
            return bytes(target)
        src = bytearray(self.read_rgba())
        src[0::4], src[2::4] = src[2::4], src[0::4]
        return bytes(src)

    def close(self):
        d = self.display
        if d:
            _bind(self.egl, "eglMakeCurrent", U, P, P, P, P)(d, None, None, None)
            if self.context:
                _bind(self.egl, "eglDestroyContext", U, P, P)(d, self.context)
            if self.surface:
                _bind(self.egl, "eglDestroySurface", U, P, P)(d, self.surface)
            _bind(self.egl, "eglTerminate", U, P)(d)
        self.display = self.context = self.surface = None
        self._read_pixels = self._get_error = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
