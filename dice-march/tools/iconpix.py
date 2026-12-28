# 다이스 원정대 강화 탭 아이콘 (2026-12-28 "그림 이모티콘 퀄리티 높일 수 있어?")
# 크게(256) 그려서 48x48 로 줄이고 (영웅 얼굴 그림과 같은 도트 크기), 색을 게임 그림(영웅·몬스터·아이템)에서 뽑은 64색으로만 칠해요.
# 2026-12-28 "우리 그림체랑 저게 맞아?": 매끈한 빛·원색을 빼고, 색을 가라앉히고, 단계 진 음영 + 어두운 테두리로 영웅·몬스터와 맞춤
# 사용: python3 iconpix.py <assets/a 폴더> [--view out.png]
#   u/ico_daily, ico_book, ico_goal, ico_rec, ico_t0..3 (훈련), ico_z0..5 (구역 수련), ico_tower
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
B = 256; S = 48; K = B // S   # 48 = 메뉴 영웅 얼굴 그림과 같은 도트 크기
def C(h, a=255): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
INK = C("0a0d12")

PAL = np.array([C(h)[:3] for h in ['eff3f4', 'f9f1cf', 'ece2d6', 'fadf9e', 'efd0a8', 'f6cc60', 'f1b494', 'e8b242', 'c9ded4', 'c2c2ba', '9bd5c3', '95bfaa', 'c9ada2', 'd39f42', '9fa9a0', '6cabb4', 'df9270', 'b18c79', 'd16e66', 'a46d59', '8b938f', '897f89', '896786', '886336', '6b8d9a', '4690ba', '69757e', '47757f', '61648b', '6a624d', '3c6199', '3d6059', '9f4e52', '715045', 'a2322e', '703231', '574a69', '59452b', '543756', '582428', '2f4f79', '344c50', '393b55', '40382c', '3a2d51', '3d2c22', '322034', '351628', '234660', '1f3a59', '1d2a3e', '211a28', '141724', '1a1118', '1e0f0f', '111119', '111012', '160c12', '120911', '110b13', '0d0d12', '0d080f', '0a0b12', '08060e']], float)

def grad(c0, c1, ang=135):
    """왼쪽 위 c0 → 오른쪽 아래 c1"""
    y, x = np.mgrid[0:B, 0:B] / (B - 1)
    a = math.radians(ang); t = (x * -math.cos(a) + y * math.sin(a))
    t = (t - t.min()) / (t.max() - t.min())
    c0 = np.array(C(c0), float); c1 = np.array(C(c1), float)
    return Image.fromarray((c0 * (1 - t[..., None]) + c1 * t[..., None]).astype(np.uint8), "RGBA")

