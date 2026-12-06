"""Patch the in-game Privacy/Update URL in global-metadata.dat AND hook
OptionsGUI.PrivacyButtonClicked() in libil2cpp.so to trigger direct APK download.
"""
import struct

OLD_URL = b'https://www.imangistudios.com/privacy/privacy-policy-app.html'
NEW_URL = b'https://github.com/dor2500/templerun-hebrew-mod/releases/latest/download/TempleRun-Hebrew-Mod.apk'

PATCHES = {
    'lib/arm64-v8a/libil2cpp.so': (
        0x12F6D7C,
        bytes.fromhex('fe67bca9f85f01a9f65702a9f44f03a9'),
        bytes.fromhex('20b50090008444f90bc24714'),
    ),
    'lib/armeabi-v7a/libil2cpp.so': (
        0xAEA840,
        bytes.fromhex('70402de9e8509fe50040a0e105508fe0'),
        bytes.fromhex('08009fe500008fe0000090e56b1f54ea2c1f9401'),
    ),
}


def patch_metadata(data: bytes) -> bytes:
    """Point the privacy policy StringLiteral to the direct latest APK download URL."""
    idx = data.find(OLD_URL)
    if idx < 0:
        raise RuntimeError('update_link: target URL not found in global-metadata.dat')
    sl_off, sl_sz, sld_off, _ = struct.unpack_from('<IIII', data, 8)
    rel_idx = idx - sld_off
    target_entry = struct.pack('<II', len(OLD_URL), rel_idx)
    entry_pos = data.find(target_entry, sl_off, sl_off + sl_sz)
    if entry_pos < 0:
        raise RuntimeError('update_link: StringLiteral entry not found in global-metadata.dat')
    buf = bytearray(data)
    new_rel = len(buf) - sld_off
    buf.extend(NEW_URL)
    struct.pack_into('<II', buf, entry_pos, len(NEW_URL), new_rel)
    struct.pack_into('<I', buf, 20, len(buf) - sld_off)
    print('update_link: patched global-metadata.dat ->', NEW_URL.decode())
    return bytes(buf)


def patch_so(filename: str, data: bytes) -> bytes:
    """Hook OptionsGUI.PrivacyButtonClicked to call Application.OpenURL(download_url) directly."""
    spec = PATCHES.get(filename)
    if spec is None:
        return data
    offset, expected, replacement = spec
    actual = data[offset:offset + len(expected)]
    if actual != expected:
        raise RuntimeError(f'{filename}: unexpected bytes at 0x{offset:x} ({actual.hex()})')
    print(f'update_link: hooked {filename} PrivacyButtonClicked at 0x{offset:x} -> OpenURL')
    return data[:offset] + replacement + data[offset + len(replacement):]
