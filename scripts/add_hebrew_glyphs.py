"""Add Hebrew letters (U+05D0..U+05EA) to Temple Run's localized NGUI bitmap fonts.

Renders glyphs from Windows Hebrew fonts into free space of each atlas texture
(extending the texture if full), appends BMGlyph entries to every UIFont that
uses that texture, and writes sharedassets0.assets back out as 1 MiB splits.
"""
import sys, os, struct, glob
import UnityPy
from UnityPy.enums import TextureFormat
from PIL import Image, ImageDraw, ImageFont

S = sys.argv[1]          # work dir
OUT = sys.argv[2]
THEME = sys.argv[3] if len(sys.argv) > 3 else 'golden'   # golden | ice | lava
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_uifont import parse, build

FONTS = 'C:/Windows/Fonts/'
LETTERS = [chr(c) for c in range(0x05D0, 0x05EB)]

# texture path id -> (font path ids, windows font file)
GROUPS = {
    57: ([2337], 'ahronbd.ttf'),          # TempleRunBrushedBold
    78: ([2339, 2364], 'ahronbd.ttf'),    # Temple_Run_Brushed_Localized
    81: ([2358, 2417], 'FRANKB.TTF'),     # Cheboygan
    74: ([2416, 2516], 'davidbd.ttf'),    # Werbrdeutsch_Localized
}

env = UnityPy.load(S + '/trx/assets/bin/Data')
objs = {o.path_id: o for o in env.objects if o.assets_file.name == 'sharedassets0.assets'}


def dims_offset(raw):
    """Byte offset of the BMFont size/base/width/height ints."""
    p = 12 + 4 + 12
    n = struct.unpack_from('<i', raw, p)[0]
    p += 4 + n
    p = (p + 3) & ~3
    p += 12 + 16 + 4
    return p


