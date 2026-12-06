"""Patch RecordManager.GetNoAds in Temple Run 1.44.0 libil2cpp.so to return true (1)."""
import struct

PATCHES = {
    'lib/arm64-v8a/libil2cpp.so': (
        0x12B4F38,
        bytes.fromhex('fe0f1ff866f9ff97800000b408a041391f010071e0079f1afe0741f8c0035fd6'),
        struct.pack('<II', 0x52800020, 0xD65F03C0),
    ),
    'lib/armeabi-v7a/libil2cpp.so': (
        0xA9673C,
        bytes.fromhex('00482de9e8f7ffeb000050e30300000a5800d0e5000050e3010000130088bde8'),
        struct.pack('<II', 0xE3A00001, 0xE12FFF1E),
    ),
}


def patch_so(filename: str, data: bytes) -> bytes:
    """Return patched libil2cpp.so bytes with GetNoAds() -> true."""
    spec = PATCHES.get(filename)
    if spec is None:
        return data
    offset, expected, replacement = spec
    actual = data[offset:offset + len(expected)]
    if actual != expected:
        raise RuntimeError(f'{filename}: unexpected bytes at 0x{offset:x} ({actual.hex()})')
    print(f'no-ads: patched {filename} at 0x{offset:x} -> true')
    return data[:offset] + replacement + data[offset + len(replacement):]
