# 다이스 원정대 배경음악 만들기 (외부 소리 파일 없이 numpy로 직접 합성). 지금 쓰는 곡 = 맨 아래 피아노 field()/boss() (위의 같은 이름 함수는 예전 곡, 덮어써짐)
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


# ───────────────── 잔잔한 곡 (사용자 2026-12-24: "전체적으로 잔잔한 음악으로, 조용조용하게") ─────────────────
def flute(f, dur, vol=0.12):  # 부드러운 피리 같은 소리: 천천히 들어오고 살짝 떨림
    n = int(dur * SR)
    w = osc('sin', f, n, vib=0.004) + 0.18 * osc('sin', f * 2, n, vib=0.004) + 0.05 * osc('tri', f, n)
    return w * env(n, 0.06, s=0.75, decay=1.2, r=0.15) * vol


def pad(f, dur, vol=0.03):  # 따뜻하게 깔리는 소리 (살짝 어긋난 사인 셋)
    n = int(dur * SR)
    w = osc('sin', f, n) + osc('sin', f * 1.004, n) * 0.7 + osc('sin', f * 0.996, n) * 0.7
    return w * env(n, 0.5, s=1.0, r=0.6) * vol


def harp(f, dur, vol=0.05):  # 퉁기는 소리
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t) + 0.08 * np.sin(2 * np.pi * f * 3 * t)
    return w * env(n, 0.003, s=0.0, decay=3.5, r=0.05) * vol


def soft_bass(f, dur, vol=0.16):
    n = int(dur * SR)
    return lowpass(osc('tri', f, n), 8) * env(n, 0.02, s=0.6, decay=1.5, r=0.1) * vol


def shaker(rng, vol=0.012):
    n = int(0.06 * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 4)
    return nz * np.minimum(1, t / 0.01) * np.exp(-t * 50) * vol


def soft_drum(vol=0.16):  # 멀리서 울리는 낮은 북
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 60 + 30 * np.exp(-t * 12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.01) * np.exp(-t * 6) * vol


CALM_BPM = 84
CH.update({'Fmaj7': [41, 45, 48, 52], 'Cadd9': [48, 50, 52, 55], 'Dm7': [50, 53, 57, 60], 'Bbmaj7': [46, 50, 53, 57],
           'Am7': [45, 48, 52, 55], 'Gm7': [43, 46, 50, 53], 'C/E': [52, 55, 60], 'Asus': [45, 50, 52]})


