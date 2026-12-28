"""Opt-in host-backed GLES2 renderer for NG_RENDER sessions.

NGLS v1 has no shader-source or attribute-layout opcodes, so NG_RENDER defines
a small deterministic GLES2 pipeline on top of the existing stream commands:

* CREATE_SHADER(type) compiles a standard GLES2 vertex/fragment shader.
* CREATE_PROGRAM attaches the latest vertex and fragment shaders and links.
* BUFFER_DATA uploads a VBO/EBO; the latest ARRAY_BUFFER is used for draws.
* Vertices are 8 little-endian float32 values:
    position.xy, color.rgba, texcoord.uv
* TEX_IMAGE uploads RGBA8 level-0 data; the latest texture is bound to unit 0
  (a 1x1 white texture is bound when no texture has been uploaded).
* DRAW_ARRAYS/DRAW_ELEMENTS rasterize in the offscreen pbuffer.
* SWAP performs a bounded synchronous top-down RGBA8/BGRA8 readback.

The backend is opt-in via host_dispatch.Session(render=...) or RenderSession.
"""
import ctypes as c
import struct

from .offscreen import Offscreen, _bind, P, I, U, S

OK, UNSUPPORTED, INVALID, BAD_STATE, LIMIT = range(5)

GL_FRAGMENT_SHADER = 0x8B30
GL_VERTEX_SHADER = 0x8B31
GL_COMPILE_STATUS = 0x8B81
GL_LINK_STATUS = 0x8B82
GL_ARRAY_BUFFER = 0x8892
GL_ELEMENT_ARRAY_BUFFER = 0x8893
GL_STREAM_DRAW = 0x88E0
GL_STATIC_DRAW = 0x88E4
GL_TEXTURE_2D = 0x0DE1
GL_TEXTURE_MIN_FILTER = 0x2801
GL_TEXTURE_MAG_FILTER = 0x2800
GL_TEXTURE_WRAP_S = 0x2802
GL_TEXTURE_WRAP_T = 0x2803
GL_NEAREST = 0x2600
GL_CLAMP_TO_EDGE = 0x812F
GL_RGBA = 0x1908
GL_UNSIGNED_BYTE = 0x1401
GL_FLOAT = 0x1406
GL_UNPACK_ALIGNMENT = 0x0CF5
GL_TEXTURE0 = 0x84C0
GL_DITHER = 0x0BD0
GL_DEPTH_TEST = 0x0B71
GL_BLEND = 0x0BE2

VERTEX_FLOATS = 8
VERTEX_STRIDE = VERTEX_FLOATS * 4
MAX_FRAME_BYTES = 16 << 20

VERTEX_SHADER_SOURCE = b"""
attribute vec2 aPos;
attribute vec4 aColor;
attribute vec2 aUV;
varying vec4 vColor;
varying vec2 vUV;
void main() {
    vColor = aColor;
    vUV = aUV;
    gl_Position = vec4(aPos, 0.0, 1.0);
}
"""

FRAGMENT_SHADER_SOURCE = b"""
precision mediump float;
varying vec4 vColor;
varying vec2 vUV;
uniform sampler2D uTex;
void main() {
    gl_FragColor = vColor * texture2D(uTex, vUV);
}
"""

_INDEX_WIDTH = {0x1401: 1, 0x1403: 2, 0x1405: 4}


