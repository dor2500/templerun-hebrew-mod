import struct
def rd_str(b,p):
    n=struct.unpack_from('<i',b,p)[0]; s=b[p+4:p+4+n].decode('utf-8','replace'); p+=4+n; p=(p+3)&~3; return s,p
def parse(b):
    p=0; r={}
    r['go']=struct.unpack_from('<iq',b,p); p+=12
    p+=4  # enabled
    r['script']=struct.unpack_from('<iq',b,p); p+=12
    r['name'],p=rd_str(b,p)
    r['mat']=struct.unpack_from('<iq',b,p); p+=12
    r['uv']=struct.unpack_from('<4f',b,p); p+=16
    r['extra']=struct.unpack_from('<i',b,p)[0]; p+=4
    r['size'],r['base'],r['w'],r['h']=struct.unpack_from('<4i',b,p); p+=16
    r['sprite'],p=rd_str(b,p)
    n=struct.unpack_from('<i',b,p)[0]; p+=4
    r['glyph_off']=p; g=[]
    for i in range(n):
        g.append(list(struct.unpack_from('<9i',b,p))); p+=36
    r['glyphs']=g; r['tail_off']=p; r['tail']=b[p:]
    return r
def build(r,glyphs):
    b=bytearray(r['raw'][:r['glyph_off']-4])
    b+=struct.pack('<i',len(glyphs))
    for gl in glyphs: b+=struct.pack('<9i',*gl)
    b+=r['tail']; return bytes(b)
