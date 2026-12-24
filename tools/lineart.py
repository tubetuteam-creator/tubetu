import sys, os
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from gen_all import load_char, is_blue_bg, key_blue
from chars import CHARS


def to_line(im, up=2):
    if is_blue_bg(im):
        im = key_blue(im, (255, 255, 255))
    a = np.asarray(im.convert('RGB'))
    a = cv2.resize(a, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    s = cv2.pyrMeanShiftFiltering(a, 14, 40)
    s = cv2.medianBlur(s, 7)
    lab = cv2.cvtColor(s, cv2.COLOR_RGB2LAB)
    e = np.zeros(a.shape[:2], np.uint8)
    for c in range(3):
        e = np.maximum(e, cv2.Canny(lab[..., c], 30, 90))
        n, lb, st, _ = cv2.connectedComponentsWithStats(e, 8)
    k = np.zeros_like(e)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 60:
            k[lb == i] = 255
    k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), 1)
    return Image.fromarray(cv2.GaussianBlur(255 - k, (3, 3), 0))


if __name__ == '__main__':
    os.makedirs('/tmp/pin/la', exist_ok=True)
    sel = sys.argv[1:] or [c[0] for c in CHARS]
    for slug, src, g, _ in CHARS:
        if slug in sel:
            to_line(load_char(src)).save(f'/tmp/pin/la/{slug}.png')
            print(slug)
