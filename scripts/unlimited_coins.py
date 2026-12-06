"""Patch RecordManager.GetCoinCount in Temple Run 1.44.0 libil2cpp.so to return 99,999,999."""
import struct

COIN_VALUE = 99_999_999  # 0x05F5E0FF

PATCHES = {
    'lib/arm64-v8a/libil2cpp.so': (
        0x12B48EC,
        bytes.fromhex('fe0f1ff8f9faff97400000b4003840b9fe0741f8c0035fd6'),
        struct.pack('<III', 0x529C1FE0, 0x72A0BEA0, 0xD65F03C0),
    ),
    'lib/armeabi-v7a/libil2cpp.so': (
        0xA95FC8,
        bytes.fromhex('00482de9c5f9ffeb000050e3300090150000a0030088bde8'),
        struct.pack('<III', 0xE30E00FF, 0xE34005F5, 0xE12FFF1E),
    ),
}


def patch_so(filename: str, data: bytes) -> bytes:
    """Return patched libil2cpp.so bytes if filename matches a known split ABI, else unchanged."""
    spec = PATCHES.get(filename)
    if spec is None:
        return data
    offset, expected, replacement = spec
    actual = data[offset:offset + len(expected)]
    if actual != expected:
        raise RuntimeError(f'{filename}: unexpected bytes at 0x{offset:x} ({actual.hex()})')
    print(f'unlimited-coins: patched {filename} at 0x{offset:x} -> {COIN_VALUE:,}')
    return data[:offset] + replacement + data[offset + len(replacement):]
