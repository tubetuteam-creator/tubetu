import subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = '/home/claude/tubetu'
OUT = '/home/claude/tubetu/assets/pins'
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'

HEROES = [
    # file key, name shown, accent color
    ('asila', 'Асила', (236, 72, 153)),
    ('dobrik', 'Добрик', (34, 160, 90)),
    ('lisko', 'Лиско', (245, 140, 30)),
    ('vionka', 'Вионка', (140, 70, 220)),
    ('bugor', 'Бугор', (60, 120, 200)),
]


def font(size, weight='ExtraBold'):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def lineart(key):
    tmp = f'/tmp/pin/{key}_hi'
    subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', f'{REPO}/raskraski/{key}.pdf', tmp], check=True)
    im = Image.open(tmp + '.png').convert('RGB')
    w, h = im.size
    # crop off the header (title+logo) and footer (artist line)
    im = im.crop((int(w * 0.04), int(h * 0.085), int(w * 0.96), int(h * 0.90)))
    # trim white margins
    g = im.convert('L').point(lambda p: 255 if p < 200 else 0)
    bb = g.getbbox()
    if bb:
        pad = 20
        im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)))
    return im


def fit(im, maxw, maxh):
    s = min(maxw / im.width, maxh / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def rounded_card(size, radius, fill):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    c = Image.new('RGB', size, fill)
    return c, m


def center_text(d, y, text, f, fill, W):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def make(key, name, accent):
    W, H = 1000, 1500
    bg_top = tuple(min(255, int(c * 0.18 + 255 * 0.82)) for c in accent)
    img = Image.new('RGB', (W, H), bg_top)
    d = ImageDraw.Draw(img)

    # header band
    d.rectangle((0, 0, W, 250), fill=accent)
    center_text(d, 38, 'РАСКРАСКА', font(64), (255, 255, 255), W)
    center_text(d, 112, f'«{name}»', font(96), (255, 255, 255), W)

    # line art card (left, big) and colour sample (right, smaller)
    la = lineart(key)
    card_w, card_h = 590, 1010
    card, mask = rounded_card((card_w, card_h), 36, (255, 255, 255))
    la_f = fit(la, card_w - 60, card_h - 60)
    card.paste(la_f, ((card_w - la_f.width) // 2, (card_h - la_f.height) // 2))
    shadow = Image.new('RGBA', (card_w + 40, card_h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((20, 24, card_w + 20, card_h + 24), 36, fill=(0, 0, 0, 60))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    img.paste(shadow, (30, 270), shadow)
    img.paste(card, (50, 290), mask)

    art = Image.open(f'{REPO}/assets/art-{key}.jpg').convert('RGB')
    art_f = fit(art, 280, 600)
    sw, sh = art_f.width + 24, art_f.height + 24
    sc, sm = rounded_card((sw, sh), 28, (255, 255, 255))
    sc.paste(art_f, (12, 12))
    sx = 50 + card_w + (W - 50 - card_w - sw) // 2
    img.paste(sc, (sx, 330), sm)
    f_small = font(30, 'Bold')
    lab = 'Образец цвета'
    center_x = sx + sw / 2
    d.text((center_x - d.textlength(lab, font=f_small) / 2, 330 + sh + 14), lab, font=f_small, fill=(60, 60, 60))

    # badges right column under sample
    by = 330 + sh + 80
    for line in ['Бесплатно', 'Распечатай', 'или раскрась', 'онлайн']:
        center_text_x = center_x - d.textlength(line, font=font(38)) / 2
        d.text((center_text_x, by), line, font=font(38), fill=accent)
        by += 50

    # footer
    d.rectangle((0, 1330, W, H), fill=(30, 30, 40))
    center_text(d, 1350, 'Мультсериал TUBETU для детей', font(42, 'Bold'), (255, 255, 255), W)
    center_text(d, 1412, 'tubetu.com', font(54), (255, 214, 70), W)

    # logo top-right corner of the header? keep clean: small logo bottom-left of card area
    try:
        logo = Image.open(f'{REPO}/assets/logo.png').convert('RGBA')
        logo = fit(logo, 230, 90)
        img.paste(logo, (W - logo.width - 30, 1330 - logo.height - 20), logo)
    except Exception as e:
        print('logo', e)

    img.save(f'{OUT}/pin_raskraska_{key}.jpg', quality=90)
    print('ok', key)


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for k, n, a in HEROES:
        make(k, n, a)
