# 금빛 성기사 볼트: 뼈대(관절) + 둥근 덩어리마다 빛을 계산해 정해진 색 단계로 찍는 도트 그림
# 사용: python3 heropix.py <출력 폴더>   → idle(4) walk(8) attack(8) 가로 띠, 칸 72x72, 발바닥 y=66
import sys, math, os
import numpy as np
from PIL import Image
S = 72; FY = 66
Y, X = np.mgrid[0:S, 0:S].astype(float); X += .5; Y += .5
def ramp(s): return [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in s.split()]
M = dict(
  gold=ramp("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0"),
  goldd=ramp("2c1519 54291d 7f4a22 a8712e cf9a45 ecc777"),      # 뒤쪽 팔다리: 한 단계 어둡게
  steel=ramp("20233c 414b6e 7384a6 a9bbd2 dfeaf4 ffffff"),
  cape=ramp("150b2b 24134a 38206e 53359a 7655c0 9d80dc"),
  capein=ramp("100820 1a0e34 26164a 33205f 422c74 523a88"),
  plume=ramp("3b0c1e 6d1428 a7242f d9463a f47f52 ffbf86"),
  skin=ramp("5e2f30 a05f48 d3936a f0c296 ffe0ba fff0d8"),
  mail=ramp("12111f 202136 34374f 4f5673 747f9c a0abc2"),
  leather=ramp("23121a 452522 6d4230 99663f c49158 e2b880"),
  gem=ramp("0f2a55 1c5aa0 3aa0e0 8fe0ff e6fbff ffffff"))
L = np.array([-.50, -.68, .54]); L /= np.linalg.norm(L)
class Fig:
    def __init__(s): s.c = np.zeros((S, S, 3), np.uint8); s.a = np.zeros((S, S), bool); s.mat = np.full((S, S), "", object); s.lv = np.zeros((S, S), int)
    def lay(s, mask, lv, mat, ao=1):
        """앞 조각을 올리기 전에, 바로 뒤에 닿는 칸을 한 단계 어둡게 (겹친 그늘)"""
        lv = np.clip(np.broadcast_to(lv, (S, S)), 0, 5).astype(int)
        if ao:
            e = np.zeros((S, S), bool); e[1:] |= mask[:-1]; e[:, 1:] |= mask[:, :-1]; e[:, :-1] |= mask[:, 1:]
            e &= s.a & ~mask; s.lv[e] = np.maximum(0, s.lv[e] - ao)
        s.a |= mask; s.mat[mask] = mat; s.lv[mask] = lv[mask]
    def ball(s, c, rx, ry, mat, ang=0, clip=None, bias=0, spec=True, ao=1):
        dx, dy = X - c[0], Y - c[1]; ca, sa = math.cos(ang), math.sin(ang)
        u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry; d = u * u + v * v; m = d <= 1
        if clip is not None: m &= clip
        nz = np.sqrt(np.clip(1 - d, 0, 1)); nx = u * ca - v * sa; ny = u * sa + v * ca
        s.lay(m, s.q(nx * L[0] + ny * L[1] + nz * L[2], bias, spec), mat, ao)
    def q(s, t, bias=0, spec=True):
        k = np.digitize(t + bias, [-.28, .10, .46, .78] + ([.955] if spec else [])); return k
    def limb(s, a, b, ra, rb, mat, bias=0, spec=False, ao=1):
        a = np.array(a, float); b = np.array(b, float); d = b - a; n = np.hypot(*d) or 1; d /= n
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / n, 0, 1); px = X - a[0] - d[0] * n * t; py = Y - a[1] - d[1] * n * t
        r = ra + (rb - ra) * t; q = (px * px + py * py) / (r * r); m = q <= 1; nz = np.sqrt(np.clip(1 - q, 0, 1))
        s.lay(m, s.q(px / r * L[0] + py / r * L[1] + nz * L[2], bias, spec), mat, ao)
    def poly(s, pts, mat, lv, ao=1, clip=None):
        m = np.zeros((S, S), bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1: continue
            m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        if clip is not None: m &= clip
        s.lay(m, lv, mat, ao); return m
    def dot(s, x, y, mat, lv):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < S and 0 <= y < S: s.a[y, x] = True; s.mat[y, x] = mat; s.lv[y, x] = lv
    def line(s, a, b, mat, lv, only=None):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 1.0) + 1
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n; y = a[1] + (b[1] - a[1]) * i / n
            if only is None or (0 <= int(y) < S and 0 <= int(x) < S and s.mat[int(y), int(x)] in only): s.dot(x, y, mat, lv)
    def out(s):
        im = np.zeros((S, S, 4), np.uint8)
        for y in range(S):
            for x in range(S):
                if s.a[y, x]: im[y, x] = M[s.mat[y, x]][s.lv[y, x]] + (255,)
                else:
                    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        a, b = x + dx, y + dy
                        if 0 <= a < S and 0 <= b < S and s.a[b, a]:
                            c = M[s.mat[b, a]][0]; im[y, x] = tuple(int(v * .62) for v in c) + (255,); break
        return Image.fromarray(im)
def ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), l1 + l2 - .01); d = max(d, .01)
    k = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); g = math.atan2(dy, dx) + bend * k
    return (a[0] + math.cos(g) * l1, a[1] + math.sin(g) * l1)
def leg(f, hip, foot, g, mail, tilt=0):
    an = (foot[0] - .6, foot[1] - 3.2); kn = ik(hip, an, 8.6, 8.8, -1)
    f.limb(hip, kn, 3.5, 2.7, mail)
    f.limb(kn, an, 2.7, 2.0, g, spec=True)
    f.ball((kn[0] + .5, kn[1]), 2.7, 2.6, g)
    c, s = math.cos(tilt), math.sin(tilt)
    R = lambda x, y: (an[0] + x * c - y * s, an[1] + x * s + y * c)
    f.poly([R(-2.3, -.4), R(1.8, -.6), R(5.4, 1.9), R(5.6, 3.4), R(-2.5, 3.4)], g, 3)
    f.line(R(-2, 2.9), R(5, 2.9), g, 1, (g,)); f.line(R(-1, .3), R(2, .6), g, 4, (g,))
def sword(f, h, ang):
    c, s = math.cos(ang), math.sin(ang); P = lambda u, v: (h[0] + u * c - v * s, h[1] + u * s + v * c)
    f.poly([P(3, -1.7), P(20, -1.5), P(24, 0), P(3, 0)], "steel", 4)
    f.poly([P(3, 0), P(24, 0), P(20, 1.5), P(3, 1.7)], "steel", 2, ao=0)
    f.line(P(5, -1.1), P(19, -1.1), "steel", 5, ("steel",))
    f.limb(P(-3.6, 0), P(2, 0), 1.0, 1.0, "leather"); f.ball(P(-4.6, 0), 1.6, 1.6, "gold")
    f.limb(P(2.6, -4), P(2.6, 4), 1.15, 1.15, "gold", spec=True); f.dot(*P(2.6, 0), "gem", 3)
