"""Build the Hebrew Temple Run mod from YOUR OWN copy of the game.

    python build.py <path to Temple Run .apkm> [--work DIR] [--install] [--theme golden|ice|lava|desert|candy|neon|toxic]

Nothing from the game is stored in this repository: the script unpacks the
.apkm you supply, patches it, and writes signed APKs to <work>/out.
"""
import argparse, base64, glob, json, os, re, shutil, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(ROOT, 'scripts')
SDK = os.environ.get('ANDROID_HOME') or os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Android', 'Sdk')


def tool(name):
    bt = sorted(glob.glob(os.path.join(SDK, 'build-tools', '*')))
    if not bt:
        sys.exit('Android SDK build-tools not found; set ANDROID_HOME')
    for ext in ('.exe', '.bat', ''):
        p = os.path.join(bt[-1], name + ext)
        if os.path.exists(p):
            return p
    sys.exit(f'{name} not found in {bt[-1]}')


def run(*cmd):
    print('>', ' '.join(os.path.basename(c) if i == 0 else c for i, c in enumerate(cmd)))
    subprocess.run(cmd, check=True)


def unpack(apkm, work):
    tr = os.path.join(work, 'tr')
    zipfile.ZipFile(apkm).extractall(tr)
    z = zipfile.ZipFile(os.path.join(tr, 'base.apk'))
    for i in z.infolist():
        if i.filename.startswith('assets/'):
            z.extract(i, os.path.join(work, 'trx'))
    print('unpacked', apkm)


def zero_catalog_crc(work):
    """The game verifies string-table bundles by CRC; CRC 0 disables the check.
    Values are padded with spaces so byte offsets in the catalog stay the same."""
    src = os.path.join(work, 'trx', 'assets', 'aa', 'catalog.json')
    c = json.load(open(src, encoding='utf-8'))
    ex = base64.b64decode(c['m_ExtraDataString'])
    key = '"m_Crc":'.encode('utf-16-le')
    out, i, n = bytearray(), 0, 0
    while True:
        j = ex.find(key, i)
        if j < 0:
            out += ex[i:]
            break
        out += ex[i:j + len(key)]
        k = j + len(key)
        digits = 0
        while k + 1 < len(ex) and 0x30 <= ex[k] <= 0x39 and ex[k + 1] == 0:
            k += 2
            digits += 1
        out += ('0' + ' ' * (digits - 1)).encode('utf-16-le')
        i, n = k, n + 1
    c['m_ExtraDataString'] = base64.b64encode(bytes(out)).decode()
    dst = os.path.join(work, 'mod_cat', 'catalog.json')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(c, open(dst, 'w', encoding='utf-8'), separators=(',', ':'))
    print('catalog: CRC checks disabled on', n, 'bundles')
    return dst


def sign(work, apks):
    ks = os.path.join(work, 'mod.jks')
    if not os.path.exists(ks):
        run('keytool', '-genkeypair', '-keystore', ks, '-alias', 'mod', '-keyalg', 'RSA', '-keysize', '2048',
            '-validity', '10000', '-storepass', 'modpass', '-keypass', 'modpass', '-dname', 'CN=TempleRunHebrewMod')
    out = os.path.join(work, 'out')
    os.makedirs(out, exist_ok=True)
    res = []
    for src, name in apks:
        dst = os.path.join(out, name)
        run(tool('zipalign'), '-f', '-p', '4', src, dst)
        run(tool('apksigner'), 'sign', '--ks', ks, '--ks-pass', 'pass:modpass', dst)
        res.append(dst)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('apkm')
    ap.add_argument('--work', default=os.path.join(ROOT, 'work'))
    ap.add_argument('--install', action='store_true', help='adb install-multiple the result')
    ap.add_argument('--theme', choices=('golden', 'ice', 'lava', 'desert', 'candy', 'neon', 'toxic'), default='golden',
                    help='world look (see scripts/themes.py)')
    ap.add_argument('--unlimited-coins', action='store_true',
                    help='patch RecordManager.GetCoinCount to return 99,999,999')
    ap.add_argument('--no-ads', action='store_true',
                    help='patch RecordManager.GetNoAds to return true')
    ap.add_argument('--superpowers', action='store_true',
                    help='x100 score multiplier, no-fall cliffs/narrows, no-stumble')
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    if os.path.exists(os.path.join(work, 'trx')):
        shutil.rmtree(os.path.join(work, 'trx'))
    unpack(a.apkm, work)
    catalog = zero_catalog_crc(work)
    py = [sys.executable, '-I']
    run(*py, os.path.join(SCRIPTS, 'build_he.py'), work, 'russian')
    mod_data = os.path.join(work, 'mod_data')
    if os.path.exists(mod_data):
        shutil.rmtree(mod_data)
    run(*py, os.path.join(SCRIPTS, 'add_hebrew_glyphs.py'), work, mod_data, a.theme)
    rootdir = os.path.join(work, 'mod_root')
    os.makedirs(rootdir, exist_ok=True)
    run(*py, os.path.join(SCRIPTS, 'app_label.py'), os.path.join(work, 'tr', 'base.apk'),
        os.path.join(rootdir, 'resources.arsc'))
    bundle = glob.glob(os.path.join(work, 'mod', '*.bundle'))[0]
    base_u = os.path.join(work, 'base_unsigned.apk')
    run(*py, os.path.join(SCRIPTS, 'repack2.py'), os.path.join(work, 'tr', 'base.apk'), base_u, bundle, catalog,
        os.path.join(work, 'mod_data'), rootdir)
    apks = [(base_u, 'base.apk')]
    sys.path.insert(0, SCRIPTS)
    from update_link import patch_so as patch_update_link
    so_patchers = [patch_update_link]
    if a.unlimited_coins:
        sys.path.insert(0, SCRIPTS)
        from unlimited_coins import patch_so as patch_coins
        so_patchers.append(patch_coins)
    if a.no_ads:
        sys.path.insert(0, SCRIPTS)
        from no_ads import patch_so as patch_no_ads
        so_patchers.append(patch_no_ads)
    if a.superpowers:
        sys.path.insert(0, SCRIPTS)
        from superpowers import patch_so as patch_superpowers
        so_patchers.append(patch_superpowers)
    for split in sorted(glob.glob(os.path.join(work, 'tr', 'split_config.*.apk'))):
        stripped = os.path.join(work, os.path.basename(split).replace('.apk', '_unsigned.apk'))
        zi, zo = zipfile.ZipFile(split), zipfile.ZipFile(stripped, 'w')
        for i in zi.infolist():
            if re.match(r'META-INF/.*\.(SF|RSA|EC|DSA|MF)$', i.filename):
                continue
            data = zi.read(i.filename)
            for patch_fn in so_patchers:
                data = patch_fn(i.filename, data)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type, ni.external_attr = i.compress_type, i.external_attr
            zo.writestr(ni, data)
        zo.close()
        apks.append((stripped, os.path.basename(split)))
    out = sign(work, apks)
    print('\nDone. Signed APKs:')
    for p in out:
        print('  ', p)
    if a.install:
        adb = os.path.join(SDK, 'platform-tools', 'adb')
        run(adb, 'install-multiple', '-r', *out)


if __name__ == '__main__':
    main()
