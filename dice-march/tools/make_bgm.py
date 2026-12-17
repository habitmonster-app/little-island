# 다이스 원정대 배경음악 만들기 (외부 소리 파일 없이 numpy로 직접 합성)
# 사용: python3 make_bgm.py <outdir>   -> <outdir>/bgm_field.wav, bgm_boss.wav (이음새 없이 반복되는 길이)
# ogg 변환: ffmpeg -i bgm_field.wav -c:a libvorbis -q:a 4 bgm_field.ogg
import sys, os, wave
import numpy as np

SR = 32000
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(s):
    if s is None or s == 'r':
        return None
    n = NOTE[s[0]]; i = 1
    while s[i] in '#b':
        n += 1 if s[i] == '#' else -1; i += 1
    return 12 * (int(s[i:]) + 1) + n


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class Song:
    def __init__(self, bpm, bars, beats=4):
        self.bpm = bpm; self.beat = 60 / bpm; self.bar = self.beat * beats
        self.L = int(round(bars * self.bar * SR))
        self.buf = np.zeros(self.L + SR * 4)  # 꼬리는 나중에 맨 앞으로 감아서 이음새 없앰
        self.rng = np.random.default_rng(7)

    def add(self, t, sig, pan=0.0):
        i = int(round(t * SR)); j = i + len(sig)
        self.buf[i:j] += sig

    def finish(self, echo=(0.0, 0.0)):
        b = self.buf
        d, g = echo
        if g > 0:  # 간단한 메아리 (박자에 맞춘 지연)
            n = int(d * SR); e = np.zeros_like(b)
            for k in range(1, 4):
                e[n * k:] += b[:-n * k] * (g ** k)
            b = b + e
        out = b[:self.L].copy()
        tail = b[self.L:]
        k = 0
        while k < len(tail):  # 반복 이음새: 끝을 넘친 소리를 맨 앞에 더함
            m = min(self.L, len(tail) - k); out[:m] += tail[k:k + m]; k += m
        # 아주 부드러운 저역 정리 + 소프트 클립
        out = np.tanh(out * 1.1)
        return out / np.max(np.abs(out)) * 0.82


def env(n, a=0.005, d=0.0, s=1.0, r=0.03, decay=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    if decay:
        e = e * (s + (1 - s) * np.exp(-t * decay))
    rel = np.clip((n - np.arange(n)) / (r * SR), 0, 1)
    return e * rel


def osc(kind, f, n, vib=0.0, duty=0.5):
    t = np.arange(n) / SR
    if vib:  # 살짝 늦게 들어오는 비브라토
        dv = np.minimum(1, t / 0.25) * vib
        ph = np.cumsum(f * (1 + dv * np.sin(2 * np.pi * 5.5 * t)) / SR)
    else:
        ph = f * t
    p = ph % 1
    if kind == 'sq':
        return np.where(p < duty, 1.0, -1.0)
    if kind == 'tri':
        return 4 * np.abs(p - 0.5) - 1
    if kind == 'saw':
        return 2 * p - 1
    return np.sin(2 * np.pi * p)


def lowpass(x, k):
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, 'same')


def lead(f, dur, vol=0.2):  # 주선율: 25% 펄스 + 사인 섞어 부드러운 칩튠
    n = int(dur * SR)
    w = 0.55 * osc('sq', f, n, vib=0.006, duty=0.25) + 0.45 * osc('sin', f, n, vib=0.006)
    return lowpass(w, 3) * env(n, 0.006, s=0.7, decay=3.0, r=0.04) * vol


def harm(f, dur, vol=0.07):  # 화음 받침 (50% 펄스, 길게)
    n = int(dur * SR)
    w = osc('sq', f, n, duty=0.5) * 0.5 + osc('sin', f, n) * 0.5
    return lowpass(w, 6) * env(n, 0.03, s=0.6, decay=1.2, r=0.08) * vol


def bass(f, dur, vol=0.32):
    n = int(dur * SR)
    return osc('tri', f, n) * env(n, 0.003, s=0.8, decay=4, r=0.02) * vol


def bell(f, dur, vol=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) + 0.15 * np.sin(2 * np.pi * f * 3.0 * t)
    return w * env(n, 0.002, s=0.0, decay=7, r=0.02) * vol


def kick(vol=0.55):
    n = int(0.22 * SR); t = np.arange(n) / SR
    f = 52 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * vol


def snare(rng, vol=0.28):
    n = int(0.2 * SR); t = np.arange(n) / SR
    nz = lowpass(rng.standard_normal(n), 2) * np.exp(-t * 20)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    return (nz * 0.8 + tone * 0.5) * vol


def hat(rng, vol=0.06, open_=False):
    n = int((0.12 if open_ else 0.04) * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 4)  # 고역만
    return nz * np.exp(-t * (25 if open_ else 80)) * vol


def tom(f, vol=0.3):
    n = int(0.25 * SR); t = np.arange(n) / SR
    ff = f * (1 + 0.6 * np.exp(-t * 20))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 11) * vol


