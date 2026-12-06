"""Gameplay superpowers & magic spells for Temple Run 1.44.0 (arm64-v8a and armeabi-v7a):
- Score multiplier x100 (RecordManager.GetScoreMulitplier -> 100)
- Never fall off cliffs or narrow paths (AllowFallOnCliffs / AllowFallOnNarrows -> false)
- Never stumble or die from stumbling (PlayerManager.Stumble -> ret, AllowSwipeStumbleDeath -> false)
- 1,000m Angel Wings resurrection boost (ResurrectionBoostDistance -> 1000)
- Double & Triple coins spawn from 0m (GetDouble/TripleValueCoinSpawnDistanceForUpgradeLvl -> 0)
- All spells, upgrades, wings, head starts, and characters unlocked at max level 5 (GetPlayerLevelForUpgradeType -> 5)
"""
import struct

ARM64_RET_FALSE = struct.pack('<II', 0x52800000, 0xD65F03C0)   # mov w0, #0; ret
ARM64_RET_5 = struct.pack('<II', 0x528000A0, 0xD65F03C0)       # mov w0, #5; ret
ARM64_RET_100 = struct.pack('<II', 0x52800C80, 0xD65F03C0)     # mov w0, #100; ret
ARM64_RET_1000 = struct.pack('<II', 0x52807D00, 0xD65F03C0)    # mov w0, #1000; ret
ARM64_RET_VOID = struct.pack('<I', 0xD65F03C0)                 # ret

ARMV7_RET_FALSE = struct.pack('<II', 0xE3A00000, 0xE12FFF1E)   # mov r0, #0; bx lr
ARMV7_RET_5 = struct.pack('<II', 0xE3A00005, 0xE12FFF1E)       # mov r0, #5; bx lr
ARMV7_RET_100 = struct.pack('<II', 0xE3A00064, 0xE12FFF1E)     # mov r0, #100; bx lr
ARMV7_RET_1000 = struct.pack('<II', 0xE30003E8, 0xE12FFF1E)    # movw r0, #1000; bx lr
ARMV7_RET_VOID = struct.pack('<I', 0xE12FFF1E)                 # bx lr

PATCHES = {
    'lib/arm64-v8a/libil2cpp.so': [
        ('AllowFallOnCliffs', 0x1297D70, bytes.fromhex('fe0f1ef8f44f01a9d4bf00f0f3b000f0'), ARM64_RET_FALSE),
        ('AllowFallOnNarrows', 0x1297DD4, bytes.fromhex('fe0f1ef8f44f01a9d4bf00f0f3b000f0'), ARM64_RET_FALSE),
        ('AllowSwipeStumbleDeath', 0x129D0D0, bytes.fromhex('fe0f1ef8f44f01a9b4bf00b0d3b000b0'), ARM64_RET_FALSE),
        ('GetScoreMulitplier', 0x12B184C, bytes.fromhex('fe0f1ff88a06009400280011fe0741f8'), ARM64_RET_100),
        ('Stumble', 0x12BDE50, bytes.fromhex('e923bd6dfe0b00f9f44f02a9b4be00b0'), ARM64_RET_VOID),
        ('ResurrectionBoostDistance', 0x1297590, bytes.fromhex('fe0f1ef8f44f01a9d4bf00f0f3b000f0'), ARM64_RET_1000),
        ('DoubleCoinDistance', 0x1298468, bytes.fromhex('fe0f1ef8f44f01a9d4bf00d088ba4c39'), ARM64_RET_FALSE),
        ('TripleCoinDistance', 0x129850C, bytes.fromhex('fe0f1ef8f44f01a9d4bf00d088be4c39'), ARM64_RET_FALSE),
        ('MaxUpgradeLevel', 0x12B362C, bytes.fromhex('ff0301d1fe5f01a9f65702a9f44f03a9'), ARM64_RET_5),
        ('AutoPlayTrampoline', 0x1298470, bytes.fromhex('d4bf00d088ba4c39'), bytes.fromhex('280080521f2003d508a00b39fd7bbaa939deff17')),
        ('StartGameAutoPlay', 0x128FD60, bytes.fromhex('fd7bbaa9fc6f01a9'), bytes.fromhex('c4210014')),
        ('StartRunVelocity', 0x129D1FC, bytes.fromhex('fe0f1ef8f44f01a9b4bf00b0d3b000b0'), bytes.fromhex('8066a8520000271ec0035fd6')),
        ('MaxRunVelocity', 0x129D260, bytes.fromhex('fe0f1ef8f44f01a9b4bf00b0d3b000b0'), bytes.fromhex('8076a8520000271ec0035fd6')),
    ],
    'lib/armeabi-v7a/libil2cpp.so': [
        ('AllowFallOnCliffs', 0xA71598, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), ARMV7_RET_FALSE),
        ('AllowFallOnNarrows', 0xA7160C, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), ARMV7_RET_FALSE),
        ('AllowSwipeStumbleDeath', 0xA78060, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), ARMV7_RET_FALSE),
        ('GetScoreMulitplier', 0xA92540, bytes.fromhex('00482de9af0700eb0a0080e20088bde8'), ARMV7_RET_100),
        ('Stumble', 0xAA23C0, bytes.fromhex('70402de9068b2dedf4519fe50040a0e1'), ARMV7_RET_VOID),
        ('ResurrectionBoostDistance', 0xA70BD4, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), ARMV7_RET_1000),
        ('DoubleCoinDistance', 0xA71E5C, bytes.fromhex('30482de9a4509fe50040a0e105508fe0'), ARMV7_RET_FALSE),
        ('TripleCoinDistance', 0xA71F20, bytes.fromhex('30482de9a4509fe50040a0e105508fe0'), ARMV7_RET_FALSE),
        ('MaxUpgradeLevel', 0xA948A4, bytes.fromhex('f0412de908d04de250729fe50050a0e1'), ARMV7_RET_5),
        ('AutoPlayTrampoline', 0xA71E64, bytes.fromhex('0040a0e105508fe0'), bytes.fromhex('0110a0e30000a0e10c12c0e5f04f2de99ad0ffea')),
        ('StartGameAutoPlay', 0xA660E0, bytes.fromhex('f04f2de904d04de2'), bytes.fromhex('5f2f00ea')),
        ('StartRunVelocity', 0xA781BC, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), bytes.fromhex('000000e3340344e3100a00ee1eff2fe1')),
        ('MaxRunVelocity', 0xA78230, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), bytes.fromhex('000000e3b40344e3100a00ee1eff2fe1')),
        ('StumbleSlowDownPercent', 0xA782A4, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), bytes.fromhex('000000e3800f43e3100a00ee1eff2fe1')),
        ('ResurrectionSlowDownPercent', 0xA70C48, bytes.fromhex('10402de95c409fe504408fe00000d4e5'), bytes.fromhex('000000e3800f43e3100a00ee1eff2fe1')),
    ],
}


def patch_so(filename: str, data: bytes) -> bytes:
    """Apply all superpower binary patches for filename if it is a known libil2cpp.so."""
    items = PATCHES.get(filename)
    if not items:
        return data
    buf = bytearray(data)
    for name, offset, expected, replacement in items:
        actual = bytes(buf[offset:offset + len(expected)])
        if actual != expected:
            raise RuntimeError(f'{filename} {name}: unexpected bytes at 0x{offset:x} ({actual.hex()})')
        buf[offset:offset + len(replacement)] = replacement
        print(f'superpowers: patched {filename} {name} at 0x{offset:x}')
    return bytes(buf)