for tex_pid, (font_pids, fontfile) in GROUPS.items():
    tex = objs[tex_pid].read()
    img = tex.image.convert('RGBA')
    fonts = {pid: (objs[pid], objs[pid].get_raw_data()) for pid in font_pids}
    parsed = {pid: parse(raw) for pid, (o, raw) in fonts.items()}
    first = parsed[font_pids[0]]
    fw, fh = first['w'], first['h']
    s = img.width / fw                     # texture px per font-space px
    used = max(max(g[2] + g[4] for g in p['glyphs']) for p in parsed.values())

    A = [g for g in first['glyphs'] if g[0] == ord('A')][0]
    target_h = round(A[4] * 0.80)          # Hebrew letter height ~ cap height

    # pick a pixel size so that 'ה' is target_h tall
    size = target_h
    for _ in range(30):
        f = ImageFont.truetype(FONTS + fontfile, size)
        b = f.getbbox('ה', anchor='ls')
        h = b[3] - b[1]
        if abs(h - target_h) <= 1:
            break
        size = max(8, round(size * target_h / max(h, 1)))
    f = ImageFont.truetype(FONTS + fontfile, size)

    # render glyphs
    rendered = []
    for ch in LETTERS:
        l, t, r, bt = f.getbbox(ch, anchor='ls')
        w, h = r - l + 2, bt - t + 2
        g = Image.new('RGBA', (w, h), (255, 255, 255, 0))
        ImageDraw.Draw(g).text((1 - l, 1 - t), ch, font=f, fill=(255, 255, 255, 255), anchor='ls')
        adv = round(f.getlength(ch)) + 2
        rendered.append((ch, g, l - 1, t - 1, adv))

    # layout in font space below the used area
    pad = 6
    x, y = pad, used + pad
    row_h = max(g.height for _, g, *_ in rendered)
    places = []
    for ch, g, l, t, adv in rendered:
        if x + g.width + pad > fw:
            x, y = pad, y + row_h + pad
        places.append((ch, g, x, y, l, t, adv))
        x += g.width + pad
    need_h = y + row_h + pad
    new_fh = fh
    if need_h > fh:
        new_fh = ((need_h + 63) // 64) * 64
        ext = Image.new('RGBA', (img.width, round(new_fh * s)), (255, 255, 255, 0))
        ext.paste(img, (0, 0))
        img = ext
        print(f'tex {tex.m_Name}: extended font space {fh}->{new_fh}, texture -> {img.size}')

    for ch, g, gx, gy, l, t, adv in places:
        gi = g if s == 1 else g.resize((max(1, round(g.width * s)), max(1, round(g.height * s))), Image.LANCZOS)
        img.alpha_composite(gi, (round(gx * s), round(gy * s)))

    # append glyph entries to each font using this texture
    for pid in font_pids:
        o, raw = fonts[pid]
        p = parsed[pid]
        p['raw'] = raw
        a = [g for g in p['glyphs'] if g[0] == ord('A')][0]
        baseline = a[6] + a[4]   # offY + height of 'A'
        glyphs = [g for g in p['glyphs'] if not (0x05D0 <= g[0] <= 0x05EA)]
        for ch, g, gx, gy, l, t, adv in places:
            glyphs.append([ord(ch), gx, gy, g.width, g.height, l, baseline + t, adv, 0])
        new_raw = bytearray(build(p, glyphs))
        if new_fh != fh:
            struct.pack_into('<i', new_raw, dims_offset(raw) + 12, new_fh)
        o.set_raw_data(bytes(new_raw))
        print(f'font {pid} {p["sprite"]}: +{len(places)} hebrew glyphs, size {size}px, baseline {baseline}')

    tex.set_image(img, target_format=TextureFormat.ETC2_RGBA8)
    tex.save()

# Idol_Localized: Hebrew "take the idol if you dare / play!" art in the Russian cell
import hebrew_idol
idol = objs[51].read()
idol.set_image(hebrew_idol.make(idol.image), target_format=TextureFormat.ETC2_RGBA8)
idol.save()
print('idol: hebrew title art drawn')

# Hebrew main-menu logo "טמבל רץ" in the mainMenuLogo@2x sprite
import hebrew_logo
t = objs[69].read()
t.set_image(hebrew_logo.apply(t.image), target_format=t.m_TextureFormat)
t.save()
print('logo: hebrew main-menu logo drawn')

# Hebrew end-of-run messages (high score / nice job / try again)
import hebrew_messages
t = objs[77].read()
t.set_image(hebrew_messages.apply(t.image), target_format=t.m_TextureFormat)
t.save()
print('messages: hebrew end-of-run messages drawn')

# Ariel: original portrait in both character-portrait atlases
import ariel_portrait, subway_characters, falafel_portrait, cartoon_characters
for pid in (49, 55):
    t = objs[pid].read()
    t.set_image(cartoon_characters.apply(falafel_portrait.apply(subway_characters.apply(ariel_portrait.apply(t.image)))), target_format=t.m_TextureFormat)
    t.save()
    print('portrait: ariel + falafel-man + subway + cartoon characters drawn into', t.m_Name)

# original restyle: new outfits, Ariel, golden temple stone, autumn trees, violet effects
from restyle import (restyle_runner, restyle_stone, restyle_scarlett, restyle_barry, restyle_zack,
                     restyle_karma, make_falafel, make_ariel, restyle_effects, restyle_trees,
                     restyle_monkeys, hawaii_runner, restyle_spongebob, restyle_spiderman, restyle_goku, restyle_elsa, restyle_flash, restyle_superman, restyle_luffy)
import themes
stone_fn, trees_fn, monkeys_fn = themes.get(THEME)
print('theme:', THEME)
for pid, fn in ((67, hawaii_runner), (61, stone_fn), (58, restyle_scarlett), (75, restyle_barry),
                (66, restyle_zack), (71, restyle_karma), (73, make_falafel), (86, make_ariel),
                (87, restyle_effects), (56, monkeys_fn), (65, restyle_spongebob), (59, restyle_spiderman), (63, restyle_goku), (79, restyle_elsa), (62, restyle_flash), (70, restyle_superman), (82, restyle_luffy)):
    t = objs[pid].read()
    t.set_image(fn(t.image), target_format=t.m_TextureFormat)
    t.save()
    print('restyled', t.m_Name)
import decals   # road markings, station sign, graffiti
import death_bubbles
EXTERNAL = {'wallTexture': lambda i: decals.apply(stone_fn(i)), 'treeTexture': trees_fn}
for o in env.objects:
    if o.type.name == 'Texture2D' and o.assets_file.name != 'sharedassets0.assets':
        t = o.read()
        is_death = 'eathIllustration' in t.m_Name
        if (t.m_Name in EXTERNAL or is_death) and len(o.assets_file.name) == 32:
            fn = (lambda i, n=t.m_Name: death_bubbles.apply(i, n)) if is_death else EXTERNAL[t.m_Name]
            t.set_image(fn(t.image), target_format=t.m_TextureFormat)
            t.save()
            os.makedirs(OUT, exist_ok=True)
            open(OUT + '/' + o.assets_file.name, 'wb').write(o.assets_file.save())
            print('restyled', t.m_Name, 'in', o.assets_file.name)

# write sharedassets0.assets back as splits
sf = objs[2337].assets_file
data = sf.save()
os.makedirs(OUT, exist_ok=True)
for old in glob.glob(OUT + '/sharedassets0.assets.split*'):
    os.remove(old)
CH = 1024 * 1024
n = 0
for i in range(0, len(data), CH):
    open(f'{OUT}/sharedassets0.assets.split{n}', 'wb').write(data[i:i + CH])
    n += 1
print('wrote', n, 'splits,', len(data), 'bytes')
