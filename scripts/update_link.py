"""Patch the in-game Privacy/Update URL in global-metadata.dat to open the GitHub Releases page."""

OLD_URL = b'https://www.imangistudios.com/privacy/privacy-policy-app.html'
NEW_URL = b'https://github.com/dor2500/templerun-hebrew-mod/releases?v=17'
assert len(OLD_URL) == len(NEW_URL) == 61


def patch_metadata(data: bytes) -> bytes:
    """Replace the 61-byte privacy policy URL with the 61-byte GitHub releases URL."""
    idx = data.find(OLD_URL)
    if idx < 0:
        raise RuntimeError('update_link: target URL not found in global-metadata.dat')
    out = data[:idx] + NEW_URL + data[idx + len(OLD_URL):]
    print('update_link: patched global-metadata.dat ->', NEW_URL.decode())
    return out