class RenderBackend:
    """One offscreen EGL/GLES2 context driven by an NGLS render session."""

    def __init__(self, width=1920, height=720, library_dir=None):
        if not (0 < width <= 4096 and 0 < height <= 4096 and
                width * height <= 4194304):
            raise ValueError("invalid framebuffer dimensions")
        self.width, self.height = width, height
        self.library_dir = library_dir
        self.ctx = None
        self.last_error = None
        self.contexts = {}
        self.states = {}
        self.shaders = {}
        self.programs = {}
        self.buffers = {}
        self.textures = {}
        self.white_texture = None
        self.scratch_element = None
        self.current_context = 0
        self.frames = 0
        self.last_rgba = None
        self.last_bgra = None
        self.last_frame = None
        self._gl = {}
        self._closed = False

    # -- GL binding helpers -------------------------------------------------
    def _fn(self, name, result, *args):
        fn = self._gl.get(name)
        if fn is not None:
            return fn
        try:
            fn = getattr(self.ctx.gl, name)
        except AttributeError:
            ptr = _bind(self.ctx.egl, "eglGetProcAddress", P, S)(name.encode())
            if not ptr:
                raise RuntimeError(f"missing GLES2 symbol {name}")
            fn = c.CFUNCTYPE(result, *args)(ptr)
        else:
            fn.argtypes, fn.restype = args, result
        self._gl[name] = fn
        return fn

    def _gl_error(self):
        return self._fn("glGetError", U)()

    def _fail(self, status, message):
        self.last_error = message
        return status

    def _setup_state(self):
        gl = lambda name, result, *args: self._fn(name, result, *args)
        gl("glDisable", None, U)(GL_DITHER)
        gl("glDisable", None, U)(GL_DEPTH_TEST)
        gl("glDisable", None, U)(GL_BLEND)
        gl("glViewport", None, I, I, I, I)(0, 0, self.width, self.height)
        gl("glPixelStorei", None, U, I)(GL_UNPACK_ALIGNMENT, 1)
        self.white_texture = self._make_texture(1, 1, b"\xff\xff\xff\xff")

    def _ensure_context(self):
        if self.ctx is not None:
            return OK
        ctx = None
        try:
            ctx = Offscreen(self.width, self.height, self.library_dir)
            self.ctx = ctx
            self._gl.clear()
            self._setup_state()
        except Exception as exc:
            if ctx is not None:
                try:
                    ctx.close()
                except Exception:
                    pass
            self.ctx = None
            self._gl.clear()
            return self._fail(UNSUPPORTED, f"EGL/GLES2 unavailable: {exc}")
        return OK

    def _make_texture(self, width, height, data):
        fn = self._fn
        arr = (U * 1)()
        fn("glGenTextures", None, I, c.POINTER(U))(1, arr)
        texture = arr[0]
        if not texture:
            raise RuntimeError("glGenTextures failed")
        fn("glBindTexture", None, U, U)(GL_TEXTURE_2D, texture)
        fn("glTexParameteri", None, U, U, I)(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        fn("glTexParameteri", None, U, U, I)(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
        fn("glTexParameteri", None, U, U, I)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        fn("glTexParameteri", None, U, U, I)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        ptr = c.cast(c.c_char_p(data), P) if data else None
        fn("glTexImage2D", None, U, I, I, I, I, I, U, U, P)(
            GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
            GL_RGBA, GL_UNSIGNED_BYTE, ptr)
        error = self._gl_error()
        if error:
            raise RuntimeError(f"glTexImage2D error {error:#x}")
        return texture

    # -- Session backend hooks ---------------------------------------------
    def create_context(self, handle):
        status = self._ensure_context()
        if status != OK:
            return status
        if handle in self.contexts:
            return self._fail(BAD_STATE, "duplicate context handle")
        self.contexts[handle] = True
        self.states[handle] = {
            "program": None,
            "array_buffer": None,
            "array_size": 0,
            "element_buffer": None,
            "active_texture": None,
        }
        return OK

    def make_current(self, context, draw, read):
        if not any((context, draw, read)):
            self.current_context = 0
            return OK
        if context not in self.states or not draw or not read:
            return self._fail(BAD_STATE, "unknown context or surface")
        self.current_context = context
        state = self.states[context]
        try:
            self._fn("glViewport", None, I, I, I, I)(
                0, 0, self.width, self.height)
            program = state["program"]
            gl_program = self.programs[program]["gl"] if program in self.programs else 0
            self._fn("glUseProgram", None, U)(gl_program)
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        error = self._gl_error()
        if error:
            return self._fail(BAD_STATE, f"make current GL error {error:#x}")
        return OK

    def create_shader(self, handle, shader_type, context):
        if context not in self.states:
            return self._fail(BAD_STATE, "unknown context")
        source = (VERTEX_SHADER_SOURCE if shader_type == GL_VERTEX_SHADER
                  else FRAGMENT_SHADER_SOURCE)
        fn = self._fn
        try:
            shader = fn("glCreateShader", U, U)(shader_type)
            if not shader:
                return self._fail(BAD_STATE, "glCreateShader failed")
            src = source
            lengths = (I * 1)(len(src))
            ptrs = (S * 1)(src)
            fn("glShaderSource", None, U, I, c.POINTER(S), c.POINTER(I))(
                shader, 1, ptrs, lengths)
            fn("glCompileShader", None, U)(shader)
            status = I()
            fn("glGetShaderiv", None, U, U, c.POINTER(I))(
                shader, GL_COMPILE_STATUS, c.byref(status))
            if not status.value:
                log = self._shader_log(shader)
                fn("glDeleteShader", None, U)(shader)
                return self._fail(INVALID, f"shader compile failed: {log}")
            error = self._gl_error()
            if error:
                fn("glDeleteShader", None, U)(shader)
                return self._fail(BAD_STATE, f"shader compile GL error {error:#x}")
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        self.shaders[handle] = {"gl": shader, "type": shader_type, "ctx": context}
        return OK

    def _shader_log(self, shader):
        buf = c.create_string_buffer(4096)
        length = I()
        self._fn("glGetShaderInfoLog", None, U, I, c.POINTER(I), P)(
            shader, len(buf), c.byref(length), c.cast(buf, P))
        return buf.value.decode(errors="replace").strip()

    def _program_log(self, program):
        buf = c.create_string_buffer(4096)
        length = I()
        self._fn("glGetProgramInfoLog", None, U, I, c.POINTER(I), P)(
            program, len(buf), c.byref(length), c.cast(buf, P))
        return buf.value.decode(errors="replace").strip()

    def create_program(self, handle, context):
        if context not in self.states:
            return self._fail(BAD_STATE, "unknown context")
        vertex = fragment = None
        for shader in self.shaders.values():
            if shader["ctx"] != context or shader.get("deleted"):
                continue
            if shader["type"] == GL_VERTEX_SHADER:
                vertex = shader["gl"]
            else:
                fragment = shader["gl"]
        if not vertex or not fragment:
            return self._fail(
                BAD_STATE, "program requires compiled vertex and fragment shaders")
        fn = self._fn
        try:
            program = fn("glCreateProgram", U)()
            if not program:
                return self._fail(BAD_STATE, "glCreateProgram failed")
            fn("glAttachShader", None, U, U)(program, vertex)
            fn("glAttachShader", None, U, U)(program, fragment)
            fn("glBindAttribLocation", None, U, U, S)(program, 0, b"aPos")
            fn("glBindAttribLocation", None, U, U, S)(program, 1, b"aColor")
            fn("glBindAttribLocation", None, U, U, S)(program, 2, b"aUV")
            fn("glLinkProgram", None, U)(program)
            status = I()
            fn("glGetProgramiv", None, U, U, c.POINTER(I))(
                program, GL_LINK_STATUS, c.byref(status))
            if not status.value:
                log = self._program_log(program)
                fn("glDeleteProgram", None, U)(program)
                return self._fail(INVALID, f"program link failed: {log}")
            error = self._gl_error()
            if error:
                fn("glDeleteProgram", None, U)(program)
                return self._fail(BAD_STATE, f"program link GL error {error:#x}")
            fn("glUseProgram", None, U)(program)
            location = fn("glGetUniformLocation", I, U, S)(program, b"uTex")
            if location >= 0:
                fn("glUniform1i", None, I, I)(location, 0)
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        self.programs[handle] = {"gl": program, "ctx": context}
        self.states[context]["program"] = handle
        return OK

    def buffer_data(self, buffer_id, target, usage, data, context):
        if context not in self.states:
            return self._fail(BAD_STATE, "unknown context")
        if target not in (GL_ARRAY_BUFFER, GL_ELEMENT_ARRAY_BUFFER):
            return self._fail(INVALID, "invalid buffer target")
        payload = bytes(data)
        key = (context, buffer_id)
        entry = self.buffers.get(key)
        fn = self._fn
        try:
            if entry is None:
                arr = (U * 1)()
                fn("glGenBuffers", None, I, c.POINTER(U))(1, arr)
                if not arr[0]:
                    return self._fail(BAD_STATE, "glGenBuffers failed")
                entry = {"gl": arr[0]}
                self.buffers[key] = entry
            fn("glBindBuffer", None, U, U)(target, entry["gl"])
            ptr = c.cast(c.c_char_p(payload), P) if payload else None
            fn("glBufferData", None, U, c.c_ssize_t, P, U)(
                target, len(payload), ptr, usage)
            error = self._gl_error()
            if error:
                return self._fail(BAD_STATE, f"glBufferData error {error:#x}")
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        state = self.states[context]
        if target == GL_ARRAY_BUFFER:
            state["array_buffer"] = entry["gl"]
            state["array_size"] = len(payload)
        else:
            state["element_buffer"] = entry["gl"]
        return OK

    def tex_image(self, texture_id, width, height, data, context):
        if context not in self.states:
            return self._fail(BAD_STATE, "unknown context")
        payload = bytes(data)
        if len(payload) != width * height * 4:
            return self._fail(INVALID, "texture payload size mismatch")
        key = (context, texture_id)
        entry = self.textures.get(key)
        try:
            if entry is None:
                texture = self._make_texture(width, height, payload)
                entry = {"gl": texture, "width": width, "height": height}
                self.textures[key] = entry
            else:
                fn = self._fn
                fn("glBindTexture", None, U, U)(GL_TEXTURE_2D, entry["gl"])
                ptr = c.cast(c.c_char_p(payload), P) if payload else None
                fn("glTexImage2D", None, U, I, I, I, I, I, U, U, P)(
                    GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                    GL_RGBA, GL_UNSIGNED_BYTE, ptr)
                error = self._gl_error()
                if error:
                    return self._fail(BAD_STATE, f"glTexImage2D error {error:#x}")
                entry["width"], entry["height"] = width, height
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        self.states[context]["active_texture"] = key
        return OK

    def _prepare_draw(self, context):
        state = self.states.get(context)
        if state is None:
            return self._fail(BAD_STATE, "unknown context")
        program_handle = state["program"]
        if program_handle not in self.programs:
            return self._fail(BAD_STATE, "no linked program")
        if not state["array_buffer"]:
            return self._fail(BAD_STATE, "no vertex buffer")
        fn = self._fn
        try:
            fn("glUseProgram", None, U)(self.programs[program_handle]["gl"])
            fn("glBindBuffer", None, U, U)(GL_ARRAY_BUFFER, state["array_buffer"])
            fn("glEnableVertexAttribArray", None, U)(0)
            fn("glEnableVertexAttribArray", None, U)(1)
            fn("glEnableVertexAttribArray", None, U)(2)
            pointer = fn("glVertexAttribPointer", None, U, I, U, c.c_ubyte, I, P)
            pointer(0, 2, GL_FLOAT, 0, VERTEX_STRIDE, c.c_void_p(0))
            pointer(1, 4, GL_FLOAT, 0, VERTEX_STRIDE, c.c_void_p(8))
            pointer(2, 2, GL_FLOAT, 0, VERTEX_STRIDE, c.c_void_p(24))
            fn("glActiveTexture", None, U)(GL_TEXTURE0)
            key = state["active_texture"]
            if key is not None and key in self.textures:
                texture = self.textures[key]["gl"]
            else:
                texture = self.white_texture
            fn("glBindTexture", None, U, U)(GL_TEXTURE_2D, texture)
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        return OK

    def draw_arrays(self, mode, first, count, context):
        state = self.states.get(context)
        if state is None:
            return self._fail(BAD_STATE, "unknown context")
        status = self._prepare_draw(context)
        if status != OK:
            return status
        if state["array_size"] < (first + count) * VERTEX_STRIDE:
            return self._fail(INVALID, "draw exceeds vertex buffer")
        try:
            self._fn("glDrawArrays", None, U, I, I)(mode, first, count)
            error = self._gl_error()
            if error:
                return self._fail(BAD_STATE, f"glDrawArrays error {error:#x}")
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        return OK

    def draw_elements(self, mode, count, kind, data, context):
        state = self.states.get(context)
        if state is None:
            return self._fail(BAD_STATE, "unknown context")
        width = _INDEX_WIDTH.get(kind)
        if not width:
            return self._fail(UNSUPPORTED, "invalid index type")
        payload = bytes(data)
        if len(payload) != count * width:
            return self._fail(INVALID, "index payload size mismatch")
        status = self._prepare_draw(context)
        if status != OK:
            return status
        if count:
            if width == 1:
                maximum = max(payload)
            elif width == 2:
                maximum = max(struct.unpack(f"<{count}H", payload))
            else:
                maximum = max(struct.unpack(f"<{count}I", payload))
            if state["array_size"] < (maximum + 1) * VERTEX_STRIDE:
                return self._fail(INVALID, "index exceeds vertex buffer")
        fn = self._fn
        try:
            if not self.scratch_element:
                arr = (U * 1)()
                fn("glGenBuffers", None, I, c.POINTER(U))(1, arr)
                if not arr[0]:
                    return self._fail(BAD_STATE, "glGenBuffers failed")
                self.scratch_element = arr[0]
            fn("glBindBuffer", None, U, U)(GL_ELEMENT_ARRAY_BUFFER, self.scratch_element)
            ptr = c.cast(c.c_char_p(payload), P) if payload else None
            fn("glBufferData", None, U, c.c_ssize_t, P, U)(
                GL_ELEMENT_ARRAY_BUFFER, len(payload), ptr, GL_STREAM_DRAW)
            fn("glDrawElements", None, U, I, U, P)(
                mode, count, kind, c.c_void_p(0))
            error = self._gl_error()
            if error:
                return self._fail(BAD_STATE, f"glDrawElements error {error:#x}")
        except Exception as exc:
            return self._fail(BAD_STATE, str(exc))
        return OK

    def swap(self, draw, context):
        if context not in self.states:
            return self._fail(BAD_STATE, "unknown context")
        if self.ctx is None:
            return self._fail(BAD_STATE, "no render context")
        if self.width * self.height * 4 > MAX_FRAME_BYTES:
            return self._fail(LIMIT, "framebuffer exceeds readback bound")
        try:
            rgba = self.ctx.read_rgba()
        except Exception as exc:
            return self._fail(BAD_STATE, f"readback failed: {exc}")
        if len(rgba) != self.width * self.height * 4:
            return self._fail(LIMIT, "unexpected readback size")
        bgra = bytearray(rgba)
        bgra[0::4], bgra[2::4] = bgra[2::4], bgra[0::4]
        bgra = bytes(bgra)
        self.last_rgba = rgba
        self.last_bgra = bgra
        self.last_frame = {
            "width": self.width,
            "height": self.height,
            "stride": self.width * 4,
            "format": "RGBA8",
            "rgba": rgba,
            "bgra": bgra,
        }
        self.frames += 1
        return OK

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self.ctx is not None:
            try:
                fn = self._fn
                for entry in self.programs.values():
                    fn("glDeleteProgram", None, U)(entry["gl"])
                for entry in self.shaders.values():
                    fn("glDeleteShader", None, U)(entry["gl"])
                for entry in self.textures.values():
                    arr = (U * 1)(entry["gl"])
                    fn("glDeleteTextures", None, I, c.POINTER(U))(1, arr)
                if self.white_texture:
                    arr = (U * 1)(self.white_texture)
                    fn("glDeleteTextures", None, I, c.POINTER(U))(1, arr)
                buffers = [entry["gl"] for entry in self.buffers.values()]
                if self.scratch_element:
                    buffers.append(self.scratch_element)
                if buffers:
                    arr = (U * len(buffers))(*buffers)
                    fn("glDeleteBuffers", None, I, c.POINTER(U))(
                        len(buffers), arr)
            except Exception:
                pass
            try:
                self.ctx.close()
            except Exception:
                pass
            self.ctx = None
        self._gl.clear()
        self.contexts.clear()
        self.states.clear()
        self.shaders.clear()
        self.programs.clear()
        self.buffers.clear()
        self.textures.clear()
        self.white_texture = self.scratch_element = None
        self.current_context = 0