class Ic:
    def __init__(s): s.im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    def mask(s): return Image.new("L", (B, B), 0)
    def fill(s, m, c0, c1=None, ang=135):
        src = grad(c0, c1 or c0, ang); s.im.paste(src, (0, 0), m)
    def shape(s, kind, pts, c0, c1=None, ang=135, **kw):
        m = s.mask(); d = ImageDraw.Draw(m)
        getattr(d, kind)(pts, fill=255, **kw); s.fill(m, c0, c1, ang); return m
    def line(s, pts, col, w):
        d = ImageDraw.Draw(s.im); d.line(pts, fill=C(col), width=w, joint="curve")
    def done(s, shadow=False):
        # 칸에 꽉 차게 (2026-12-28 "크게 채우고"): 그림 있는 부분만 정사각형으로 잘라 48칸 가득 채워요 (도트 굵기는 그대로 48칸)
        bb = s.im.getchannel("A").point(lambda v: 255 if v > 100 else 0).getbbox()
        if bb:
            cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2; h = max(bb[2] - bb[0], bb[3] - bb[1]) / 2 * 48 / 46   # 테두리 1칸씩 자리
            src = s.im.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h)))
        else: src = s.im
        small = src.resize((S, S), Image.BOX)
        a = np.array(small)
        # 색 가라앉히기 (밤 분위기) → 게임 64색 중 가장 가까운 색
        rgb = a[..., :3].astype(float); g = rgb.mean(-1, keepdims=True)
        # 영웅 그림처럼 가장자리 음영: 오른쪽·아래 가장자리는 어둡게, 왼쪽·위는 조금 밝게
        k0 = a[..., 3] > 100
        def nb(dy, dx): z = np.zeros_like(k0); ys = slice(max(0, dy), S + min(0, dy)); yd = slice(max(0, -dy), S + min(0, -dy)); xs = slice(max(0, dx), S + min(0, dx)); xd = slice(max(0, -dx), S + min(0, -dx)); z[yd, xd] = k0[ys, xs]; return z
        dark = k0 & (~nb(1, 0) | ~nb(0, 1)); lite = k0 & (~nb(-1, 0) | ~nb(0, -1)) & ~dark
        rgb[dark] *= .72; rgb[lite] = rgb[lite] * .85 + 255 * .15
        rgb = (g + (rgb - g) * 1.0) * .95
        d = ((rgb[..., None, :] - PAL[None, None]) ** 2 * np.array([.3, .59, .11])).sum(-1)
        a[..., :3] = PAL[d.argmin(-1)].astype(np.uint8)
        al = a[..., 3]
        keep = al > 100
        a[..., 3] = np.where(keep, 255, 0)
        # 색을 조금 정리 (반투명 섞인 가장자리 색이 탁하지 않게)
        rgb = a[..., :3].astype(float)
        sat = np.where(keep[..., None], rgb, 0)
        a[..., :3] = sat.clip(0, 255).astype(np.uint8)
        k = keep; e = k.copy()
        e[1:] |= k[:-1]; e[:-1] |= k[1:]; e[:, 1:] |= k[:, :-1]; e[:, :-1] |= k[:, 1:]
        a[e & ~k] = INK
        if shadow:
            sh = np.zeros((S, S), bool)
            for y in range(S - 7, S - 1):
                for x in range(8, S - 8):
                    if ((x + .5 - S / 2) / 22) ** 2 + ((y + .5 - (S - 4)) / 2.6) ** 2 <= 1: sh[y, x] = True
            occ = a[..., 3] > 0
            a[sh & ~occ] = (0, 0, 0, 105)
        return Image.fromarray(a)

def shine(ic, box, a=150):
    return   # 광택은 넣지 않아요 (게임 그림처럼 단계 음영만)
    m = ic.mask(); ImageDraw.Draw(m).ellipse(box, fill=a); m = m.filter(ImageFilter.GaussianBlur(6))
    ic.im.paste(Image.new("RGBA", (B, B), (255, 255, 255, 255)), (0, 0), Image.fromarray((np.array(m) * (np.array(ic.im)[..., 3] > 0)).astype(np.uint8)))

# ---------- 아이콘들 ----------
def daily():
    ic = Ic()
    ic.shape("rounded_rectangle", (52, 44, 204, 212), "fbf1d6", "cdb68a", radius=6)
    for y in (32, 196):
        ic.shape("rounded_rectangle", (38, y, 218, y + 30), "f3e2b8", "9a7d4f", ang=90, radius=14)
        ic.shape("ellipse", (30, y, 52, y + 30), "c9a86e", "6e5532"); ic.shape("ellipse", (204, y, 226, y + 30), "c9a86e", "6e5532")
    for i, y in enumerate((86, 122, 158)):
        ic.shape("rounded_rectangle", (70, y - 8, 94, y + 14), "9fe08a" if i < 2 else "e8dcc0", "4f9a48" if i < 2 else "b8a888", radius=4)
        if i < 2: ic.line([(74, y + 2), (81, y + 9), (92, y - 6)], "ffffff", 6)
        ic.shape("rounded_rectangle", (104, y - 1, 176 - i * 14, y + 7), "8a7656", radius=3)
    ic.shape("ellipse", (150, 160, 214, 224), "ff7a66", "8e1f1a")
    ic.shape("polygon", [(160, 210), (152, 246), (172, 232), (182, 246), (186, 210)], "c23a2c", "7a1612")
    ic.shape("regular_polygon", (182, 192, 16), "ffd2a8", "c84a3a", n_sides=5) if False else ic.shape("ellipse", (170, 180, 194, 204), "ffb09a", "c0453a")
    return ic.done()

