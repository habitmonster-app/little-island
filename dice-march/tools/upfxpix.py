#!/usr/bin/env python3
"""강화 연출 도트 그림 (2027-01-02 사용자 "저런 이미지들은 고품질로").
영웅·몬스터와 같은 굵은 도트, 같은 어두운 테두리(1A1020), 광택 없이 계단 명암.
  python3 upfxpix.py <assets/a>
만드는 것:
  u/big_ok.png  대성공 도장 (별 터짐 + "대성공!" + "+3레벨"), 화면에 6배로 그려요
  u/aura.png    무기 빛 24칸 x 6장, 줄 0 하얀 반짝(Lv10) / 1 푸른 불꽃(Lv25) / 2 금빛 불꽃(Lv50)
  u/slash.png   휘두른 궤적 48칸 x 4장, 줄 0 푸른 / 1 금빛
"""
import math, sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else 'app/src/main/assets/a'
FONT = os.path.join(os.path.dirname(__file__), '..', 'app', 'src', 'main', 'assets', 'galmuri11b.ttf')
if not os.path.exists(FONT):
    FONT = os.path.join(os.path.dirname(__file__), '..', '..', 'app', 'src', 'main', 'assets', 'galmuri11b.ttf')
INK = (26, 16, 32, 255)
# 계단 명암 (밝음 → 어두움). 게임 금색(FFD23F, FFE08A)과 지팡이 빛 색에서 골랐어요
GOLD = [(255, 250, 222), (255, 232, 138), (255, 210, 63), (232, 150, 44), (178, 86, 30)]
BLUE = [(240, 250, 255), (178, 228, 255), (120, 200, 255), (62, 128, 222), (36, 66, 150)]
WHITE = [(255, 255, 255), (236, 240, 255), (196, 206, 240), (140, 150, 200), (90, 96, 150)]


def outline(im, col=INK):
    """투명 칸 중 그림에 닿은 칸을 테두리 색으로 (8방향)"""
    w, h = im.size; src = im.load(); o = im.copy(); p = o.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3]: continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h and src[xx, yy][3] > 0 and src[xx, yy][:3] != col[:3]:
                        p[x, y] = col; break
                else: continue
                break
    return o


