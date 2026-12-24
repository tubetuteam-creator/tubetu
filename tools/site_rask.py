"""Add new colouring pages to tubetu.com: PDF for print, PNG lines+mask for online colouring, thumbnail."""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from gen_all import font, name_role

REPO = '/home/claude/tubetu'
NEW = ['skot', 'nyukh', 'khrustik', 'skupshchik', 'shnyr', 'schyotchik', 'tishka',
       'miroshka', 'kozlyonok', 'mama_koza', 'yozhik', 'gus']
# file-safe keys on the site
KEY = {'mama_koza': 'mama-koza'}


def crop_lines(slug):
    g = Image.open(f'/tmp/pin/la/{slug}.png').convert('L')
    a = np.asarray(g)
    ys, xs = np.where(a < 160)
    pad = 20
    return g.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(g.width, xs.max() + pad), min(g.height, ys.max() + pad)))


def make(slug):
    k = KEY.get(slug, slug)
    g = crop_lines(slug)
    name_ru = name_role(slug, 'ru')[0]
    # --- online: lines (RGBA black + alpha) and wall mask, height 1000
    h = 1000
    w = int(g.width * h / g.height)
    gl = g.resize((w, h), Image.LANCZOS)
    a = 255 - np.asarray(gl)
    lines = np.zeros((h, w, 4), np.uint8); lines[..., 3] = a
    Image.fromarray(lines, 'RGBA').save(f'{REPO}/raskraska/img/{k}.png', optimize=False)
    wall = (a > 70).astype(np.uint8) * 255
    wall = cv2.dilate(wall, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), 1)
    wall = cv2.morphologyEx(wall, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = np.zeros((h, w, 4), np.uint8); m[..., 3] = wall
    Image.fromarray(m, 'RGBA').save(f'{REPO}/raskraska/img/{k}-m.png', optimize=False)
    # --- thumbnail 640x480
    th = Image.new('RGB', (640, 480), 'white')
    t = g.copy(); t.thumbnail((600, 460), Image.LANCZOS)
    th.paste(t.convert('RGB'), ((640 - t.width) // 2, (480 - t.height) // 2))
    th.save(f'{REPO}/assets/col-{k}.jpg', quality=88)
    # --- A4 PDF at 150 dpi
    land = g.width > g.height * 1.05
    PW, PH = (1754, 1240) if land else (1240, 1754)
    page = Image.new('RGB', (PW, PH), 'white')
    d = ImageDraw.Draw(page)
    d.text((70, 50), f'Раскрась: {name_ru}', font=font('ru', 64, 'Bold'), fill='black')
    try:
        logo = Image.open(f'{REPO}/assets/logo.png').convert('RGBA'); logo.thumbnail((260, 110))
        page.paste(logo, (PW - logo.width - 60, 30), logo)
    except Exception:
        pass
    area_w, area_h = PW - 140, PH - 330
    t = g.copy(); s = min(area_w / t.width, area_h / t.height)
    t = t.resize((int(t.width * s), int(t.height * s)), Image.LANCZOS)
    page.paste(t.convert('RGB'), ((PW - t.width) // 2, 170 + (area_h - t.height) // 2))
    f2 = font('ru', 34, 'SemiBold')
    d.text((70, PH - 100), 'Художник: ________________   Возраст: ____', font=f2, fill='black')
    d.text((PW - 70 - d.textlength('tubetu.com', font=f2), PH - 100), 'tubetu.com', font=f2, fill='black')
    page.save(f'{REPO}/raskraski/{k}.pdf', resolution=150)
    return k


if __name__ == '__main__':
    for s in NEW:
        print(make(s))