def book():
    ic = Ic()
    ic.shape("rounded_rectangle", (62, 30, 214, 222), "efe3c4", "a8936a", radius=10)
    ic.shape("rounded_rectangle", (46, 24, 198, 216), "8a6fd0", "2f2366", radius=12)
    ic.shape("rectangle", (46, 24, 70, 216), "5a46a0", "231a4f")
    for y in (40, 186): ic.shape("rectangle", (78, y, 182, y + 8), "f2d27a", "a87a2a")
    # 몬스터 얼굴 (슬라임)
    ic.shape("chord", (88, 70, 176, 170), "a8f08a", "2f8a3a", start=180, end=360)
    ic.shape("rectangle", (88, 119, 176, 150), "7fd46a", "2f8a3a")
    ic.shape("ellipse", (104, 104, 124, 128), "ffffff"); ic.shape("ellipse", (140, 104, 160, 128), "ffffff")
    ic.shape("ellipse", (110, 112, 120, 126), "14202a"); ic.shape("ellipse", (146, 112, 156, 126), "14202a")
    shine(ic, (60, 30, 120, 70), 90)
    return ic.done()

def goal():
    ic = Ic()
    ic.shape("pieslice", (58, -10, 198, 150), "fff0a8", "b07a18", start=0, end=180)
    ic.shape("rectangle", (58, 30, 198, 72), "fff0a8", "b07a18")
    for x0 in (22, 186):
        ic.shape("ellipse", (x0, 44, x0 + 48, 106), "e8b84a", "8a5a10", width=0)
        ic.shape("ellipse", (x0 + 12, 56, x0 + 36, 94), "000000", None)
    ic.im = Image.fromarray(np.where((np.array(ic.im)[..., :3].sum(-1) == 0)[..., None] & (np.array(ic.im)[..., 3:] > 0), 0, np.array(ic.im)).astype(np.uint8))
    ic.shape("rectangle", (114, 140, 142, 178), "f2cf6a", "9a6a14")
    ic.shape("rounded_rectangle", (78, 176, 178, 194), "f2cf6a", "8a5a10", radius=4)
    ic.shape("rounded_rectangle", (64, 192, 192, 226), "6a4a2a", "2e1e10", radius=5)
    ic.shape("rectangle", (98, 202, 158, 214), "f2d27a", "a87a2a")
    ic.shape("regular_polygon", (128, 80, 30), "ff8a6a", "c4301e", n_sides=5) if False else star(ic, 128, 84, 36, "ff9a7a", "b8201a")
    shine(ic, (70, 34, 120, 80), 130)
    return ic.done()

def star(ic, cx, cy, r, c0, c1, n=5, inner=.45, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n); rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    ic.shape("polygon", pts, c0, c1)

def rec():   # 추천: 금빛 위 화살표 배지
    ic = Ic()
    ic.shape("ellipse", (24, 24, 232, 232), "ffe58a", "9a5e10")
    ic.shape("ellipse", (44, 44, 212, 212), "4a3a1a", "1e160a")
    ic.shape("polygon", [(128, 64), (190, 132), (154, 132), (154, 192), (102, 192), (102, 132), (66, 132)], "fff6c8", "e0a020")
    shine(ic, (52, 40, 130, 100), 120)
    return ic.done()

def sword():
    ic = Ic()
    ic.shape("polygon", [(196, 22), (234, 22), (234, 60), (106, 188), (68, 150)], "ffffff", "8a9ab0")
    ic.shape("polygon", [(214, 30), (226, 30), (226, 42), (98, 170), (86, 158)], "ffffff")
    ic.shape("polygon", [(44, 130), (62, 112), (144, 194), (126, 212)], "ffd86a", "9a6414")
    ic.line([(96, 164), (40, 220)], "7a3a1e", 26)
    ic.shape("ellipse", (18, 204, 50, 236), "ffd86a", "9a6414")
    ic.shape("ellipse", (100, 140, 116, 156), "ff6a5a", "a01818")
    return ic.done()