CH = {  # 화음 (MIDI, 낮은 음부터)
    'Dm': [50, 53, 57], 'C': [48, 52, 55], 'Bb': [46, 50, 53], 'A': [45, 49, 52], 'F': [41, 45, 48],
    'Gm': [43, 46, 50], 'Em': [40, 43, 47], 'D': [50, 54, 57], 'B': [47, 51, 54], 'G': [43, 47, 50], 'Am': [45, 48, 52],
}


def put_mel(s, bars_mel, start_bar, unit, fn=lead, vol=0.2, oct_=0):
    t = start_bar * s.bar
    for bar in bars_mel:
        for nn, d in bar:
            m = midi(nn)
            if m is not None:
                s.add(t, fn(hz(m + oct_), d * unit * 0.96, vol))
            t += d * unit


# ───────────────────────── 들판 (원정대의 행진) ─────────────────────────
def field_pass(s, o, v):
    """o = 시작 마디, v = 0 첫 바퀴, 1 두 번째 바퀴(변주)"""
    e = s.beat / 2  # 8분음표
    A_ch = ['Dm', 'C', 'Bb', 'C', 'Dm', 'C', 'Bb', 'A']
    A2_ch = ['Dm', 'C', 'Bb', 'C', 'Dm', 'C', 'Bb', 'Dm']
    B_ch = ['F', 'C', 'Gm', 'Dm', 'Bb', 'F', 'Gm', 'A']
    chords = A_ch + A2_ch + B_ch + A_ch
    A = [
        [('D5', 2), ('A4', 1), ('D5', 1), ('E5', 2), ('F5', 2)],
        [('E5', 3), ('C5', 1), ('G4', 2), ('C5', 2)],
        [('D5', 2), ('F5', 2), ('F5', 1), ('E5', 1), ('D5', 2)],
        [('E5', 4), ('C5', 2), ('E5', 2)],
        [('D5', 2), ('A4', 1), ('D5', 1), ('E5', 2), ('F5', 2)],
        [('G5', 3), ('F5', 1), ('E5', 2), ('C5', 2)],
        [('D5', 2), ('F5', 1), ('E5', 1), ('D5', 2), ('C5', 2)],
        [('C#5', 2), ('E5', 2), ('A4', 4)],
    ]
    A2 = A[:6] + [
        [('D5', 2), ('E5', 1), ('F5', 1), ('G5', 2), ('E5', 2)],
        [('D5', 6), ('r', 2)],
    ]
    B = [
        [('A5', 3), ('G5', 1), ('F5', 2), ('C5', 2)],
        [('G5', 3), ('F5', 1), ('E5', 2), ('C5', 2)],
        [('D5', 2), ('G5', 2), ('A5', 2), ('Bb5', 2)],
        [('A5', 6), ('F5', 2)],
        [('F5', 2), ('G5', 1), ('F5', 1), ('D5', 2), ('F5', 2)],
        [('A5', 3), ('G5', 1), ('F5', 2), ('A5', 2)],
        [('G5', 2), ('F5', 2), ('E5', 2), ('D5', 2)],
        [('E5', 4), ('C#5', 2), ('A4', 2)],
    ]
    put_mel(s, A, o + 0, e, vol=0.19)
    put_mel(s, A2, o + 8, e, vol=0.19)
    put_mel(s, A2, o + 8, e, fn=lambda f, d, vv: harm(f, d, vv), vol=0.045, oct_=-12)  # 두 번째엔 아래 옥타브 겹침
    if v:
        put_mel(s, B[:4], o + 16, e, fn=lambda f, d, vv: bell(f, d * 2, vv), vol=0.09)  # 쉬어 가는 구간: 종소리 선율
        put_mel(s, B[4:], o + 20, e, vol=0.2)
        put_mel(s, B[4:], o + 20, e, fn=lambda f, d, vv: harm(f, d, vv), vol=0.04, oct_=-12)
        put_mel(s, A, o + 0, e, fn=lambda f, d, vv: bell(f, d, vv), vol=0.035, oct_=12)  # 한 옥타브 위 반짝임
        put_mel(s, A, o + 24, e, fn=lambda f, d, vv: harm(f, d, vv), vol=0.045, oct_=-12)
    else:
        put_mel(s, B, o + 16, e, vol=0.2)
    put_mel(s, A, o + 24, e, vol=0.19)
    for b, c in enumerate(chords):
        t0 = (o + b) * s.bar; ch = CH[c]
        quiet = v and 16 <= b < 20  # 두 번째 바퀴 B 앞 4마디: 북 쉼
        # 화음 받침: 2박씩 두 번
        for h in (0, 2):
            for m in ch:
                s.add(t0 + h * s.beat, harm(hz(m + 12), 2 * s.beat * 0.95, 0.035))
        # 베이스: 행진 리듬 (근음-근음-5도-근음)
        r = ch[0] - 12
        if quiet:
            s.add(t0, bass(hz(r), 4 * s.beat * 0.9, 0.22)); pat = []
        else:
            pat = [(0, r, 1.5), (1.5, r, .5), (2, r + 7, 1), (3, r, .5), (3.5, r + 12, .5)]
        for off, m, d in pat:
            s.add(t0 + off * s.beat, bass(hz(m), d * s.beat * 0.9))
        # 드럼
        for k in range(8):
            t = t0 + k * e
            s.add(t, hat(s.rng, 0.05 if k % 2 else 0.07))
        if not quiet:
            s.add(t0, kick()); s.add(t0 + 2 * s.beat, kick(0.45)); s.add(t0 + 2.5 * s.beat, kick(0.3))
            s.add(t0 + s.beat, snare(s.rng)); s.add(t0 + 3 * s.beat, snare(s.rng))
        if b % 8 == 7:  # 8마디마다 북 넘김
            for i, f in enumerate([180, 150, 120, 100]):
                s.add(t0 + 3 * s.beat + i * s.beat / 4, tom(f, 0.22))
        # B 구간: 반짝이는 16분 아르페지오
        if 16 <= b < 24 or (v and b >= 8):
            ar = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[1] + 24]
            for i in range(16):
                s.add(t0 + i * s.beat / 4, bell(hz(ar[i % 4]), s.beat / 4 * 2, 0.045))
        elif b % 2 == 0:  # 나머지: 마디 첫 박에 종 한 번
            s.add(t0, bell(hz(ch[2] + 24), s.beat, 0.05))