def cape(f, neck, wave, lift, sway):
    """망토: 어깨에서 뒤로 흐르고 주름이 세로로, 밑단은 금색"""
    n = 18; L_, R_ = [], []
    for i in range(n + 1):
        t = i / n; w = math.sin(t * 3.4 - wave) * 1.7 * t
        y = neck[1] + t * (31 - lift * 7)
        L_.append((neck[0] - 3 - t ** .8 * (9 + lift * 9 + sway) + w, y - t * t * lift * 4)); R_.append((neck[0] + 4 - t * (2 + lift * 6) + w * .5, y + (0 if t < 1 else 1)))
    lv = np.full((S, S), 2)
    for y in range(S):
        t = (y + .5 - neck[1]) / max(1, 31 - lift * 7)
        if not -0.2 <= t <= 1.3: continue
        t_ = min(1, max(0, t)); k = int(t_ * n); l, r = L_[k][0], R_[k][0]
        u = (X[y] - l) / max(1, r - l); fold = np.sin(u * 8.5 + t_ * 1.4 - wave * .55) * .8 + .5 - u * 1.5 + (.4 - t_ * .5)
        lv[y] = np.digitize(fold, [-1.15, -.35, .35, .95]) 
    pts = L_ + R_[::-1]; m = f.poly(pts, "cape", lv)
    low = np.zeros((S, S), bool); low[:-2] = m[2:]; hem = m & ~low & (Y > neck[1] + 14)
    f.mat[hem] = "gold"; f.lv[hem] = np.clip(lv[hem] + 1, 1, 4)
def head(f, h, tilt, plume):
    c, s = math.cos(tilt), math.sin(tilt); P = lambda x, y: (h[0] + x * c - y * s, h[1] + x * s + y * c)
    # 깃털: 투구 꼭대기에서 뒤로 휘날리는 여러 가닥
    for k, (ln, up, r) in enumerate([(15, -.5, 2.2), (14, 2.2, 2.3), (11.5, 4.4, 2.0)]):
        prev = P(1.5, -7.6)
        for i in range(1, 7):
            t = i / 6; q = P(1.5 - ln * t, -7.6 - up * math.sin(t * 2.5) + t * t * (6.5 - k * 2.4) + math.sin(plume - t * 3 + k * .5) * 1.5 * t)
            f.limb(prev, q, r * (1 - .55 * (t - .16)), r * (1 - .55 * t), "plume", bias=.22 * k - .3, ao=1 if i == 1 else 0); prev = q
    f.limb(P(-.6, 5), P(-.4, 8), 2.6, 3, "mail")
    f.ball(P(1.8, 1.8), 5.6, 6.0, "skin", tilt, bias=.42, spec=False)                       # 얼굴
    f.poly([P(5.8, 1.4), P(7.6, 3.2), P(6.0, 3.8)], "skin", 3, ao=0)                          # 코
    f.ball(P(-.4, -1.8), 7.2, 6.9, "gold", tilt, clip=((X - h[0]) * -s + (Y - h[1]) * c) < .3) # 투구
    f.poly([P(-7.2, -1.2), P(-.6, -.6), P(.6, 3), P(-.8, 7), P(-4.6, 6.6), P(-6.8, 3)], "gold", 2)   # 볼 가리개
    f.line(P(-5.6, 0), P(-4.6, 5.2), "gold", 3, ("gold",)); f.line(P(-4.6, 0), P(-3.6, 5), "gold", 3, ("gold",))
    f.line(P(-.4, 0), P(.4, 3), "gold", 4, ("gold",)); f.line(P(.4, 3), P(-.8, 6), "gold", 4, ("gold",))
    f.limb(P(-7, -.7), P(7.0, -.2), 1.1, 1.1, "gold", bias=.25)                               # 이마 띠
    f.line(P(-6, .3), P(6.4, .6), "gold", 1, ("gold",)); f.dot(*P(4.4, -.8), "gem", 3); f.dot(*P(5.3, -.8), "gem", 2)
    f.limb(P(.5, -8.4), P(5.2, -3.0), .9, .9, "gold", bias=.35, ao=1)                          # 투구 능선
    f.line(P(3.0, 2.0), P(5.8, 2.4), "leather", 0)                                             # 눈썹
    f.dot(*P(4.6, 3.1), "mail", 0); f.dot(*P(4.6, 4.0), "gem", 1); f.dot(*P(3.6, 3.2), "skin", 5)
    f.line(P(4.0, 6.0), P(5.6, 6.0), "skin", 1)
