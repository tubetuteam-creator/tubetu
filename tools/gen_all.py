import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from chars import *

REPO = '/home/claude/tubetu'
OUT = f'{REPO}/assets/pins'
PDFIMG = '/tmp/pin/pdf'
SITE = json.load(open('/tmp/pin/heroes.json'))

F_LAT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
F_AR = '/tmp/fonts/Cairo.ttf'
F_HI = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
F_ZH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'


def font(lang, size, weight='ExtraBold'):
    if lang == 'ar':
        f = ImageFont.truetype(F_AR, size, layout_engine=ImageFont.Layout.RAQM)
        try: f.set_variation_by_name('Bold')
        except Exception: pass
        return f
    if lang == 'hi':
        return ImageFont.truetype(F_HI, size, layout_engine=ImageFont.Layout.RAQM)
    if lang == 'zh':
        return ImageFont.truetype(F_ZH, size, index=2)  # SC
    f = ImageFont.truetype(F_LAT, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def tkw(lang):
    if lang == 'ar':
        return {'direction': 'rtl', 'language': 'ar'}
    if lang == 'hi':
        return {'language': 'hi'}
    return {}


def tlen(d, s, f, lang):
    return d.textlength(s, font=f, **tkw(lang))


def ctext(d, cx, y, s, f, fill, lang):
    w = tlen(d, s, f, lang)
    d.text((cx - w / 2, y), s, font=f, fill=fill, **tkw(lang))


def fit_font(d, s, lang, size, maxw, weight='ExtraBold'):
    while size > 24:
        f = font(lang, size, weight)
        if tlen(d, s, f, lang) <= maxw:
            return f
        size -= 4
    return font(lang, size, weight)


def wrap(d, s, f, lang, maxw):
    if lang == 'zh':
        lines, cur = [], ''
        for ch in s:
            if tlen(d, cur + ch, f, lang) > maxw and cur:
                lines.append(cur); cur = ch
            else:
                cur += ch
        if cur: lines.append(cur)
        return lines
    words, lines, cur = s.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if tlen(d, t, f, lang) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    return lines


def name_role(slug, lang):
    i = LANGS.index(lang)
    if slug in EXTRA:
        return EXTRA[slug][i]
    v = SITE[slug][lang]
    role = v['title'].split(' — ', 1)[-1].split(' | ')[0]
    return v['name'], role


def load_char(src):
    kind, fn = src.split(':')
    p = f'{REPO}/assets/{fn}' if kind == 'site' else f'{PDFIMG}/{fn}'
    return Image.open(p).convert('RGB')


def key_blue(im, bg):
    a = np.asarray(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((b > 120) & (b - r > 70) & (b - g > 70)).astype(np.uint8) * 255
    mask = Image.fromarray(m).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    # despill: pull blue down where it dominates
    a2 = a.copy()
    spill = a2[..., 2] > np.maximum(a2[..., 0], a2[..., 1]) + 10
    a2[..., 2][spill] = np.maximum(a2[..., 0], a2[..., 1])[spill] + 10
    fg = Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8))
    out = Image.new('RGB', im.size, bg)
    out.paste(fg, (0, 0), Image.eval(mask, lambda v: 255 - v))
    return out


def is_blue_bg(im):
    a = np.asarray(im.resize((64, 64))).astype(np.int16)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return np.mean((edge[:, 2] > 150) & (edge[:, 0] < 80)) > 0.5


def rounded(size, r):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return m


HERO_ACCENT = (40, 150, 210)
GANG_ACCENT = (150, 60, 170)