def field():
    s = Song(bpm=112, bars=64)  # 두 바퀴(두 번째는 변주) = 약 2분 17초마다 반복
    field_pass(s, 0, 0)
    field_pass(s, 32, 1)
    return s.finish(echo=(s.beat * 0.75, 0.22))



# ───────────────────────── 보스 (주사위가 운명을 정할 때) ─────────────────────────
def boss():
    s = Song(bpm=148, bars=16)
    e = s.beat / 2; x = s.beat / 4
    chords = ['Em', 'C', 'D', 'B', 'Em', 'C', 'Am', 'B'] * 2
    M1 = [
        [('E5', 3), ('B4', 1), ('E5', 2), ('G5', 2)],
        [('F#5', 3), ('E5', 1), ('C5', 4)],
        [('D5', 2), ('F#5', 2), ('A5', 2), ('F#5', 2)],
        [('D#5', 6), ('B4', 2)],
        [('E5', 2), ('G5', 2), ('B5', 3), ('A5', 1)],
        [('G5', 2), ('E5', 2), ('C5', 2), ('E5', 2)],
        [('A5', 3), ('G5', 1), ('F#5', 2), ('E5', 2)],
        [('D#5', 4), ('F#5', 2), ('B5', 2)],
    ]
    M2 = M1[:6] + [
        [('A5', 2), ('C6', 2), ('B5', 2), ('A5', 2)],
        [('B5', 3), ('A5', 1), ('F#5', 2), ('D#5', 2)],
    ]
    put_mel(s, M1, 0, e, fn=lambda f, d, v: lead(f, d, v) + 0.4 * lead(f * 1.005, d, v), vol=0.15)
    put_mel(s, M2, 8, e, fn=lambda f, d, v: lead(f, d, v) + 0.4 * lead(f * 1.005, d, v), vol=0.15)
    put_mel(s, M2, 8, e, fn=lambda f, d, v: harm(f, d, v), vol=0.05, oct_=-12)
    for b, c in enumerate(chords):
        t0 = b * s.bar; ch = CH[c]
        # 몰아치는 16분 베이스
        r = ch[0] - 12 if ch[0] >= 43 else ch[0]
        for i in range(16):
            m = r + (12 if i % 4 == 2 else 0)
            s.add(t0 + i * x, bass(hz(m), x * 0.85, 0.27))
        # 화음 엇박 찌르기
        for off in (0.5, 1.5, 2.5, 3.5):
            for m in ch:
                s.add(t0 + off * s.beat, harm(hz(m + 12), e * 0.7, 0.04))
        # 드럼: 4박 킥 + 2·4 스네어 + 16분 하이햇
        for k in range(4):
            s.add(t0 + k * s.beat, kick(0.5))
        s.add(t0 + s.beat, snare(s.rng, 0.3)); s.add(t0 + 3 * s.beat, snare(s.rng, 0.3))
        for i in range(16):
            s.add(t0 + i * x, hat(s.rng, 0.045 if i % 2 else 0.06, open_=(i % 8 == 6)))
        if b % 4 == 3:
            for i, f in enumerate([200, 170, 140, 110, 90, 80]):
                s.add(t0 + 2.5 * s.beat + i * x, tom(f, 0.24))
    return s.finish(echo=(s.beat * 0.5, 0.15))


def save(path, x):
    pcm = (x * 32767).astype(np.int16)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    print(path, round(len(x) / SR, 1), 'sec')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, 'bgm_field.wav'), field())
    save(os.path.join(out, 'bgm_boss.wav'), boss())
