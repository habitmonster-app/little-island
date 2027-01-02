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
 ruin=dict(indoor=1, amb='5a6090', haze='1a1c2a'),
 library=dict(indoor=1, amb='6a5a90', haze='1c1628'),
 clock=dict(indoor=1, amb='6a6478', haze='1c1a20'),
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
def emis(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3)
    return np.clip((mx - .62) * 4, 0, 1) * np.clip((sat - .35) * 3, 0, 1)
def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
def save(a, p): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(p, optimize=True)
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
        cc = col * (.9 + .2 * tex) + rim[..., None] * (hexc('8c86c8') - col) * (lit[None, :, None] * .45) * (1 - i * .2)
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
        c = nightfar(D('cloud'), p, 1.0, .35); c[..., 3] *= .75 if p.get('fx') == 'clouds' else .35; save(c, out('cloud'))
        m = D('mist'); m[..., :3] = m[..., :3] * amb * .6 + hexc(p['haze']) * .4; m[..., 3] *= .7; save(m, out('mist'))
        t = D('tower'); o = t[..., :3].copy(); win = emis(o) > .3; t[..., :3] = o * .14 + hexc(p['haze']) * .62; t[win, :3] = np.maximum(o[win], hexc('ffc866') * .8); save(t, out('tower'))
    for n in ('trees', 'ground'):
        l = load(out(n)); e = emis(l[..., :3]) * l[..., 3]
        if e.max() > .5 and (e > .5).sum() > 30: save(np.dstack([l[..., :3], e]), out(n + '_em'))
        elif os.path.exists(out(n + '_em')): os.remove(out(n + '_em'))
    print(z, 'AMB', '0x%02X%02X%02X' % tuple((amb * .42 * 255).astype(int)))
if __name__ == '__main__':
    bgdir = sys.argv[1]; zs = sys.argv[2:] or list(P)
    for z in zs: run(bgdir, z)