def knight(p):
    """p: hip(x,y) lean ff bf(앞발·뒷발) fh bh(손) sw(칼 각도) wave lift plume tilt"""
    f = Fig(); hx, hy = p["hip"]; ln = p.get("lean", 0); ch = (hx + math.sin(ln) * 12, hy - math.cos(ln) * 12)
    nk = (ch[0] - 2.6, ch[1] - 3.6); back = p.get("back")
    cape(f, nk, p.get("wave", 0), p.get("lift", 0), p.get("sway", 0))
    # 뒤쪽 팔·다리
    bs = (ch[0] + 4.2, ch[1] - 2); bh = p["bh"]; be = ik(bs, bh, 6.4, 6.2, 1)
    f.limb(bs, be, 2.4, 2.1, "mail", bias=-.2); f.limb(be, bh, 2.3, 1.9, "steel", bias=-.45); f.ball(bh, 2.1, 2.1, "goldd")
    leg(f, (hx + 2, hy), p["bf"], "goldd", "mail", p.get("bt", 0))
    leg(f, (hx - 1.6, hy), p["ff"], "gold", "mail", p.get("ft", 0))
    # 허리 갑옷 자락 + 가운데 보라 천
    B = lambda x, y: (hx + (x) + math.sin(ln) * -y, hy + y)
    f.poly([B(-6, -4), B(6, -4), B(7, 3.4), B(3.4, 4.8), B(-3, 4.8), B(-7, 3)], "gold", np.digitize(X - hx, [-3.5, 1, 4.6]) * -1 + 4)
    f.poly([B(.6, -3), B(4.6, -3), B(5.4, 7), B(3, 9), B(1, 7)], "cape", np.where(X - hx < 2.6, 3, 2)); f.line(B(1.6, 7), B(4.6, 7), "gold", 4, ("cape",))
    f.line(B(-3, -2), B(-3.6, 4), "gold", 1, ("gold",))
    # 가슴 갑옷
    f.ball((hx + math.sin(ln) * 5, hy - 5.4), 5.8, 5, "gold", ln, bias=-.12, spec=False)
    f.ball((ch[0] + .8, ch[1] + 1.4), 7.4, 6.6, "gold", ln, bias=.14)
    f.line((ch[0] + 4.6, ch[1] - 3), (ch[0] + 4.8, ch[1] + 6), "gold", 4, ("gold",)); f.line((ch[0] + 5.6, ch[1] - 2), (ch[0] + 5.8, ch[1] + 5), "gold", 1, ("gold",))
    f.line((ch[0] - 5, ch[1] + 5.6), (ch[0] + 6, ch[1] + 6), "gold", 1, ("gold",))
    f.limb(B(-5.8, -3.4), B(6, -3.4), 1.3, 1.3, "leather"); f.poly([B(1.4, -5), B(4.4, -5), B(4.4, -2), B(1.4, -2)], "gold", 4); f.dot(*B(2.6, -3.6), "gold", 1)
    head(f, (ch[0] + 1.4, ch[1] - 12.4), p.get("tilt", 0), p.get("plume", 0))
    f.limb((ch[0] - 4, ch[1] - 4.6), (ch[0] + 5.4, ch[1] - 4.2), 1.5, 1.5, "gold", bias=.1)      # 목 가리개
    # 앞쪽 팔 + 칼 + 어깨 갑옷
    fs = (ch[0] - 3.8, ch[1] - 1.2); fh = p["fh"]; fe = ik(fs, fh, 7, 6.8, 1)
    f.limb(fs, fe, 2.7, 2.3, "mail")
    if not p.get("swfront"): sword(f, fh, p["sw"])
    f.limb(fe, fh, 2.7, 2.1, "steel", bias=-.1); f.ball(fe, 2.4, 2.4, "gold")
    if p.get("swfront"): sword(f, fh, p["sw"])
    f.ball(fh, 2.5, 2.4, "gold", bias=.05)
    f.ball((fs[0] - .3, fs[1] + 1.6), 4.7, 4.0, "gold", .25, bias=-.15, spec=False); f.ball((fs[0] - .2, fs[1] - .8), 5.0, 4.0, "gold", .2)
    f.line((fs[0] - 4, fs[1] + .4), (fs[0] + 4, fs[1] + 2), "gold", 5, ("gold",)); 
    return f.out()
