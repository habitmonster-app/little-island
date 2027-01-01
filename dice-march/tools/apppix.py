# 다이스 원정대 앱 아이콘 (2027-01-01 "다른 이미지로 해봐" → 얼굴 크게 E안, "e안으로 가고 주사위 지워")
# 사용: python3 apppix.py <dice-march 폴더> <출력 폴더> --app   (앱 아이콘 파일 + 출력 폴더/아이콘_512.png)
#       python3 apppix.py <dice-march 폴더> <출력 폴더> [E F G H] (후보 그림)
import sys, os
ROOT = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["HERO_K"] = "1.2"
import heropix as h, monpix  # noqa
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
A = os.path.join(ROOT, "app/src/main/assets/a")
N = 144
def ld(p): return Image.open(os.path.join(A, p)).convert("RGBA")
def crop(im): return im.crop(im.getbbox())
def outline(im, col=(10, 12, 20, 255)):
    a = np.array(im); al = a[..., 3] > 0
    g = np.zeros_like(al)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): g |= np.roll(np.roll(al, dy, 0), dx, 1)
    o = a.copy(); m = g & ~al; o[m] = col; return Image.fromarray(o)
def hero(id, k="idle", i=0, flip=False, top=None, s=2):
    im = crop(h.draw(id, k, i))
    if top: im = im.crop((0, 0, im.width, top))
    im = outline(im.crop((-1, -1, im.width + 1, im.height + 1)))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((im.width * s, im.height * s), Image.NEAREST)
def radial(c_in, c_out, cx=72, cy=60, r=95):
    y, x = np.mgrid[0:N, 0:N]; t = np.clip(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r, 0, 1)
    t = np.round(t * 7) / 7   # 단계 진 색 (도트 느낌)
    a = np.array(c_in, float) * (1 - t[..., None]) + np.array(c_out, float) * t[..., None]
    im = Image.fromarray(np.dstack([a.astype(np.uint8), np.full((N, N), 255, np.uint8)]), "RGBA")
    rng = np.random.default_rng(3); d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = rng.integers(4, N - 4, 2)
        if t[y, x] > .4: d.point((int(x), int(y)), fill=(230, 225, 200, 255))
    return im
def rays(im, cx, cy, col, n=12, a=70):
    o = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(o)
    import math
    for i in range(n):
        t0 = i * 2 * math.pi / n; t1 = t0 + math.pi / n * .55
        d.polygon([(cx, cy), (cx + 200 * math.cos(t0), cy + 200 * math.sin(t0)), (cx + 200 * math.cos(t1), cy + 200 * math.sin(t1))], fill=col + (a,))
    im.alpha_composite(o); return im
def die(base, x, y, size, name="yellow_6"):
    d = crop(ld("d/%s.png" % name)); d = d.resize((size, round(d.height * size / d.width)), Image.BOX)
    a = np.array(d); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); d = outline(Image.fromarray(a).crop((-1, -1, d.width + 1, d.height + 1)))
    base.alpha_composite(d, (x - d.width // 2, y - d.height // 2))
def put(b, im, cx, y): b.alpha_composite(im, (cx - im.width // 2, y))
def frame(b):
    d = ImageDraw.Draw(b); m = 30
    d.rounded_rectangle((m, m, N - 1 - m, N - 1 - m), 10, outline=(10, 12, 20, 255), width=6)
    d.rounded_rectangle((m + 1, m + 1, N - 2 - m, N - 2 - m), 9, outline=(212, 168, 80, 255), width=3)
    d.rounded_rectangle((m + 2, m + 2, N - 3 - m, N - 3 - m), 8, outline=(250, 222, 150, 255), width=1)
    return b
def E():
    b = radial((92, 70, 150), (14, 16, 38)); b = rays(b, 72, 60, (255, 210, 120), 14, 38)
    put(b, hero("bolt", top=48), 70, 30); return b
def F():
    b = radial((40, 80, 130), (10, 14, 32)); b = rays(b, 72, 56, (255, 220, 150), 12, 30)
    put(b, hero("rumi", top=56, s=2), 44, 26); put(b, hero("bolt", top=48, s=2), 100, 44); die(b, 86, 36, 20); return b
def G():
    b = radial((70, 58, 120), (16, 18, 40)); b = rays(b, 72, 60, (255, 210, 120), 14, 34)
    put(b, hero("bolt", top=44), 68, 38); die(b, 98, 96, 24)
    # 액자 밖은 어두운 남색으로
    m = Image.new("L", (N, N), 255); ImageDraw.Draw(m).rounded_rectangle((32, 32, N - 33, N - 33), 8, fill=0)
    b.paste((14, 16, 38, 255), (0, 0), m); return frame(b)
def H():
    b = radial((150, 40, 40), (24, 8, 16)); b = rays(b, 72, 64, (255, 170, 90), 14, 40)
    put(b, hero("goblin_king", "walk", 0, top=40), 70, 34); die(b, 44, 100, 28, "red_6"); return b
def layers(D):
    """E안 (주사위 뺌) → 앱 아이콘 파일: drawable-nodpi/icon_bg, icon_fg 432 + mipmap ic_launcher 5종"""
    bg = radial((92, 70, 150), (14, 16, 38)); bg = rays(bg, 72, 60, (255, 210, 120), 14, 38)
    fg = Image.new("RGBA", (N, N)); put(fg, hero("bolt", top=48), 70, 30)
    r = os.path.join(D, "app/src/main/res")
    bg.convert("RGB").resize((432, 432), Image.NEAREST).save(r + "/drawable-nodpi/icon_bg.png")
    fg.resize((432, 432), Image.NEAREST).save(r + "/drawable-nodpi/icon_fg.png")
    full = bg.copy(); full.alpha_composite(fg); vis = full.crop((24, 24, 120, 120)).convert("RGB")
    for q, s in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
        vis.resize((s, s), Image.NEAREST if s % 96 == 0 else Image.LANCZOS).save(r + "/mipmap-%s/ic_launcher.png" % q)
    full.crop((8, 8, 136, 136)).convert("RGB").resize((512, 512), Image.NEAREST).save(os.path.join(OUT, "아이콘_512.png"))

C = dict(E=E, F=F, G=G, H=H)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[3:] == ["--app"]: layers(ROOT); sys.exit()
    for k in sys.argv[3:] or C:
        full = C[k]().convert("RGB")
        full.resize((N * 3, N * 3), Image.NEAREST).save(os.path.join(OUT, k + "_full432.png"))
        m = (N - 128) // 2
        full.crop((m, m, m + 128, m + 128)).resize((512, 512), Image.NEAREST).save(os.path.join(OUT, k + "_512.png"))
