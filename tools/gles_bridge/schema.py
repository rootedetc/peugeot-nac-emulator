"""Append-only NGLS batch schema. Each argument occupies a little-endian word.
p is inline data, o a buffer offset, f the IEEE bits of a float.
"""
SIGNATURES = dict(item.split(':') for item in """
ClearColor:ffff Clear:u DrawArrays:uii DrawElements:uiuo
BindBuffer:uu BufferData:uzpu BufferSubData:uzzp
EnableVertexAttribArray:u DisableVertexAttribArray:u VertexAttribPointer:uiubio
ActiveTexture:u BindTexture:uu TexParameteri:uui TexParameterf:uuf
TexImage2D:uuiiiiuup TexSubImage2D:uiiiiiuup GenerateMipmap:u PixelStorei:ui
CreateShader:uu CompileShader:up AttachShader:uu LinkProgram:u UseProgram:u
BindAttribLocation:uup GetUniformLocation:uip DeleteShader:u DeleteProgram:u
BindFramebuffer:uu BindRenderbuffer:uu FramebufferTexture2D:uuuui
FramebufferRenderbuffer:uuuu RenderbufferStorage:uuii
BlendFunc:uu BlendFuncSeparate:uuuu BlendEquation:u BlendEquationSeparate:uu
BlendColor:ffff Enable:u Disable:u Scissor:iiii Viewport:iiii
ClearDepthf:f ClearStencil:i DepthFunc:u DepthMask:b DepthRangef:ff
StencilFunc:uiu StencilFuncSeparate:uuiu StencilMask:u StencilMaskSeparate:uu
StencilOp:uuu StencilOpSeparate:uuuu ColorMask:bbbb CullFace:u FrontFace:u
LineWidth:f PolygonOffset:ff Finish: Flush: DetachShader:uu
""".split())
for kind in ('Buffers', 'Textures', 'Framebuffers', 'Renderbuffers'):
    for action in ('Gen', 'Delete'):
        SIGNATURES[action + kind] = 'ip'
for n in range(1, 5):
    for t in 'fi':
        SIGNATURES[f'Uniform{n}{t}'] = 'i' + t*n
        SIGNATURES[f'Uniform{n}{t}v'] = 'iip'
    if n > 1:
        SIGNATURES[f'UniformMatrix{n}fv'] = 'iibp'

SIGNATURES['InlineElements'] = 'uiup'
SIGNATURES['GetAttribLocation'] = 'uip'

TYPES = dict(u='U', i='int', b='unsigned char', f='float', z='intptr_t',
             p='const void *', o='const void *')


def guest():
    import os
    print('#define NG_TRACE_CALLS', int(os.getenv('NAC_GLES_TRACE_CALLS') == '1'))
    print('#define NG_SKIP_DEFAULT', int(os.getenv('NAC_GLES_SKIP_SOFTPIPE') == '1'))
    for index, (name, sig) in enumerate(SIGNATURES.items(), 1):
        print(f'#define CMD_{name} {index}')
        if name in ('InlineElements','ClearColor','Clear','DrawArrays','DrawElements','CreateShader','CompileShader',
                    'AttachShader','LinkProgram','UseProgram','GetUniformLocation','GetAttribLocation'):
            continue
        args = list('abcdefghi'[:len(sig)])
        params = ', '.join(f'{TYPES[t]} {v}' for t,v in zip(sig,args)) or 'void'
        words = ','.join('0' if t == 'p' else f'bits({v})' if t == 'f'
                         else f'(U)(uintptr_t){v}' for t,v in zip(sig,args))
        print(f'void gl{name}({params}) {{')
        print(f'    FORWARD(gl{name}{", " if args else ""}{",".join(args)});')
        size = '0'
        if name.startswith(('Gen','Delete')) and sig == 'ip':
            size = '(uint64_t)(U)a*4'
        elif name == 'BufferData':
            size = 'c ? (uint64_t)b : 0'
        elif name == 'BufferSubData':
            size = 'c'
        elif name == 'BindAttribLocation':
            size = 'strlen(c)+1'
        elif name.startswith('Uniform') and 'p' in sig:
            n = int(next(ch for ch in name if ch.isdigit()))
            size = f'(uint64_t)(U)b*{4*n*(n if "Matrix" in name else 1)}'
        elif name in ('TexImage2D','TexSubImage2D'):
            dims = 'd,e' if name == 'TexImage2D' else 'e,f'
            size = f'i ? texture_bytes({dims},g,h) : 0'
        if name == 'PixelStorei':
            print('    if (a == 0xcf5) unpack = b;')
        if name == 'BindBuffer':
            print('    if (a == 0x8892) vbo=b; else if (a == 0x8893) ibo=b;')
        if name == 'VertexAttribPointer':
            binding = 'vbo'
            print(f'    if (!{binding}) {{ unsupported(__func__); return; }}')
        data = args[sig.index('p')] if 'p' in sig else 'NULL'
        print(f'    record({index}, (U[]){{{words or "0"}}}, {len(sig)}, {data}, {size});')
        if name in ('Finish','Flush'):
            print('    drain();')
        print('}')


    # State-changing ES2 entry points without a wire encoding must retire
    # the mirror even if the application resolves them through EGL.
    missing = dict(item.split(':') for item in """
        CopyTexImage2D:uuiiiiii CopyTexSubImage2D:uiiiiiii
        CompressedTexImage2D:uiuiiiip CompressedTexSubImage2D:uiiiiiuip
        TexParameteriv:uup TexParameterfv:uup SampleCoverage:fb Hint:uu
        ShaderBinary:ipupi
    """.split())
    for n in range(1, 5):
        missing[f'VertexAttrib{n}f'] = 'u' + 'f'*n
        missing[f'VertexAttrib{n}fv'] = 'up'
    for name, sig in missing.items():
        args = list('abcdefghi'[:len(sig)])
        params = ', '.join(f'{TYPES[t]} {v}' for t,v in zip(sig,args))
        print(f'void gl{name}({params}) {{')
        print(f'    FORWARD(gl{name}, {",".join(args)});')
        print('    unsupported(__func__);\n}')
    names = [n for n in SIGNATURES if n != 'InlineElements'] + list(missing) + ['ReadPixels']
    print('#define NG_LOOKUP(X) ' + ' '.join(f'X(gl{name})' for name in names))


if __name__ == '__main__':
    guest()