CX = 34
def idle(i):
    t = i / 4 * 2 * math.pi; b = [0, .6, 1, .6][i]; h = (CX, FY - 20.6 + b)
    return dict(hip=h, ff=(CX - 4, FY), bf=(CX + 5, FY), fh=(CX + 8.5, h[1] - 5.6), bh=(CX + 8, h[1] - 1.5), sw=-1.0, wave=t, lift=.05, plume=t, lean=.03)
def walk(i):
    t = i / 8 * 2 * math.pi
    def foot(ph):
        s = math.sin(ph); c = math.cos(ph); return (CX + 1 + c * 7.6, FY - max(0, -s) * 5), (-.35 if c > .6 and s <= 0 else .5 if s < -.2 and c < 0 else 0)
    ff, ft = foot(t); bf, bt = foot(t + math.pi); b = abs(math.sin(t)) * -1.6 + 1.2; h = (CX, FY - 20.2 + b); a = math.cos(t)
    return dict(hip=h, ff=ff, ft=ft, bf=bf, bt=bt, fh=(CX + 7.5 - a * 2.4, h[1] - 5.4), bh=(CX + 6 + a * 4, h[1] - 4.4), sw=-.8 + a * .1, wave=t, lift=.38, plume=t, lean=.13, sway=1)
def attack(i):
    K = [((1, -13), -2.0, -.10), ((-7, -19), -2.75, -.22), ((-8, -20), -2.9, -.25), ((9, -17), -.75, .22), ((13, -8), .28, .34), ((11, -4), .62, .34), ((9, -5), .2, .2), ((6, -6), -.6, .08)]
    (dx, dy), sw, ln = K[i]; st = [0, 0, 0, 3, 5, 5, 3, 1][i]; h = (CX - 1 + st * .6 - (2 if i in (1, 2) else 0), FY - 19.6 + [0, .4, .6, .6, 2, 2, 1.2, .4][i])
    return dict(hip=h, ff=(CX - 6, FY), bf=(CX + 6 + st, FY), fh=(h[0] + dx, h[1] + dy), bh=(h[0] + (10 if i < 3 else 4), h[1] - 7), sw=sw, wave=i * .8, lift=[.1, .1, .15, .55, .7, .5, .3, .15][i], plume=i * .9, lean=ln, swfront=i in (4, 5))
def slash(im, i):
    """베기 자국: 칼이 지나간 초승달 (3장)"""
    if i not in (4, 5): return im
    a = np.array(im); cx, cy = CX + 5, FY - 25; dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); a0, a1 = (-1.35, .55) if i == 4 else (-.5, .75)
    k = np.clip((th - a0) / (a1 - a0), 0, 1); wd = (6.5 if i == 4 else 3.4) * np.sin(k * math.pi * .5) ** 1.2; m = (th > a0) & (th < a1) & (r < 29) & (r > 29 - wd) & (a[..., 3] == 0)
    ed = m & (r > 27.7); a[m] = (247, 205, 105, 255); a[m & (r > 29 - wd * .55)] = (255, 240, 180, 255); a[ed] = (255, 255, 255, 255); return Image.fromarray(a)
def frames(k):
    if k == "attack": return [slash(knight(attack(i)), i) for i in range(8)]
    return [knight((idle if k == "idle" else walk)(i)) for i in range(4 if k == "idle" else 8)]
if __name__ == "__main__":
    for k in ("idle", "walk", "attack"):
        fr = frames(k); o = Image.new("RGBA", (S * len(fr), S))
        for i, f in enumerate(fr): o.paste(f, (i * S, 0))
        o.save(os.path.join(sys.argv[1], "paladin_%s.png" % k))