def heart():
    ic = Ic()
    m = ic.mask(); d = ImageDraw.Draw(m)
    d.ellipse((26, 40, 134, 148), fill=255); d.ellipse((122, 40, 230, 148), fill=255)
    d.polygon([(30, 112), (226, 112), (128, 226)], fill=255)
    ic.fill(m, "ff8a7a", "8e1420")
    shine(ic, (50, 56, 104, 100), 170)
    m2 = ic.mask(); ImageDraw.Draw(m2).polygon([(118, 100), (138, 100), (138, 120), (158, 120), (158, 140), (138, 140), (138, 160), (118, 160), (118, 140), (98, 140), (98, 120), (118, 120)], fill=255)
    ic.fill(m2, "ffffff", "ffd6d0")
    return ic.done()

def bolt():
    ic = Ic()
    ic.shape("polygon", [(150, 14), (52, 140), (118, 140), (92, 242), (204, 100), (136, 100), (178, 14)], "fff8b0", "e08a10")
    ic.shape("polygon", [(150, 30), (78, 128), (102, 128)], "ffffff")
    return ic.done()

def coins():
    ic = Ic()
    for i, (x, y) in enumerate([(40, 168), (40, 140), (40, 112), (116, 176), (116, 148)]):
        ic.shape("ellipse", (x, y + 10, x + 100, y + 50), "c88a1e", "6a4208")
        ic.shape("ellipse", (x, y, x + 100, y + 40), "fff0a0", "c8861a")
        ic.shape("ellipse", (x + 22, y + 9, x + 78, y + 31), "e0a43a", "fff0a0")
    ic.shape("ellipse", (120, 40, 220, 140), "fff0a0", "b8760e")
    ic.shape("ellipse", (138, 58, 202, 122), "e8ac3a", "fff0a0")
    ic.shape("rectangle", (164, 70, 176, 110), "a86a10")
    shine(ic, (128, 46, 168, 80), 160)
    return ic.done()

def skull():   # 보스 사냥: 뿔 달린 해골
    ic = Ic()
    ic.shape("polygon", [(62, 92), (14, 22), (96, 66)], "f2e6d0", "8a7a62"); ic.shape("polygon", [(194, 92), (242, 22), (160, 66)], "f2e6d0", "8a7a62")
    ic.shape("ellipse", (48, 44, 208, 196), "ffffff", "a8a0a0")
    ic.shape("rounded_rectangle", (84, 170, 172, 226), "f0ece6", "8a8484", radius=10)
    ic.shape("ellipse", (76, 104, 120, 150), "3a0a0a", "100404"); ic.shape("ellipse", (136, 104, 180, 150), "3a0a0a", "100404")
    ic.shape("ellipse", (90, 118, 106, 134), "ff6a4a", "c01a0a"); ic.shape("ellipse", (150, 118, 166, 134), "ff6a4a", "c01a0a")
    ic.shape("polygon", [(128, 152), (116, 174), (140, 174)], "2a1010")
    for x in (100, 124, 148): ic.shape("rectangle", (x, 190, x + 8, 226), "6a6464")
    return ic.done()

def target():   # 급소 찌르기: 과녁 + 화살
    ic = Ic()
    for r, c0, c1 in [(108, "ffffff", "b8b0b0"), (84, "ff6a5a", "a01818"), (60, "ffffff", "c8c0c0"), (36, "ff6a5a", "a01818")]:
        ic.shape("ellipse", (128 - r, 128 - r, 128 + r, 128 + r), c0, c1)
    ic.shape("ellipse", (116, 116, 140, 140), "fff6b0", "e0a020")
    ic.line([(128, 128), (230, 26)], "6a3a1a", 12)
    ic.shape("polygon", [(212, 14), (244, 14), (244, 46), (226, 44), (214, 32)], "9fe08a", "3a8a3a")
    return ic.done()

def potion():
    ic = Ic()
    ic.shape("rounded_rectangle", (104, 20, 152, 44), "c89a5a", "6a4a22", radius=6)
    ic.shape("rectangle", (108, 40, 148, 96), "e8f6ff", "8aa8c0")
    ic.shape("ellipse", (40, 76, 216, 240), "e8f6ff", "7a98b0")
    m = ic.mask(); d = ImageDraw.Draw(m); d.ellipse((52, 88, 204, 228), fill=255); d.rectangle((0, 0, B, 132), fill=0)
    ic.fill(m, "9ff8a0", "1f8a3a")
    shine(ic, (68, 104, 112, 150), 190)
    m2 = ic.mask(); ImageDraw.Draw(m2).polygon([(122, 150), (134, 150), (134, 166), (150, 166), (150, 178), (134, 178), (134, 194), (122, 194), (122, 178), (106, 178), (106, 166), (122, 166)], fill=255)
    ic.fill(m2, "ffffff")
    return ic.done()