def text_px(s, size):
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(s)
    im = Image.new('L', (r - l + 2, b - t + 2), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((1 - l, 1 - t), s, font=f, fill=255)
    return im


def big_ok():
    W, H = 104, 60
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
    cx, cy = W / 2, H / 2 - 2
    # 별 터짐: 16갈래, 긴 것과 짧은 것이 번갈아. 가로로 넓게
    for y in range(H):
        for x in range(W):
            dx, dy = (x + .5 - cx) / 1.7, (y + .5 - cy)
            a = math.atan2(dy, dx); r = math.hypot(dx, dy)
            k = (math.cos(a * 8) + 1) / 2
            R = 17 + 11 * k ** 3 + (3 if int((a + 7) * 8 / math.pi) % 2 else 0) * k
            if r < R:
                t = r / R
                c = GOLD[1] if t < .5 else GOLD[2] if t < .72 else GOLD[3] if t < .9 else GOLD[4]
                p[x, y] = c + (255,)
    # 가운데 어두운 판 (글씨가 잘 보이게)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 18, W - 17, 41), 4, fill=(74, 36, 30, 255))
    d.rounded_rectangle((17, 19, W - 18, 40), 3, fill=(110, 52, 34, 255))
    d.line((19, 20, W - 20, 20), fill=(150, 78, 44, 255))
    # 글씨: 위에서 아래로 흰 → 노랑 → 주황 계단
    tm = text_px('대성공!', 12); tw, th = tm.size
    ox, oy = int(cx - tw / 2), 20
    txt = Image.new('RGBA', im.size, (0, 0, 0, 0)); tp = txt.load(); mp = tm.load()
    for y in range(th):
        c = GOLD[0] if y < 4 else GOLD[1] if y < 7 else GOLD[2] if y < 10 else GOLD[3]
        for x in range(tw):
            if mp[x, y] > 128: tp[ox + x, oy + y] = c + (255,)
    # 1칸 아래 그림자 + 테두리
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sp = sh.load()
    for y in range(H - 1):
        for x in range(W):
            if tp[x, y][3]: sp[x, y + 1] = INK
    im.alpha_composite(sh); im.alpha_composite(txt)
    im = outline(im)
    # "+3레벨" 작은 띠
    sm = text_px('+3레벨', 10); sw, shh = sm.size
    bx0, by0 = int(cx - sw / 2) - 3, 43
    d = ImageDraw.Draw(im)
    d.rectangle((bx0, by0, bx0 + sw + 5, by0 + shh + 2), fill=INK)
    d.rectangle((bx0 + 1, by0 + 1, bx0 + sw + 4, by0 + shh + 1), fill=(62, 110, 88, 255))
    d.line((bx0 + 1, by0 + 1, bx0 + sw + 4, by0 + 1), fill=(96, 150, 118, 255))
    q = im.load(); m2 = sm.load()
    for y in range(shh):
        for x in range(sw):
            if m2[x, y] > 128: q[bx0 + 3 + x, by0 + 1 + y] = (255, 255, 255, 255)
    # 반짝이 4개 (흰 십자)
    for (sx, sy) in ((10, 12), (W - 12, 14), (14, 48), (W - 15, 46)):
        for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            q[sx + dx, sy + dy] = (255, 255, 255, 255)
    return im


def flame(pal, f, cell=24, sparkle=False):
    im = Image.new('RGBA', (cell, cell), (0, 0, 0, 0)); p = im.load()
    if sparkle:   # Lv10: 하얀 반짝이들이 위로 떠올라요
        for k in range(4):
            ph = (f / 6 + k * .27) % 1
            x = int(5 + (k * 7) % 15 + math.sin(ph * 6 + k) * 1.5); y = int(cell - 3 - ph * (cell - 5))
            big = (f + k) % 3 == 0
            arm = 2 if big else 1
            for i in range(-arm, arm + 1):
                for (xx, yy) in ((x + i, y), (x, y + i)):
                    if 0 <= xx < cell and 0 <= yy < cell: p[xx, yy] = (pal[0] if i == 0 else pal[2]) + (255,)
        return outline(im, (60, 64, 110, 200))
    for y in range(cell):
        t = 1 - y / (cell - 1)   # 0 = 바닥, 1 = 꼭대기
        w = 7.5 * (1 - t) ** .8 + .5
        off = math.sin(t * 5.5 + f * 1.05) * 2.2 * t
        cx = cell / 2 + off
        for x in range(cell):
            d = abs(x + .5 - cx) / max(w, .01)
            if d < 1 and (t < .93 or (f + x) % 2):
                v = d * .8 + t * .45
                i = 0 if v < .3 else 1 if v < .52 else 2 if v < .74 else 3
                p[x, y] = pal[i] + (255,)
    # 날리는 불똥 둘
    for k in range(2):
        ph = (f / 6 + k * .5) % 1
        x = int(cell / 2 + (k * 2 - 1) * (4 + ph * 4)); y = int(cell * .45 - ph * cell * .45)
        if 0 <= y < cell: p[x, y] = pal[1] + (255,)
    return outline(im, pal[4] + (255,))


def slash(pal, f, cell=48):
    im = Image.new('RGBA', (cell, cell), (0, 0, 0, 0)); p = im.load()
    cx, cy = 14, cell / 2
    span = [.45, .85, 1, 1][f]; fade = [0, 0, .25, .6][f]
    R0, R1 = 14, 22
    for y in range(cell):
        for x in range(cell):
            dx, dy = x + .5 - cx, y + .5 - cy
            r = math.hypot(dx, dy); a = math.atan2(dy, dx)   # -pi/2 위 .. pi/2 아래
            u = (a + 1.35) / 2.7   # 0 = 위 끝, 1 = 아래 끝
            if not (0 <= u <= span): continue
            th = (R1 - R0) * math.sin(math.pi * min(1, u / max(span, .01))) ** .7
            rin = R1 - th - 1
            if rin <= r <= R1 and u >= fade:
                q = (r - rin) / max(R1 - rin, .5)
                i = 0 if q > .7 else 1 if q > .4 else 2
                p[x, y] = pal[i] + (255,)
    return outline(im, pal[4] + (255,))


def main():
    u = os.path.join(OUT, 'u'); os.makedirs(u, exist_ok=True)
    big_ok().save(os.path.join(u, 'big_ok.png'))
    a = Image.new('RGBA', (24 * 6, 24 * 4), (0, 0, 0, 0))
    for f in range(6):
        a.alpha_composite(flame(WHITE, f, sparkle=True), (f * 24, 0))
        a.alpha_composite(flame(BLUE, f), (f * 24, 24))
        a.alpha_composite(flame(GOLD, f), (f * 24, 48))
    a.save(os.path.join(u, 'aura.png'))
    s = Image.new('RGBA', (48 * 4, 48 * 2), (0, 0, 0, 0))
    for f in range(4):
        s.alpha_composite(slash(BLUE, f), (f * 48, 0)); s.alpha_composite(slash(GOLD, f), (f * 48, 48))
    s.save(os.path.join(u, 'slash.png'))


if __name__ == '__main__':
    main()
