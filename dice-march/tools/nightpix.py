# 다이스 원정대 밤길 배경 (2027-01-03, 사용자 영상 "게임에 낭만을 더해보자" 분위기 참고)
# 낮 원본(tools/bg_day/<구역>_sky|cloud|far|mid|tower|mist.png)을 밤빛으로 구워 assets/a/bg 에 써요.
#   하늘: 여러 겹 은하수 + 달 + (서리·수정) 오로라, 흐린 별   → <구역>_sky.png
#   먼 능선: 달빛 닿는 윗선 + 낮은 안개 (가로로 이어짐)       → <구역>_ridge.png  (1구역은 far 도 능선)
#   먼 풍경·탑·구름·안개: 어둡게 + 안개 + 창문·용암 같은 빛은 그대로
#   나무·땅 중 스스로 빛나는 칸만 따로                        → <구역>_trees_em.png, _ground_em.png
# 나무·땅·영웅·몬스터는 게임에서 어둠(달빛) + 금빛 주사위 등불 빛으로 칠해요 (World.nightLight).
# 사용: python3 nightpix.py <assets/a/bg> [구역...]   다른 배경 도구(bghd, bgzone, towerpix)는 tools/bg_day 에 쓰고 이걸 마지막에 돌려요.
import math, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); DAY = os.path.join(HERE, 'bg_day')
W, GT = 540, 608
def hexc(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
# top/hor/glo 하늘, mw/core 은하수, moon/mr/mx/my 달, amb 달빛, haze 먼 안개, rcol 능선 색, fx 특별
P = dict(
 grass=dict(top='05061a', hor='1d1a44', glo='3a2a5c', mw='6a3e9a', core='e0b8e8', moon='f4f0dc', mr=13, mx=430, my=200, amb='5a62a8', haze='3c3468', rcol=['282452', '1d1a40', '181635', '0e0d22']),
 moss=dict(top='020c0a', hor='0f2a24', glo='1e4a3a', mw='2f7a62', core='c8f0c8', moon='e4ffd8', mr=11, mx=400, my=170, amb='4a7a70', haze='1c3a34', rcol=['15302a', '0e221e']),
 sand=dict(top='0a0718', hor='3a2238', glo='6a3a40', mw='a0607a', core='ffd8b8', moon='ffe4b8', mr=20, mx=150, my=240, amb='7a6a9a', haze='4a3048', rcol=['3a2440', '2a1a30']),
 snow=dict(top='020818', hor='16305a', glo='2a4a78', mw='4a7ac0', core='d8f4ff', moon='ffffff', mr=12, mx=420, my=230, amb='7a90c8', haze='2c4470', rcol=['22385e', '182a4a'], fx='aurora', ac=('3af0b0', '4ab0ff')),
 lava=dict(top='0c0306', hor='3a0c08', glo='7a2010', mw='7a2a1a', core='ffb070', moon='ff9a5a', mr=15, mx=110, my=190, amb='8a4a44', haze='4a140c', rcol=['2e0c0a', '1e0808'], fx='smoke', stars=.4),
 grave=dict(top='07061a', hor='231c3c', glo='3a3058', mw='5e5488', core='d8d0f0', moon='f0f0ff', mr=22, mx=360, my=250, amb='5a5a8a', haze='2e2a48', rcol=['221e3a', '18152a']),
 crystal=dict(top='0a0420', hor='351858', glo='5a2a80', mw='b060d0', core='ffd0ff', moon='f8e8ff', mr=11, mx=130, my=140, amb='7a5ab0', haze='3a2060', rcol=['2e1850', '20103a'], fx='aurora', ac=('c060ff', '60c0ff')),
 coast=dict(top='040810', hor='182838', glo='2a3a4a', mw='4a6a8a', core='c8e0f0', moon='e8f0ff', mr=10, mx=460, my=150, amb='4a6a88', haze='22303e', rcol=['1a2634', '121c26'], fx='clouds', stars=.6),
 cloud=dict(top='040820', hor='2a3a72', glo='4a5a9a', mw='6a7ad8', core='ffffff', moon='fffff0', mr=14, mx=110, my=240, amb='8494d4', haze='3a4a80', rcol=[], fx='clouds'),
 swamp=dict(top='050a03', hor='1c2a0e', glo='34461a', mw='6a8a3a', core='e0ffb0', moon='d8ff9a', mr=13, mx=420, my=190, amb='4e6a34', haze='22300e', rcol=['18240c', '101a08']),
 shadow=dict(top='0a0204', hor='2a0810', glo='4a1018', mw='7a2030', core='ffb0b0', moon='ff5a4a', mr=18, mx=120, my=220, amb='6a3a4a', haze='2a0c14', rcol=['22080e', '16060a']),
 spire=dict(top='020624', hor='1a2a6a', glo='2a3a8a', mw='5a6ae0', core='fff0c0', moon='fffbe0', mr=12, mx=120, my=190, amb='6a78c8', haze='24306a', rcol=['1c2656', '141c42'], gold=1),
 # 13~15구역: 2027-01-03 탑 안이 아니라 하늘 아래 바깥 장소 (tools/outdoor3.py)
 ruin=dict(top='040a1c', hor='20304a', glo='3a4a6a', mw='7080b0', core='e8e8ff', moon='f8f4e8', mr=16, mx=140, my=200, amb='6068a0', haze='2e3650', rcol=['232a44', '1a2036']),
 library=dict(top='08051a', hor='2a1a44', glo='4a2a60', mw='8a5ab0', core='ffe0f0', moon='fff0d8', mr=12, mx=420, my=180, amb='6a5a98', haze='30244a', rcol=['2a2044', '1e1834']),
 clock=dict(top='06060e', hor='2a2028', glo='4a3430', mw='8a7060', core='ffe8c0', moon='fff4d8', mr=14, mx=120, my=210, amb='6a6478', haze='2e2830', rcol=['2a2430', '1e1a22']),
)
def vnoise(h, w, cell, seed, wrap=False):
    r = np.random.RandomState(seed); gw = (w // cell) if wrap else w // cell + 3; g = r.rand(h // cell + 3, gw + 1).astype(np.float32)
    if wrap: g[:, gw] = g[:, 0]
    y = np.arange(h) / cell; x = np.arange(w) * (gw / w) if wrap else np.arange(w) / cell; y0 = y.astype(int); x0 = x.astype(int); fy = (y - y0)[:, None]; fx = (x - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy
def fbm(h, w, cell, seed, oct=5, wrap=False):
    s = 0; t = 0; a = 1
    for o in range(oct): s = s + vnoise(h, w, max(2, cell >> o), seed + o, wrap) * a; t += a; a *= .55
    return s / t
def q(v, n): return np.round(v * n) / n
fbm_ = None
def emis(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3)
    return np.clip((mx - .62) * 4, 0, 1) * np.clip((sat - .35) * 3, 0, 1)
def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
def save(a, p): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(p, optimize=True)
def round_edges(l, it=3):
    """구름 모서리 둥글게: 곧게 잘린 끝(세로 줄)을 깎아요 (2027-01-03)"""
    l = l.copy()
    for _ in range(it):
        op = l[..., 3] > .02; P_ = np.pad(op, 1); n = sum(np.roll(np.roll(P_, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)[1:-1, 1:-1]
        l[op & (n <= 4)] = 0
    return l
def sky_out(p):
    H = GT; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rs = np.random.RandomState(7)
    t = (yy / H)[..., None]
    s = hexc(p['top']) * (1 - t) + hexc(p['hor']) * t + np.clip((t - .72) / .28, 0, 1) ** 2 * (hexc(p['glo']) - hexc(p['hor']))
    ang = math.radians(58 if p['mx'] > 270 else 122); cx, cy = 300, 300
    u = (xx - cx) * math.cos(ang) + (yy - cy) * math.sin(ang); v = -(xx - cx) * math.sin(ang) + (yy - cy) * math.cos(ang)
    wob = (fbm(H, W, 128, 3, 3) - .5) * 90
    band = np.exp(-((v + wob) / 80) ** 2) * np.clip(1 - np.abs(u) / 620, 0, 1)
    n1 = fbm(H, W, 32, 11, 6); n2 = fbm(H, W, 12, 21, 4); dust = fbm(H, W, 24, 31, 5)
    k = .55 if p.get('fx') in ('smoke', 'clouds') else 1.0
    neb = band * (.2 + 1.1 * n1 ** 2.5 * 1.8) * (.5 + .7 * n2) * 1.1 * k
    lane = np.clip((dust - .52) * 4, 0, 1) * np.exp(-((v + wob * .6 + 8) / 40) ** 2)
    neb = q(np.clip(neb - lane * .55, 0, 1), 12)[..., None]; core = q(np.clip((neb[..., 0] - .55) * 2.2, 0, 1), 5)[..., None]
    s = s + neb * hexc(p['mw']) * .75 + core * hexc(p['core']) * .42 + q(np.clip(band * n2 - .35, 0, 1), 4)[..., None] * hexc(p['mw']) * .3
    if p.get('fx') == 'aurora':
        c1, c2 = hexc(p['ac'][0]), hexc(p['ac'][1]); cur = 160 + 50 * np.sin(xx / 120 + 1.3) + 18 * np.sin(xx / 53)
        streak = .35 + .65 * fbm(H, W, 10, 77, 2)[0:1, :].repeat(H, 0) ** 1.5; d_ = yy - cur
        au = q(np.clip(np.where(d_ < 0, np.exp(-(d_ / 70) ** 2), np.exp(-(d_ / 18) ** 2)) * streak, 0, 1), 8)[..., None] * .38
        m = (xx / W)[..., None]; s = s + au * (c1 * (1 - m) + c2 * m)
    if p.get('fx') == 'smoke':
        sm = q(np.clip(fbm(H, W, 90, 900, 3) - .35, 0, 1), 6)[..., None] * .5
        s = s * (1 - sm) + hexc('2a0a08') * sm + sm * hexc('ff5a20') * .12 * np.clip((yy / H - .5) * 2, 0, 1)[..., None]
    MX, MY, MR = p['mx'], p['my'], p['mr']; d = np.hypot(xx - MX, yy - MY)
    s = s + q(np.clip(1 - d / (MR * 7), 0, 1) ** 2.6, 14)[..., None] * hexc(p['moon']) * .24
    mo = d < MR; cr = fbm(H, W, 6, 55, 2); mc = hexc(p['moon']) * (1 - np.clip(cr - .55, 0, 1)[..., None] * 1.6)
    sh = np.clip(((xx - MX) + (yy - MY) * .3) / MR, -1, 1); mc = mc * (1 - np.clip(-sh - .35, 0, 1)[..., None] * .28); s[mo] = mc[mo]
    # 흐린 별 (밝게 반짝이는 별은 게임에서 따로)
    NS = int(1300 * p.get('stars', 1)); sx = rs.rand(NS) * W; sy = rs.rand(NS) ** 1.25 * (H - 60)
    bi = band[sy.astype(int), sx.astype(int)]; keep = rs.rand(NS) < .22 + .78 * np.clip(bi, 0, 1) ** .7
    cols = [hexc('ffffff'), hexc('cfe0ff'), hexc('ffe8c8'), hexc('e8d0ff')] + ([hexc('ffd870')] * 3 if p.get('gold') else [])
    for x, y in zip(sx[keep].astype(int), sy[keep].astype(int)):
        if not mo[y, x]: s[y, x] = np.minimum(1, s[y, x] + cols[rs.randint(len(cols))] * (.18 + .5 * rs.rand() ** 3))
    return np.dstack([np.clip(s, 0, 1), np.ones((H, W))])
def ridges(p, which, Wd=1080):
    """가로로 이어지는 겹 능선. which = 능선 번호들 (0 가장 먼 것)"""
    RD = [(101, 150, 240, 150), (202, 115, 180, 110), (303, 78, 135, 80), (404, 44, 108, 50)] if len(p['rcol']) == 4 else [(101, 190, 270, 150), (202, 150, 180, 110)]
    Hh = max(RD[i][1] for i in which) + 140; yy = np.arange(Hh, dtype=np.float32)[:, None]
    out = np.zeros((Hh, Wd, 4), np.float32); haze = hexc(p['haze'])
    for i in which:
        seed, base, cell, amp = RD[i]; r = np.random.RandomState(seed); s = 0; a = 1; tt = 0; x = np.arange(Wd)
        for o in range(5):
            c = max(3, cell >> o); n_ = max(1, Wd // c); c = Wd / n_; g = r.rand(n_ + 1); g[n_] = g[0]; ix = (x / c).astype(int); f = x / c - ix
            n = g[ix] + (g[ix + 1] - g[ix]) * f
            if o < 2: n = 1 - np.abs(n * 2 - 1)
            s = s + n * a; tt += a; a *= .45
        top = (Hh - base - (s / tt - .35) * amp).astype(np.float32)
        col = hexc(p['rcol'][i]); tex = q(fbm(Hh, Wd, 40, 500 + i, 4, True), 5)[..., None]
        m = yy >= top[None, :]; gr = np.gradient(top)
        rim = (yy < top[None, :] + 2 + np.clip(gr, 0, 2)[None, :] * 2) & m
        lit = np.clip(gr * 1.2, 0, 1)
        cc = col * (1 - p.get('texk', .2) / 2 + p.get('texk', .2) * tex) + rim[..., None] * (hexc('8c86c8') - col) * (lit[None, :, None] * .45) * (1 - i * .2)
        fa = q(np.clip(1 - (Hh - yy - 12) / 50, 0, 1) ** 1.5 * .16, 8)[..., None]
        cc = cc * (1 - fa) + haze * fa
        out[m] = np.dstack([cc, np.ones((Hh, Wd))])[m]
    return out
def nightfar(l, p, k, hz, rim=True):
    o = l.copy(); rgb = o[..., :3]; e = emis(rgb)[..., None]; haze = hexc(p['haze'])
    dark = rgb * hexc(p['amb']) * k * (1 - hz) + haze * hz
    a = o[..., 3]; op = a > .5; first = np.where(op.any(0), op.argmax(0), -9); rr = np.arange(a.shape[0])[:, None]
    top = ((rr >= first[None, :]) & (rr < first[None, :] + 2) & op).astype(np.float32)[..., None] if rim else 0
    o[..., :3] = dark * (1 - e) + rgb * e * .9 + top * hexc('9a96d8') * .35; return o
def nighttower(t, p):
    """먼 탑: 달빛 닿는 면 + 테두리 + 따뜻한 창문 불빛. 흐린 그림자가 아니라 또렷한 탑으로 (사용자 2027-01-03 "이런 탑도 좀 잘 그려주고")"""
    h, w = t.shape[:2]; o = t[..., :3].copy(); a = t[..., 3]; op = a > .5
    win = emis(o) > .25
    # 창문만: 작은 빛 조각 (지붕처럼 넓은 곳은 빼요)
    k = np.pad(win.astype(np.float32), 3); cnt = sum(np.roll(np.roll(k, dy, 0), dx, 1) for dy in range(-3, 4) for dx in range(-3, 4))[3:-3, 3:-3]
    win = win & (cnt <= 14)
    lum = o.mean(-1, keepdims=True); moon = hexc(p.get('moon', 'e8ecff')); amb = hexc(p['amb']); haze = hexc(p['haze'])
    right = p.get('mx', 540) > W * .72 + w / 2   # 달이 오른쪽이면 오른쪽 면이 밝아요
    xs = np.arange(w)[None, :].repeat(h, 0).astype(np.float32)
    L = np.where(op.any(1), np.argmax(op, 1), 0)[:, None]; R = np.where(op.any(1), w - 1 - np.argmax(op[:, ::-1], 1), 0)[:, None]
    u = np.clip((xs - L) / np.maximum(1, R - L), 0, 1)
    side = (u if right else 1 - u)[..., None]
    base = o * (amb * 1.5 + .12) * .8 + haze * .22
    base = base * (.72 + .55 * np.round(side * 3) / 3)          # 도트처럼 세 칸 명암
    # 달빛 닿는 가장자리 2칸
    edge = np.zeros((h, w), bool)
    for y in range(h):
        if op[y].any():
            xx = np.nonzero(op[y])[0]; e = xx[-2:] if right else xx[:2]; edge[y, e] = True
    base[edge] = base[edge] * .4 + moon * .62
    out = np.zeros((h + 8, w + 8, 4), np.float32)
    # 창문 불빛 번짐 (탑 밖으로도 살짝)
    gl = np.zeros((h + 8, w + 8), np.float32); wy, wx = np.nonzero(win & op)
    for y, x in zip(wy, wx): gl[y + 4 - 3:y + 4 + 4, x + 4 - 3:x + 4 + 4] += .06
    gl = np.round(np.clip(gl, 0, .5) * 8) / 8
    out[..., :3] = hexc('ffb050'); out[..., 3] = gl * .8
    body = np.dstack([base, np.ones((h, w))]); body[~op] = 0
    body[win & op, :3] = np.maximum(o[win & op], hexc('ffd27a'))
    # 검은 테두리 1칸 (밤하늘에서 윤곽이 또렷하게)
    ol = np.zeros((h + 8, w + 8), bool); P_ = np.pad(op, 4)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): ol |= np.roll(np.roll(P_, dy, 0), dx, 1)
    ol &= ~P_; out[ol] = [*(haze * .35), 1]
    sub = out[4:4 + h, 4:4 + w]; m = op[..., None]; sub[:] = np.where(m, body, sub)
    return out[4:4 + h, 4:4 + w] if False else out
# ---------- 사계절 (폰 날짜대로): 풀·나무가 있는 곳만. 여름 = 원래 그림 ----------
SEASON_ZONES = ('grass', 'moss', 'swamp')
def rgb2hsv(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; mx = c.max(-1); mn = c.min(-1); d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6; s_ = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); return h, s_, mx
def hsv2rgb(h, s_, v):
    i = np.floor(h * 6) % 6; f = h * 6 - np.floor(h * 6); p = v * (1 - s_); q_ = v * (1 - f * s_); t_ = v * (1 - (1 - f) * s_)
    sel = lambda *a: np.select([i == k for k in range(6)], a)
    return np.dstack([sel(v, q_, p, p, t_, v), sel(t_, v, v, q_, p, p), sel(p, p, t_, v, v, q_)])
def season(l, sea, seed):
    o = l.copy(); h, s_, v = rgb2hsv(o[..., :3]); hh, ww_ = h.shape
    leaf = (h > .16) & (h < .48) & (s_ > .18) & (o[..., 3] > .5)
    blob = vnoise(hh, ww_, 26, seed); rnd = np.random.RandomState(seed).rand(hh, ww_)
    if sea == 'spring':
        h2 = np.where(leaf, h * .6 + .1, h); s2 = np.where(leaf, s_ * .85, s_); v2 = np.where(leaf, np.minimum(1, v * 1.12 + .03), v)
        cher = leaf & (blob > .5) & (h < .36)          # 벚나무: 잎 전체가 연분홍
        h2 = np.where(cher, .94, h2); s2 = np.where(cher, .32 + .1 * (1 - v), s2); v2 = np.where(cher, np.minimum(1, v * 1.25 + .08), v2)
        c = hsv2rgb(h2, s2, v2); pink = leaf & ~cher & (rnd < .12) & (v > .3)
        c[pink] = np.array([1, .76, .86]) * np.clip(v[pink, None] * 1.35, .5, 1)
    elif sea == 'autumn':
        tgt = np.where(blob < .4, .02, np.where(blob < .7, .07, .11))   # 빨강, 주황, 노랑 (소나무는 그대로)
        c = hsv2rgb(np.where(leaf, tgt + (h - .3) * .15, h), np.where(leaf, np.clip(s_ * 1.25 + .1, 0, 1), s_), np.where(leaf, np.minimum(1, v * 1.08), v))
    else:   # winter
        c = hsv2rgb(h, np.where(leaf, s_ * .35, s_), np.where(leaf, v * .85, v))
        op = o[..., 3] > .5; up = np.zeros_like(op)
        for k in range(1, 5): up[k:] |= op[k:] & ~op[:-k] & ((rnd[k:] < .75) if k > 2 else True)
        c[up] = np.array([.92, .95, 1.0]) * (.8 + .2 * rnd[up, None])
    o[..., :3] = c; return o
def seasons(bgdir, z):
    out = lambda n: os.path.join(bgdir, f'{z}_{n}.png')
    tr = load(out('trees')); mid = load(os.path.join(DAY, f'{z}_mid.png')); gr = load(out('ground'))[:14]
    for sea in ('spring', 'autumn', 'winter'):
        save(season(tr, sea, 3), out('trees_' + sea))
        save(nightfar(season(mid, sea, 5), P[z], .6, .3), out('mid_' + sea))
        g = season(gr, sea, 4)
        if sea == 'winter': g[:5, :, :3] = g[:5, :, :3] * .25 + np.array([.88, .92, 1.0]) * .75
        save(g, out('gtop_' + sea))
# ---------- 낮·새벽·노을 (폰 시각대로, 2027-01-03 사용자 "낮도 저런 식으로") ----------
# 낮 그림 한 벌(<z>_d*)을 굽고, 새벽·노을은 게임에서 같은 낮 그림에 색만 곱해요. 하늘만 새벽(_esky)·노을(_usky) 따로.
DP = dict(   # top/hor 하늘, rc 능선 4칸(먼→가까운), haze, tint 먼 풍경 곱할 색
 grass=('2f6fd0', 'a8d8f0', ['8aa4cc', '7390b8', '5a7a98', '476a78'], '9ab8d8', 'ffffff'),
 moss=('2a7a8a', 'a8dcc8', ['7aa8a0', '5a8c84', '467468', '34584e'], '90c0b0', 'e8fff0'),
 sand=('3a8ad8', 'f0e0b8', ['d8b890', 'c49a70', 'a87a58', '8a6046'], 'e8d0a8', 'fff4e0'),
 snow=('4a8ae0', 'e0f0ff', ['b8cce8', '98b0d8', '7a94c0', '5c78a4'], 'd0e0f4', 'f4f8ff'),
 lava=('5a4a4a', 'd89060', ['8a5a4a', '6e4438', '52322a', '3a221c'], 'b07a5a', 'ffe0c8'),
 grave=('5a6a8a', 'c0c4d0', ['8a8ca0', '707488', '585c70', '444858'], 'a8acbc', 'e8ecf4'),
 crystal=('6a5ad0', 'f0c8f0', ['b098d8', '9078c0', '7260a4', '564886'], 'd0b8e8', 'fff0ff'),
 coast=('4a6a8a', 'c8d8e0', ['8aa0b0', '708898', '58707e', '445866'], 'a8bcc8', 'eef4f8'),
 cloud=('2a7ae8', 'e8f4ff', ['c8daf4', 'a8c0e8', '88a4d8', '6a88c0'], 'dce8f8', 'ffffff'),
 swamp=('5a7a4a', 'd0d8a0', ['8a9a6a', '6e8054', '566842', '405032'], 'b0bc8a', 'f4f8e0'),
 shadow=('4a3a4a', 'c09090', ['806070', '684c5c', '503a48', '3c2a36'], 'a88088', 'f0dcdc'),
 spire=('2a5ad8', 'c8d8ff', ['98a8e0', '7a8cd0', '5e70b8', '46589c'], 'b8c4f0', 'f8f8ff'),
 ruin=('3a7ad8', 'd8e8f0', ['a0b4c8', '8098b0', '6a8098', '546a80'], 'b0c4d8', 'fffaf0'),
 library=('4a6ad0', 'f0d8c8', ['b8a8c0', '9a8aa8', '7e7090', '645878'], 'd0c0c8', 'fff4e8'),
 clock=('4a78c0', 'f0dcc0', ['b0a8a0', '948c88', '787070', '5e5858'], 'c8b8a8', 'fff0dc'),
)
EDAWN = ('1c2a5c', 'f0a0a0', 'ffd0a0'); EDUSK = ('2a1a4a', 'ff8a4a', 'ffc070')
def grad_sky(top, hor, glo, sx, sy, sr, sun, stars=0.0, seed=3):
    H = GT; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = (yy / H)[..., None]
    s = hexc(top) * (1 - t) ** 1.2 + hexc(hor) * (1 - (1 - t) ** 1.2) + np.clip((t - .7) / .3, 0, 1) ** 2 * (hexc(glo) - hexc(hor))
    s = q(s, 48); d = np.hypot(xx - sx, yy - sy)
    s = s + q(np.clip(1 - d / (sr * 9), 0, 1) ** 2.2, 14)[..., None] * hexc(glo) * .45; s[d < sr] = hexc(sun)
    if stars:
        rs = np.random.RandomState(seed)
        for i in range(160):
            x, y = int(rs.rand() * W), int(rs.rand() ** 1.6 * H * .5); s[y, x] = np.minimum(1, s[y, x] + .5 * stars * (1 - y / (H * .5)))
    return np.dstack([np.clip(s, 0, 1), np.ones((H, W))])
def cumulus_row(w=960, h=300, seed=1, sun_left=True):
    """낮 뭉게구름 한 줄 (가로로 이어짐). 2027-01-03 고침: 칸 안에 다 들어오게(세로로 잘린 끝 없음),
    아래는 평평하게 자르지 않고 흩어지게, 해 쪽 밝고 반대쪽 은은한 5단 음영, 크기·모양 여러 가지."""
    out = np.zeros((h, w, 4), np.float32); r = np.random.RandomState(seed)
    cols = np.array([hexc(c) for c in ('ffffff', 'f2f6fb', 'dde6f0', 'c4d2e2', 'a9bcd2')])
    kinds = [(300, 150), (220, 120), (150, 86), (110, 64), (260, 110)]
    order = r.permutation(len(kinds)); x0s = np.linspace(0, w, len(kinds), endpoint=False) + r.randint(-20, 20, len(kinds))
    for k, (cw, ch) in zip(order, [kinds[i] for i in order]):
        cw = int(cw * r.uniform(.85, 1.1)); ch = int(ch * r.uniform(.85, 1.1))
        cy_, cx_ = np.mgrid[0:ch, 0:cw].astype(np.float32); m = np.full((ch, cw), -1.0, np.float32)
        nb = 6 + int(cw / 40)
        for j in range(nb):   # 봉우리 공들: 가운데가 높고 양끝은 낮게, 칸 가장자리에서 떨어지게
            u = (j + .5) / nb; br = ch * (.2 + .22 * math.sin(math.pi * u) * r.uniform(.8, 1.15))
            bx = cw * (.12 + .76 * u) + r.uniform(-6, 6); by = ch * .78 - br * .55 + r.uniform(-4, 4)
            br = min(br, bx - 3, cw - 3 - bx, by - 3)
            if br < 4: continue
            m = np.maximum(m, 1 - np.hypot(cx_ - bx, (cy_ - by) * 1.08) / br)
        base = ch * .78 + (fbm(ch, cw, 22, seed * 31 + int(k), 3) - .5) * ch * .3 + np.abs(np.sin(cx_ / cw * math.pi * r.randint(3, 6))) * ch * .06     # 아래쪽 테두리: 물결처럼
        fade = np.clip((base - cy_) / (ch * .09), -1, 1)
        m = np.where(m > 0, np.minimum(m + .12, fade * .6 + .4) + (fbm(ch, cw, 8, seed * 17 + int(k), 3) - .5) * .05, -1)
        body = m > 0
        # 아래 흩어짐: 띄엄띄엄 작은 도트 (체크 무늬 아님, 노이즈로)
        wisp = (~body) & (fade > -.9) & (m > -.2) & (fbm(ch, cw, 3, seed * 7 + int(k), 2) > .6) & (cy_ > base - ch * .05) & (cy_ < base + ch * .12)
        sx = -1 if sun_left else 1
        lt = .55 + (-(cx_ - cw / 2) * sx / cw) * .9 * 0 + (ch * .45 - cy_) / ch * 1.3 + np.clip(m, 0, 1) * .5 + sx * (cx_ - cw / 2) / cw * .7
        idx = np.clip(((1 - np.clip(lt, 0, .999)) * 5).astype(int), 0, 4)
        idx = np.where(fade < .35, np.maximum(idx, 3), idx)   # 아래쪽은 그늘진 색
        # 가장자리 한 칸은 살짝 밝게(햇빛 테두리): 해 쪽 윗면
        col = cols[idx]
        xo = int(x0s[list(order).index(k)]) % w; yo = r.randint(int(h * .05), max(int(h * .05) + 1, h - ch - 4))
        a_ = body | wisp
        col = np.where(wisp[..., None], cols[3], col)
        for yy_ in range(ch):
            row = a_[yy_]
            if not row.any(): continue
            xs = (np.arange(cw) + xo) % w
            out[yo + yy_, xs[row], :3] = col[yy_, row]; out[yo + yy_, xs[row], 3] = np.where(wisp[yy_, row], .75, 1.0)
    return out
def dayset(bgdir, z):
    if z not in DP: return
    top, hor, rc, hz, tint = DP[z]; out = lambda n: os.path.join(bgdir, f'{z}_{n}.png'); D = lambda n: load(os.path.join(DAY, f'{z}_{n}.png'))
    p = P[z]; sx = 110 if p['mx'] < 270 else 430
    save(grad_sky(top, hor, 'e8f4f0', sx, 170, 16, 'fff8e0'), out('dsky'))
    save(grad_sky(EDAWN[0], EDAWN[1], EDAWN[2], 90, 560, 20, 'fff0c0', .35), out('esky'))
    save(grad_sky(EDUSK[0], EDUSK[1], EDUSK[2], 430, 540, 26, 'ffe0a0', .25), out('usky'))
    save(cumulus_row(seed=len(z), sun_left=sx < 300), out('dcloud'))
    pd = dict(p); pd['rcol'] = rc if len(p['rcol']) == 4 else rc[:len(p['rcol'])] if p['rcol'] else []; pd['haze'] = hz; pd['texk'] = .07   # 낮 산은 얼룩 없이 매끈하게 (밤보다 잘 보여서)
    if pd['rcol']:
        n = len(pd['rcol']); save(ridges(pd, [0, 1] if n == 4 else list(range(n))), out('dridge'))
    if z == 'grass': save(ridges(pd, [2, 3], 900), out('dfar'))
    else:
        f = D('far'); f[..., :3] = f[..., :3] * hexc(tint) * .95 * .75 + hexc(hz) * .25; save(f, out('dfar'))
    m = D('mid'); m[..., :3] = m[..., :3] * hexc(tint) * .9 + hexc(hz) * .1; save(m, out('dmid'))
    t = D('tower'); h, w = t.shape[:2]; op = t[..., 3] > .5; xs = np.arange(w)[None, :].repeat(h, 0).astype(np.float32)
    Lr = np.where(op.any(1), np.argmax(op, 1), 0)[:, None]; Rr = np.where(op.any(1), w - 1 - np.argmax(op[:, ::-1], 1), 0)[:, None]
    u = np.clip((xs - Lr) / np.maximum(1, Rr - Lr), 0, 1); side = (1 - u) if sx < 300 else u
    t[..., :3] = t[..., :3] * (.8 + .35 * np.round(side * 3) / 3)[..., None] * .95 + hexc(hz) * .1
    P_ = np.pad(op, 1); ol = np.zeros_like(P_)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): ol |= np.roll(np.roll(P_, dy, 0), dx, 1)
    ol = (ol & ~P_)[1:-1, 1:-1]; t[ol] = [*(hexc(hz) * .3), 1]; save(t, out('dtower'))
def run(bgdir, z):
    p = P[z]; D = lambda n: load(os.path.join(DAY, f'{z}_{n}.png')); out = lambda n: os.path.join(bgdir, f'{z}_{n}.png')
    IN = p.get('indoor', 0); amb = hexc(p['amb'])
    if IN:
        s = D('sky'); e = emis(s[..., :3])[..., None]; s[..., :3] = s[..., :3] * amb * .55 * (1 - e) + s[..., :3] * e * .95; save(s, out('sky'))
        save(nightfar(D('far'), p, .9, .25, False), out('far')); save(nightfar(D('mid'), p, .8, .15, False), out('mid'))
        t = D('tower'); et = emis(t[..., :3])[..., None]; t[..., :3] = t[..., :3] * amb * .62 * (1 - et) + t[..., :3] * et * .95; save(t, out('tower'))
        c = D('cloud'); save(c, out('cloud'))
        m = D('mist'); m[..., 3] *= .5; save(m, out('mist'))
    else:
        save(sky_out(p), out('sky'))
        if p['rcol']:
            n = len(p['rcol']); save(ridges(p, [0, 1] if n == 4 else list(range(n))), out('ridge'))
        if z == 'grass': save(ridges(p, [2, 3], 900), out('far'))
        else: save(nightfar(D('far'), p, .75, .45), out('far'))
        save(nightfar(D('mid'), p, .6, .3), out('mid'))
        c = nightfar(D('cloud'), p, 1.0, .35); c[..., 3] *= .75 if p.get('fx') == 'clouds' else .35; save(round_edges(c), out('cloud'))
        m = D('mist'); m[..., :3] = m[..., :3] * amb * .6 + hexc(p['haze']) * .4; m[..., 3] *= .7; save(m, out('mist'))
        save(nighttower(D('tower'), p), out('tower'))
    for n in ('trees', 'ground'):
        l = load(out(n)); e = emis(l[..., :3]) * l[..., 3]
        if e.max() > .5 and (e > .5).sum() > 30: save(np.dstack([l[..., :3], e]), out(n + '_em'))
        elif os.path.exists(out(n + '_em')): os.remove(out(n + '_em'))
    if z in SEASON_ZONES: seasons(bgdir, z)
    if not IN: dayset(bgdir, z)
    print(z, 'AMB', '0x%02X%02X%02X' % tuple((amb * .42 * 255).astype(int)))
if __name__ == '__main__':
    bgdir = sys.argv[1]; zs = sys.argv[2:] or list(P)
    for z in zs: run(bgdir, z)