def calm_pass(s, o, v):
    e = s.beat / 2
    chords = (['Fmaj7', 'Cadd9', 'Dm7', 'Bbmaj7'] * 2 + ['Fmaj7', 'Cadd9', 'Dm7', 'Bbmaj7', 'Gm7', 'Am7', 'Bbmaj7', 'Cadd9']
              + ['Dm7', 'Am7', 'Bbmaj7', 'Fmaj7', 'Gm7', 'Am7', 'Bbmaj7', 'Asus'] + ['Fmaj7', 'Cadd9', 'Dm7', 'Bbmaj7', 'Gm7', 'C/E', 'Fmaj7', 'Cadd9'])
    A = [
        [('A5', 4), ('G5', 2), ('F5', 2)], [('E5', 6), ('r', 2)],
        [('F5', 2), ('A5', 2), ('D6', 3), ('C6', 1)], [('A5', 8)],
        [('A5', 4), ('G5', 2), ('F5', 2)], [('E5', 4), ('G5', 4)],
        [('F5', 3), ('E5', 1), ('D5', 4)], [('r', 8)],
    ]
    A2 = [
        [('C6', 4), ('A5', 2), ('F5', 2)], [('G5', 6), ('E5', 2)],
        [('F5', 2), ('A5', 2), ('C6', 2), ('D6', 2)], [('D6', 4), ('C6', 4)],
        [('Bb5', 4), ('A5', 2), ('G5', 2)], [('A5', 4), ('E5', 4)],
        [('F5', 4), ('D5', 4)], [('E5', 8)],
    ]
    B = [
        [('D5', 3), ('F5', 1), ('A5', 4)], [('G5', 4), ('E5', 4)],
        [('F5', 3), ('D5', 1), ('Bb4', 4)], [('C5', 8)],
        [('D5', 2), ('G5', 2), ('Bb5', 4)], [('A5', 4), ('E5', 4)],
        [('F5', 2), ('G5', 2), ('A5', 2), ('D5', 2)], [('E5', 8)],
    ]
    A3 = A[:4] + [[('Bb5', 4), ('A5', 2), ('G5', 2)], [('G5', 4), ('E5', 4)], [('F5', 8)], [('r', 8)]]
    mel = A + A2 + B + A3
    if v:  # 두 번째 바퀴: 첫 8마디는 선율 없이 하프만, 나머지는 하프가 선율을 같이
        put_mel(s, mel[8:], o + 8, e, fn=flute, vol=0.11)
        put_mel(s, mel[:8], o, e, fn=lambda f, d, vv: harp(f, d * 1.5, vv), vol=0.05)
        put_mel(s, mel[16:24], o + 16, e, fn=lambda f, d, vv: harp(f, d * 1.5, vv), vol=0.035, oct_=-12)
    else:
        put_mel(s, mel, o, e, fn=flute, vol=0.11)
    for b, c in enumerate(chords):
        t0 = (o + b) * s.bar; ch = CH[c]
        for m in ch:
            s.add(t0, pad(hz(m), s.bar * 1.02, 0.018))
        s.add(t0, soft_bass(hz(ch[0] - 12), 2 * s.beat)); s.add(t0 + 2 * s.beat, soft_bass(hz(ch[0] - 12 + (7 if b % 2 else 0)), 2 * s.beat, 0.12))
        up = ch + [ch[0] + 12]
        arp = [up[0], up[1], up[2], up[-1], up[2], up[1], up[2], up[1]]
        for i, m in enumerate(arp):  # 8분 하프 아르페지오 (천천히 퉁기기)
            s.add(t0 + i * e, harp(hz(m + 12), e * 3, 0.026 if i % 2 else 0.034))
        if not (b < 8 and v == 0):  # 첫 8마디는 흔들이 없이
            for k in range(8):
                s.add(t0 + k * e, shaker(s.rng, 0.010 if k % 2 == 0 else 0.007))


def field():
    s = Song(bpm=CALM_BPM, bars=64)  # 두 바퀴 = 약 3분 3초마다 반복
    calm_pass(s, 0, 0)
    calm_pass(s, 32, 1)
    return s.finish(echo=(s.beat * 0.75, 0.3)) * 0.8


def boss():
    # 들판 곡과 같은 빠르기·같은 조: 낮은 북과 단조 화음으로 조금 긴장감만, 시끄럽지 않게
    s = Song(bpm=CALM_BPM, bars=16)
    e = s.beat / 2
    chords = ['Dm7', 'Bbmaj7', 'Gm7', 'Asus', 'Dm7', 'Bbmaj7', 'Gm7', 'A'] * 2
    M = [
        [('D5', 4), ('E5', 2), ('F5', 2)], [('F5', 4), ('D5', 4)],
        [('G5', 3), ('F5', 1), ('E5', 4)], [('E5', 8)],
        [('A5', 4), ('G5', 2), ('F5', 2)], [('F5', 4), ('D5', 4)],
        [('Bb4', 2), ('D5', 2), ('G5', 4)], [('C#5', 8)],
    ]
    put_mel(s, M, 0, e, fn=flute, vol=0.1)
    put_mel(s, M, 8, e, fn=flute, vol=0.1)
    put_mel(s, M, 8, e, fn=lambda f, d, vv: pad(f, d, vv), vol=0.02, oct_=-12)
    for b, c in enumerate(chords):
        t0 = b * s.bar; ch = CH[c]
        for m in ch:
            s.add(t0, pad(hz(m), s.bar * 1.02, 0.02))
        for i in range(8):  # 낮게 두근거리는 8분 베이스
            s.add(t0 + i * e, soft_bass(hz(ch[0] - 12), e * 0.9, 0.13 if i % 2 == 0 else 0.09))
        s.add(t0, soft_drum(0.2)); s.add(t0 + 2 * s.beat, soft_drum(0.15)); s.add(t0 + 3.5 * s.beat, soft_drum(0.1))
        for k in range(8):
            s.add(t0 + k * e, shaker(s.rng, 0.011 if k % 2 == 0 else 0.008))
        for i, m in enumerate([ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[1] + 12]):
            s.add(t0 + i * s.beat, harp(hz(m + 12), s.beat * 2, 0.025))
    return s.finish(echo=(s.beat * 0.75, 0.3)) * 0.8