def hero_pin(slug, src, group, lang):
    W, H = 1000, 1500
    accent = HERO_ACCENT if group == 'hero' else GANG_ACCENT
    soft = tuple(int(c * 0.15 + 255 * 0.85) for c in accent)
    img = Image.new('RGB', (W, H), soft)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 150), fill=accent)
    label = (LABEL_HERO if group == 'hero' else LABEL_GANG)[lang]
    ctext(d, W / 2, 38, label, fit_font(d, label, lang, 60, 900), (255, 255, 255), lang)

    ch = load_char(src)
    card_bg = (255, 255, 255)
    if is_blue_bg(ch):
        ch = key_blue(ch, card_bg)
    cw, chh = 880, 880
    card = Image.new('RGB', (cw, chh), card_bg)
    s = min(cw / ch.width, chh / ch.height)
    if ch.width / ch.height > 0.95:  # square/landscape scenes: cover
        s = max(cw / ch.width, chh / ch.height)
    chr_ = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    card.paste(chr_, ((cw - chr_.width) // 2, (chh - chr_.height) // 2))
    sh = Image.new('RGBA', (cw + 40, chh + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, cw + 20, chh + 26), 40, fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img.paste(sh, (40, 170), sh)
    img.paste(card, (60, 185), rounded((cw, chh), 40))

    name, role = name_role(slug, lang)
    fn = fit_font(d, name, lang, 104, 900)
    ctext(d, W / 2, 1085, name, fn, accent if group == 'hero' else (110, 40, 130), lang)
    fr = font(lang, 44, 'Bold')
    lines = wrap(d, role, fr, lang, 880)[:2]
    y = 1215 if len(lines) == 1 else 1195
    for ln in lines:
        ctext(d, W / 2, y, ln, fr, (50, 50, 60), lang)
        y += 60

    d.rectangle((0, 1350, W, H), fill=(30, 30, 40))
    ft = FOOTER[lang]
    ctext(d, W / 2, 1364, ft, fit_font(d, ft, lang, 40, 900, 'Bold'), (255, 255, 255), lang)
    ctext(d, W / 2, 1420, 'tubetu.com', font('en', 52), (255, 214, 70), 'en')
    try:
        logo = Image.open(f'{REPO}/assets/logo.png').convert('RGBA')
        logo.thumbnail((200, 80))
        img.paste(logo, (W - logo.width - 70, 185 + chh - logo.height - 20), logo)
    except Exception:
        pass
    p = f'{OUT}/hero_{slug}_{lang}.jpg'
    img.save(p, quality=88)
    return p


NEW_LA = ['skot', 'nyukh', 'khrustik', 'skupshchik', 'shnyr', 'schyotchik', 'tishka', 'miroshka', 'kozlyonok', 'mama_koza', 'yozhik', 'gus']
SRC = {c[0]: c[1] for c in CHARS}
PAL = [(40,150,210),(240,110,40),(150,60,170),(34,160,90),(220,60,90),(60,120,200)]
RASK_HEROES = [('asila', (236, 72, 153)), ('dobrik', (34, 160, 90)), ('lisko', (245, 140, 30)),
               ('vionka', (140, 70, 220)), ('bugor', (60, 120, 200))]


def lineart(key):
    if not os.path.exists(f'{REPO}/raskraski/{key}.pdf') or key in NEW_LA:
        g = Image.open(f'/tmp/pin/la/{key}.png').convert('L'); a = np.asarray(g); ys, xs = np.where(a < 160)
        return g.crop((max(0, xs.min()-20), max(0, ys.min()-20), min(g.width, xs.max()+20), min(g.height, ys.max()+20))).convert('RGB')
    tmp = f'/tmp/pin/{key}_hi'
    if not os.path.exists(tmp + '.png'):
        subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', f'{REPO}/raskraski/{key}.pdf', tmp], check=True)
    im = Image.open(tmp + '.png').convert('RGB')
    w, h = im.size
    im = im.crop((int(w * 0.04), int(h * 0.085), int(w * 0.96), int(h * 0.90)))
    g = im.convert('L').point(lambda p: 255 if p < 200 else 0)
    bb = g.getbbox()
    if bb:
        im = im.crop((max(0, bb[0] - 20), max(0, bb[1] - 20), min(im.width, bb[2] + 20), min(im.height, bb[3] + 20)))
    return im


def fit(im, mw, mh):
    s = min(mw / im.width, mh / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def rask_pin(key, accent, lang):
    W, H = 1000, 1500
    head, sample, badges = RASK[lang]
    name = name_role(key, lang)[0]
    img = Image.new('RGB', (W, H), tuple(min(255, int(c * 0.18 + 255 * 0.82)) for c in accent))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 250), fill=accent)
    ctext(d, W / 2, 34, head, fit_font(d, head, lang, 64, 900), (255, 255, 255), lang)
    nm = name if lang in ('ar', 'zh', 'hi') else f'«{name}»'
    ctext(d, W / 2, 112, nm, fit_font(d, nm, lang, 96, 900), (255, 255, 255), lang)
    la = lineart(key)
    cw, chh = 590, 1010
    card = Image.new('RGB', (cw, chh), (255, 255, 255))
    lf = fit(la, cw - 60, chh - 60)
    card.paste(lf, ((cw - lf.width) // 2, (chh - lf.height) // 2))
    img.paste(card, (50, 290), rounded((cw, chh), 36))
    ap = f'{REPO}/assets/art-{key}.jpg'
    if os.path.exists(ap):
        art0 = Image.open(ap).convert('RGB')
    else:
        art0 = load_char(SRC[key])
        if is_blue_bg(art0): art0 = key_blue(art0, (255, 255, 255))
    art = fit(art0, 280, 600)
    sw, sh = art.width + 24, art.height + 24
    sc = Image.new('RGB', (sw, sh), (255, 255, 255)); sc.paste(art, (12, 12))
    sx = 50 + cw + (W - 50 - cw - sw) // 2
    img.paste(sc, (sx, 330), rounded((sw, sh), 28))
    cx = sx + sw / 2
    ctext(d, cx, 330 + sh + 14, sample, fit_font(d, sample, lang, 30, 300, 'Bold'), (60, 60, 60), lang)
    by = 330 + sh + 80
    for b in badges:
        ctext(d, cx, by, b, fit_font(d, b, lang, 38, 310), accent, lang)
        by += 52
    d.rectangle((0, 1330, W, H), fill=(30, 30, 40))
    ft = 'TUBETU — ' + FOOTER[lang]
    ctext(d, W / 2, 1350, ft, fit_font(d, ft, lang, 42, 900, 'Bold'), (255, 255, 255), lang)
    ctext(d, W / 2, 1412, 'tubetu.com', font('en', 54), (255, 214, 70), 'en')
    try:
        logo = Image.open(f'{REPO}/assets/logo.png').convert('RGBA'); logo.thumbnail((230, 90))
        img.paste(logo, (W - logo.width - 30, 1330 - logo.height - 20), logo)
    except Exception:
        pass
    p = f'{OUT}/rask_{key}_{lang}.jpg'
    img.save(p, quality=88)
    return p


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    langs = sys.argv[2].split(',') if len(sys.argv) > 2 else LANGS
    for lang in langs:
        if which in ('all', 'hero'):
            for slug, src, group, _ in CHARS:
                hero_pin(slug, src, group, lang)
        if which in ('all', 'rask') and lang != 'ru':
            for k, a in RASK_HEROES:
                rask_pin(k, a, lang)
        if which in ('all', 'rask', 'rasknew'):
            for i, k in enumerate(NEW_LA):
                rask_pin(k, PAL[i % len(PAL)], lang)
        print('done', lang)