def die_ic():
    ic = Ic()
    ic.shape("polygon", [(60, 70), (150, 34), (226, 70), (136, 106)], "ffffff", "d8d0e0")
    ic.shape("polygon", [(60, 70), (136, 106), (136, 226), (60, 186)], "e8e0f0", "a89ac0")
    ic.shape("polygon", [(136, 106), (226, 70), (226, 190), (136, 226)], "b8a8d8", "5a4a8a")
    for (x, y) in [(142, 70)]: ic.shape("ellipse", (x - 13, y - 8, x + 13, y + 8), "ffd86a", "b07a10")
    for (x, y) in [(84, 116), (112, 166), (98, 141)]: ic.shape("ellipse", (x - 10, y - 12, x + 10, y + 12), "ff6a5a", "901010")
    for (x, y) in [(162, 120), (200, 104), (162, 176), (200, 160)]: ic.shape("ellipse", (x - 10, y - 12, x + 10, y + 12), "fff6d0", "c8a040")
    return ic.done()

def gem():   # 강화석
    ic = Ic()
    ic.shape("polygon", [(128, 18), (212, 90), (178, 222), (78, 222), (44, 90)], "bfe8ff", "1f5aa8")
    ic.shape("polygon", [(128, 18), (162, 96), (128, 222), (94, 96)], "e8f8ff", "4a8ad0")
    ic.shape("polygon", [(44, 90), (94, 96), (78, 222)], "6ab0f0", "1a3a80")
    shine(ic, (96, 40, 130, 80), 200)
    return ic.done()

def moon():   # 쉬는 동안
    ic = Ic()
    m = ic.mask(); d = ImageDraw.Draw(m); d.ellipse((20, 60, 180, 220), fill=255); d.ellipse((74, 34, 214, 176), fill=0)
    ic.fill(m, "fff6c0", "d8a030")
    for i, (x, y, z) in enumerate([(160, 128, 36), (204, 82, 26), (230, 44, 16)]):
        w = max(5, z // 4)
        ic.line([(x, y), (x + z, y), (x, y + z), (x + z, y + z)], "e8f0ff", w)
    return ic.done()

def tower():
    ic = Ic()
    ic.shape("polygon", [(128, 6), (176, 70), (80, 70)], "8a7ad0", "2a2060")
    ic.shape("rectangle", (88, 66, 168, 230), "c8c0d8", "4a4460")
    for x in (82, 112, 142): ic.shape("rectangle", (x, 66, x + 32, 82), "e0d8ec", "6a6480")
    ic.shape("rounded_rectangle", (114, 104, 142, 146), "fff0a0", "e0901e", radius=12)
    ic.shape("rounded_rectangle", (106, 186, 150, 230), "3a2a1a", "140c06", radius=18)
    ic.shape("rectangle", (60, 226, 196, 240), "6a6480", "2a2640")
    star(ic, 128, 30, 14, "ffffff", "ffe08a")
    return ic.done()

ICONS = {"ico_daily": daily, "ico_book": book, "ico_goal": goal, "ico_rec": rec, "ico_t0": sword, "ico_t1": heart, "ico_t2": bolt, "ico_t3": coins,
         "ico_z0": skull, "ico_z1": target, "ico_z2": potion, "ico_z3": die_ic, "ico_z4": gem, "ico_z5": moon, "ico_tower": tower}

if __name__ == "__main__":
    out = sys.argv[1]
    ims = {}
    for n, f in ICONS.items():
        im = f(); ims[n] = im; im.save(out + "/u/" + n + ".png")
    if "--view" in sys.argv:
        v = sys.argv[sys.argv.index("--view") + 1]
        W = Image.new("RGBA", (len(ims) * 150, 150), (24, 28, 38, 255))
        for i, im in enumerate(ims.values()): W.alpha_composite(im.resize((128, 128), Image.NEAREST), (i * 150 + 11, 11))
        W.save(v)