# ───────────────── 피아노 (사용자 2026-12-26: "음악을 피아노 소리로 잔잔한 걸로") ─────────────────
PIANO_BPM = 72


def piano(f, dur, vol=0.1):
    """현 두 줄이 살짝 어긋난 피아노 소리: 높은 배음일수록 빨리 사그라들고, 높은 음일수록 짧게 울려요."""
    ring = min(dur + 0.6, 4.0)  # 페달 밟은 듯 조금 더 울림
    n = int(ring * SR); t = np.arange(n) / SR
    B = 0.0003; w = np.zeros(n)
    base = 0.5 + f / 700.0
    for k in range(1, 9):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > SR / 2.2:
            break
        a = 1.0 / k ** 1.3
        dk = base * (1 + 0.55 * (k - 1))
        e = 0.65 * np.exp(-t * dk * 2.5) + 0.35 * np.exp(-t * dk * 0.45)  # 처음엔 빨리, 뒤엔 길게
        w += a * e * (np.sin(2 * np.pi * fk * t) + 0.8 * np.sin(2 * np.pi * fk * 1.0007 * t + 0.4))
    w *= np.minimum(1, t / 0.002)
    off = int(dur * SR)  # 건반을 뗀 뒤 부드럽게 사라짐
    if off < n:
        rel = np.ones(n); rel[off:] = np.exp(-(t[off:] - t[off]) * 5)
        w *= rel
    return lowpass(w, 2) * vol


CH.update({'Am9': [45, 52, 59, 60], 'Fmaj9': [41, 48, 52, 55], 'Cmaj7': [48, 55, 59, 64], 'G6': [43, 50, 52, 59],
           'Em7': [40, 47, 50, 55], 'Dm9': [38, 45, 52, 53], 'E7sus': [40, 47, 50, 54]})


def lh_arp(s, t0, ch, e, vol):  # 왼손: 천천히 펼친 화음 (8분음표)
    root = ch[0] - 12 if ch[0] > 44 else ch[0]
    seq = [root, root + 7, ch[1] if ch[1] - root > 7 else ch[1] + 12, ch[2], ch[-1], ch[2], root + 12, ch[1] + 12 if ch[1] + 12 - root < 24 else ch[1]]
    for i, m in enumerate(seq):
        s.add(t0 + i * e, piano(hz(m), e * (4 if i == 0 else 2.2), vol * (1.1 if i == 0 else 0.75 if i % 2 else 0.85)))


