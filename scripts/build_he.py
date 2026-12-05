"""Write the Hebrew translation into one of the game's string-table bundles.

The game draws text left-to-right, so each Hebrew line is converted to visual
order (python-bidi) and pre-wrapped here; letting the game wrap visual-order
text would print the lines bottom-up.
"""
import sys, os, re, glob
import UnityPy
from bidi.algorithm import get_display

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = sys.argv[1]
SLOT = sys.argv[2] if len(sys.argv) > 2 else 'russian'
BS = '\\n'


def load_translation():
    tr = {}
    for line in open(os.path.join(ROOT, 'translation', 'he.tsv'), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#') or '\t' not in line:
            continue
        k, v = line.split('\t', 1)
        tr[int(k)] = v.replace(BS, '\n')
    return tr


def _wrap(line):
    n = len(line)
    if n <= 13:
        return [line]
    k = 2 if n <= 34 else -(-n // 26)
    target = n / k
    out, cur = [], ''
    for w in line.split(' '):
        if cur and len(cur) + 1 + len(w) > target + 3 and len(out) < k - 1:
            out.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w) if cur else w
    out.append(cur)
    return out


def visual(s):
    s = re.sub(r'</?color[^>]*>', '', s)
    lines = []
    for l in s.split('\n'):
        lines.extend(_wrap(l.strip()) if re.search('[֐-׿]', l) else [l])
    return '\n'.join(get_display(l) for l in lines)


def main():
    tr = load_translation()
    src = glob.glob(os.path.join(WORK, 'trx', 'assets', 'aa', 'Android', f'localization-string-tables-{SLOT}*'))[0]
    env = UnityPy.load(src)
    n = 0
    for o in env.objects:
        if o.type.name != 'MonoBehaviour':
            continue
        t = o.read_typetree()
        if 'm_TableData' not in t:
            continue
        for e in t['m_TableData']:
            if e['m_Id'] in tr:
                e['m_Localized'] = visual(tr[e['m_Id']])
                n += 1
        o.save_typetree(t)
    out_dir = os.path.join(WORK, 'mod')
    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, '*.bundle')):
        os.remove(old)
    dst = os.path.join(out_dir, os.path.basename(src))
    open(dst, 'wb').write(env.file.save(packer='lz4'))
    print(f'strings: {n} translated into {os.path.basename(src)}')


if __name__ == '__main__':
    main()
