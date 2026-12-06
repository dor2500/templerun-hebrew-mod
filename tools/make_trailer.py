"""Cut the mod's trailer from emulator screen recordings.

    python tools/make_trailer.py <dir with gold.mp4 ice.mp4 lava.mp4 neon.mp4> <out.mp4>

The recordings are 1080x2400 `adb shell screenrecord` clips of the modded game
(one per world). Title cards, captions and music are made here; the music comes
from tools/trailer_music.py. Output: 720x1280, 30 fps, H.264 + AAC.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from bidi.algorithm import get_display

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hebrew_logo        # noqa: E402
import trailer_music      # noqa: E402

W, H, FPS = 720, 1280, 30
BOLD = 'C:/Windows/Fonts/ahronbd.ttf'
REG = 'C:/Windows/Fonts/arial.ttf'

INTRO = 3.0
SEGMENTS = [
    # (clip, start, duration, caption)
    ('gold', 0.5, 3.0, 'למקדש יש שם חדש'),
    ('gold', 9.0, 5.0, 'עכשיו עם כביש. ברצינות.'),
    ('ice', 7.0, 4.0, 'מקדש קרח'),
    ('lava', 7.0, 4.0, 'הר געש'),
    ('neon', 7.0, 4.0, 'ניאון לילה'),
    ('MONTAGE', 0, 4.0, '7 עולמות לבחירה'),
    ('neon', 17.0, 4.0, 'חולצת הוואי · גרפיטי · שלטי רכבת'),
]
MONTAGE = [('gold', 16.0), ('ice', 14.0), ('lava', 15.0), ('neon', 13.0), ('ice', 19.0)]
OUTRO = 5.0


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def heb(d, xy, text, font, fill, anchor='mm', stroke=0, stroke_fill=(0, 0, 0)):
    d.text(xy, get_display(text), font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def glow_bg():
    bg = Image.new('RGB', (W, H), (8, 6, 4))
    g = Image.new('L', (W, H), 0)
    ImageDraw.Draw(g).ellipse([-200, H * 0.2, W + 200, H * 0.75], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(160))
    orange = Image.new('RGB', (W, H), (120, 55, 10))
    return Image.composite(orange, bg, g)


def logo(width):
    lg = hebrew_logo.draw()
    return lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)


def card_intro(path):
    im = glow_bg().convert('RGBA')
    d = ImageDraw.Draw(im)
    heb(d, (W // 2, 360), 'מוד מעריצים בעברית מציג', ImageFont.truetype(BOLD, 34), (235, 205, 150))
    lg = logo(640)
    im.alpha_composite(lg, ((W - lg.width) // 2, 470))
    im.convert('RGB').save(path)


def card_outro(path):
    im = glow_bg().convert('RGBA')
    d = ImageDraw.Draw(im)
    lg = logo(620)
    im.alpha_composite(lg, ((W - lg.width) // 2, 250))
    heb(d, (W // 2, 700), '7 עולמות · עברית מלאה · חינם', ImageFont.truetype(BOLD, 40), (255, 225, 150))
    heb(d, (W // 2, 790), 'בונים מהעותק שלכם של המשחק', ImageFont.truetype(BOLD, 30), (230, 230, 230))
    d.text((W // 2, 880), 'github.com/dor2500/templerun-hebrew-mod', font=ImageFont.truetype(REG, 28),
           fill=(140, 200, 255), anchor='mm')
    small = ImageFont.truetype(BOLD, 21)
    heb(d, (W // 2, 1150), 'מוד מעריצים לא רשמי. אינו קשור ל-Imangi Studios.', small, (170, 170, 170))
    heb(d, (W // 2, 1185), 'Temple Run וכל התוכן שלו שייכים ל-Imangi Studios.', small, (170, 170, 170))
    im.convert('RGB').save(path)


def caption(path, text):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BOLD, 54 if len(text) < 20 else 40)
    vis = get_display(text)
    l, t, r, b = d.textbbox((0, 0), vis, font=f)
    tw, th = r - l, b - t
    y = int(H * 0.73)
    pad = 26
    d.rounded_rectangle([(W - tw) // 2 - pad, y - th // 2 - pad, (W + tw) // 2 + pad, y + th // 2 + pad],
                        radius=18, fill=(0, 0, 0, 150))
    d.rectangle([(W - tw) // 2 - pad + 18, y + th // 2 + pad - 8, (W + tw) // 2 + pad - 18, y + th // 2 + pad - 3],
                fill=(255, 150, 30, 255))
    d.text((W // 2, y), vis, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path)


ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '26', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']


def seg_card(img, dur, out, zoom=True):
    # slow push-in on the card, fade in/out
    z = "zoompan=z='min(1+on*0.0009,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d" % (W, H, FPS)
    vf = (z + ',' if zoom else '') + f'fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.4}:d=0.4'
    run('ffmpeg', '-y', '-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', img, '-vf', vf, '-t', str(dur), *ENC, out)


def seg_clip(src, start, dur, cap_png, out, fade=True):
    vf = '[0:v][1:v]overlay=0:0'
    if cap_png is None:
        vf = '[0:v]null'
    if fade:
        vf += f',fade=t=in:st=0:d=0.15,fade=t=out:st={dur - 0.15}:d=0.15'
    args = ['ffmpeg', '-y', '-i', src, '-ss', str(start)]
    if cap_png:
        args = ['ffmpeg', '-y', '-ss', str(start), '-i', src, '-loop', '1', '-framerate', str(FPS), '-i', cap_png]
    run(*args, '-filter_complex', vf, '-t', str(dur), *ENC, out)


def main():
    rec, out = sys.argv[1], sys.argv[2]
    tmp = tempfile.mkdtemp(prefix='trailer_')
    parts = []

    # screenrecord output has a variable frame rate: make constant-rate, cropped copies first
    clips = {}
    for name in ('gold', 'ice', 'lava', 'neon'):
        clips[name] = os.path.join(tmp, name + '_cfr.mp4')
        run('ffmpeg', '-y', '-i', os.path.join(rec, name + '.mp4'),
            '-vf', f'fps={FPS},crop=1080:1920:0:240,scale={W}:{H}', '-c:v', 'libx264', '-crf', '16',
            '-preset', 'fast', '-pix_fmt', 'yuv420p', '-an', clips[name])

    card_intro(os.path.join(tmp, 'intro.png'))
    seg_card(os.path.join(tmp, 'intro.png'), INTRO, os.path.join(tmp, 'p00.mp4'))
    parts.append('p00.mp4')

    total = INTRO
    for i, (clip, start, dur, text) in enumerate(SEGMENTS, 1):
        cap = os.path.join(tmp, f'cap{i}.png')
        caption(cap, text)
        if clip == 'MONTAGE':
            piece = dur / len(MONTAGE)
            for j, (c, s) in enumerate(MONTAGE):
                name = f'p{i:02d}_{j}.mp4'
                seg_clip(clips[c], s, piece, cap, os.path.join(tmp, name), fade=False)
                parts.append(name)
        else:
            name = f'p{i:02d}.mp4'
            seg_clip(clips[clip], start, dur, cap, os.path.join(tmp, name))
            parts.append(name)
        total += dur
        print('segment', i, clip, text)

    card_outro(os.path.join(tmp, 'outro.png'))
    seg_card(os.path.join(tmp, 'outro.png'), OUTRO, os.path.join(tmp, 'p99.mp4'))
    parts.append('p99.mp4')
    total += OUTRO

    video = os.path.join(tmp, 'video.mp4')
    ins = []
    for p in parts:
        ins += ['-i', os.path.join(tmp, p)]
    graph = ''.join(f'[{i}:v]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v]'
    run('ffmpeg', '-y', *ins, '-filter_complex', graph, '-map', '[v]', *ENC, video)

    music = os.path.join(tmp, 'music.wav')
    trailer_music.write(music, trailer_music.make(total))
    run('ffmpeg', '-y', '-i', video, '-i', music, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
        '-shortest', '-movflags', '+faststart', out)
    print('trailer:', out, round(total, 1), 's')


if __name__ == '__main__':
    main()
