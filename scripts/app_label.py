"""Rename the app on the phone's home screen: replace the app_name string "TempleRun" in
resources.arsc with a Hebrew name, rebuilding the global string pool so the
longer UTF-8 string fits.

    python app_label.py <base.apk> <out resources.arsc> [new name]
"""
import struct
import sys
import zipfile

OLD = 'TempleRun'
NEW = 'טמבל רץ'


def _len8(n):
    return bytes([n]) if n < 0x80 else bytes([0x80 | (n >> 8), n & 0xFF])


def patch(arsc, old=OLD, new=NEW):
    r = bytearray(arsc)
    t_type, t_hdr, t_size, _ = struct.unpack_from('<HHII', r, 0)
    assert t_type == 2, 'not a resource table'
    p = t_hdr
    s_type, s_hdr, s_size, count, styles, flags, s_start, st_start = struct.unpack_from('<HHIIIIII', r, p)
    assert s_type == 1 and flags & 0x100, 'expected a UTF-8 string pool'
    offs_at = p + s_hdr
    offs = list(struct.unpack_from(f'<{count}I', r, offs_at))
    data = p + s_start

    ob = old.encode()
    target = None
    for i, o in enumerate(offs):
        q = data + o
        n16 = r[q]; q += 2 if n16 & 0x80 else 1
        n8 = r[q]; q += 2 if n8 & 0x80 else 1
        if not (n8 & 0x80) and n8 == len(ob) and bytes(r[q:q + n8]) == ob:
            target = i
            break
    assert target is not None, f'"{old}" not found in the string pool'

    nb = new.encode()
    entry = _len8(len(new)) + _len8(len(nb)) + nb + b'\0'
    old_len = 1 + 1 + len(ob) + 1
    delta = len(entry) - old_len
    pad = (-delta) % 4
    entry += b'\0' * pad
    delta += pad

    start = data + offs[target]
    r[start:start + old_len] = entry
    for i, o in enumerate(offs):
        if o > offs[target]:
            offs[i] = o + delta
    struct.pack_into(f'<{count}I', r, offs_at, *offs)
    struct.pack_into('<I', r, p + 4, s_size + delta)
    if st_start:
        struct.pack_into('<I', r, p + 24, st_start + delta)
    struct.pack_into('<I', r, 4, t_size + delta)
    return bytes(r)


if __name__ == '__main__':
    apk, out = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else NEW
    src = zipfile.ZipFile(apk).read('resources.arsc')
    open(out, 'wb').write(patch(src, OLD, name))
    print(f'app label: "{OLD}" -> "{name}"')