def piano_pass(s, o, v):
    e = s.beat / 2
    prog = ['Am9', 'Fmaj9', 'Cmaj7', 'G6', 'Am9', 'Fmaj9', 'Dm9', 'E7sus',
            'Fmaj9', 'G6', 'Em7', 'Am9', 'Dm9', 'G6', 'Cmaj7', 'E7sus',
            'Fmaj9', 'Cmaj7', 'G6', 'Am9', 'Fmaj9', 'Em7', 'Dm9', 'E7sus',
            'Am9', 'Fmaj9', 'Cmaj7', 'G6', 'Fmaj9', 'G6', 'Am9', 'Am9']
    A = [[('E5', 4), ('C5', 2), ('B4', 2)], [('A4', 6), ('C5', 2)],
         [('G5', 4), ('E5', 2), ('D5', 2)], [('D5', 8)],
         [('E5', 4), ('C5', 2), ('B4', 2)], [('A4', 4), ('C5', 2), ('F5', 2)],
         [('E5', 3), ('D5', 1), ('C5', 4)], [('B4', 8)]]
    B = [[('A4', 2), ('C5', 2), ('F5', 4)], [('D5', 2), ('G5', 2), ('B4', 4)],
         [('E5', 3), ('G5', 1), ('B5', 4)], [('A5', 8)],
         [('F5', 3), ('E5', 1), ('D5', 4)], [('D5', 2), ('E5', 2), ('G5', 4)],
         [('E5', 4), ('G4', 4)], [('G#4', 8)]]
    C = [[('C6', 4), ('A5', 2), ('F5', 2)], [('G5', 4), ('E5', 4)],
         [('D5', 2), ('G5', 2), ('B5', 4)], [('C6', 4), ('A5', 4)],
         [('A5', 4), ('F5', 2), ('C5', 2)], [('B4', 2), ('E5', 2), ('G5', 4)],
         [('F5', 3), ('E5', 1), ('D5', 4)], [('E5', 8)]]
    D = A[:4] + [[('F5', 4), ('E5', 2), ('C5', 2)], [('D5', 4), ('B4', 4)], [('A4', 8)], [('r', 8)]]
    mel = A + B + C + D
    if v:  # 두 번째 바퀴: 첫 8마디는 왼손만, 나머지는 한 옥타브 위로 더 여리게
        put_mel(s, mel[8:], o + 8, e, fn=piano, vol=0.075, oct_=12)
    else:
        put_mel(s, mel, o, e, fn=piano, vol=0.1)
    for b, c in enumerate(prog):
        lh_arp(s, (o + b) * s.bar, CH[c], e, 0.055)


def field():
    s = Song(bpm=PIANO_BPM, bars=64)  # 두 바퀴 = 약 3분 33초마다 반복
    piano_pass(s, 0, 0)
    piano_pass(s, 32, 1)
    return s.finish(echo=(s.beat * 0.75, 0.25)) * 0.8


def boss():
    # 들판 곡과 같은 빠르기·같은 조(A단조): 낮은 왼손 옥타브가 두근두근, 오른손은 조용한 단조 선율
    s = Song(bpm=PIANO_BPM, bars=16)
    e = s.beat / 2
    prog = ['Am9', 'Fmaj9', 'Dm9', 'E7sus'] * 4
    M = [[('A4', 2), ('C5', 2), ('E5', 4)], [('F5', 4), ('E5', 2), ('C5', 2)],
         [('D5', 2), ('F5', 2), ('A5', 4)], [('G#5', 6), ('E5', 2)],
         [('A5', 4), ('G5', 2), ('E5', 2)], [('F5', 4), ('C5', 4)],
         [('D5', 3), ('E5', 1), ('F5', 4)], [('E5', 8)]]
    put_mel(s, M, 0, e, fn=piano, vol=0.09)
    put_mel(s, M, 8, e, fn=piano, vol=0.07, oct_=12)
    put_mel(s, M, 8, e, fn=piano, vol=0.05)
    for b, c in enumerate(prog):
        t0 = b * s.bar; ch = CH[c]
        r = ch[0] - 12 if ch[0] > 44 else ch[0]
        for i in range(8):  # 낮은 옥타브 8분 반복
            m = r + 12 if i % 2 == 0 else r + 24  # 폰 스피커에서도 들리게 너무 낮지 않게
            s.add(t0 + i * e, piano(hz(m), e * 1.2, 0.06 if i % 2 == 0 else 0.04))
        for h in (1, 3):  # 화음 살짝
            for m in ch[1:]:
                s.add(t0 + h * s.beat, piano(hz(m), s.beat, 0.025))
    return s.finish(echo=(s.beat * 0.75, 0.25)) * 0.8


def save(path, x):
    pcm = (x * 32767).astype(np.int16)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    print(path, round(len(x) / SR, 1), 'sec')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, 'bgm_field.wav'), field())
    save(os.path.join(out, 'bgm_boss.wav'), boss())
