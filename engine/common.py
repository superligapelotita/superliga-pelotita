import cairocffi as cairo, numpy as np, subprocess, wave, math, random

W, H, FPS = 720, 1280, 30
SR = 44100

TEAMS = {}
def _t(key, name, short, c1, c2, kit, rank):
    TEAMS[key] = dict(name=name, short=short, c1=c1, c2=c2, kit=kit, rank=rank)
AZ, AM, RO, BL, NE, CE = (0.0, 0.22, 0.58), (1.0, 0.80, 0.05), (0.84, 0.06, 0.12), (1, 1, 1), (0.08, 0.08, 0.08), (0.45, 0.75, 0.95)
_t('boca', 'BOCA', 'BOCA', AZ, AM, 'band', 1)
_t('river', 'RIVER', 'RIVER', BL, RO, 'sash', 2)
_t('racing', 'RACING', 'RACING', CE, BL, 'vstripes', 3)
_t('independiente', 'INDEPENDIENTE', 'INDEPTE', RO, BL, 'solid', 4)
_t('sanlorenzo', 'SAN LORENZO', 'S. LORENZO', (0.05, 0.18, 0.5), RO, 'vstripes', 5)
_t('estudiantes', 'ESTUDIANTES', 'PINCHA', RO, BL, 'vstripes', 6)
_t('velez', 'VELEZ', 'VELEZ', BL, (0.1, 0.25, 0.65), 'vee', 7)
_t('huracan', 'HURACAN', 'HURACAN', BL, RO, 'ring', 8)
_t('newells', "NEWELL'S", "NEWELL'S", RO, NE, 'half', 9)
_t('central', 'ROSARIO CENTRAL', 'CENTRAL', (0.05, 0.25, 0.6), AM, 'vstripes', 10)
_t('talleres', 'TALLERES', 'TALLERES', (0.05, 0.12, 0.35), BL, 'vstripes', 11)
_t('belgrano', 'BELGRANO', 'BELGRANO', (0.35, 0.68, 0.92), (0.1, 0.2, 0.4), 'ring', 12)
_t('lanus', 'LANUS', 'LANUS', (0.5, 0.05, 0.12), BL, 'ring', 13)
_t('banfield', 'BANFIELD', 'BANFIELD', BL, (0.0, 0.5, 0.2), 'band', 14)
_t('gimnasia', 'GIMNASIA', 'GIMNASIA', BL, (0.05, 0.15, 0.45), 'band', 15)
_t('argentinos', 'ARGENTINOS', 'BICHOS', RO, BL, 'vee', 16)
_t('union', 'UNION', 'UNION', BL, RO, 'vstripes', 17)
_t('platense', 'PLATENSE', 'PLATENSE', BL, (0.42, 0.24, 0.1), 'band', 18)
_t('tigre', 'TIGRE', 'TIGRE', (0.05, 0.15, 0.45), RO, 'band', 19)
_t('defensa', 'DEFENSA Y JUSTICIA', 'DEFENSA', AM, (0.0, 0.5, 0.25), 'half', 20)


def text(ctx, s, x, y, size, color=(1, 1, 1), align='center', stroke=None, bold=True, maxw=None):
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    if maxw and w > maxw:
        size *= maxw / w; ctx.set_font_size(size); xb, yb, w, h, xa, ya = ctx.text_extents(s)
    x0 = {'center': x - w / 2 - xb, 'left': x - xb, 'right': x - w - xb}[align]
    ctx.new_path()
    ctx.move_to(x0, y - h / 2 - yb)
    ctx.text_path(s)
    if stroke:
        ctx.set_source_rgb(*stroke[0]); ctx.set_line_width(stroke[1])
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgb(*color); ctx.fill()


def fill_kit(ctx, team, x0, y0, w, h):
    """Fill rect (already clipped by caller) with team kit pattern."""
    t = TEAMS[team]; c1, c2 = t['c1'], t['c2']; k = t['kit']
    ctx.set_source_rgb(*c1); ctx.rectangle(x0, y0, w, h); ctx.fill()
    ctx.set_source_rgb(*c2)
    if k == 'band':
        ctx.rectangle(x0, y0 + h * 0.36, w, h * 0.28); ctx.fill()
    elif k == 'sash':
        ctx.move_to(x0, y0 + h * 0.75); ctx.line_to(x0 + w * 0.25, y0 + h)
        ctx.line_to(x0 + w, y0 + h * 0.25); ctx.line_to(x0 + w * 0.75, y0)
        ctx.close_path(); ctx.fill()
    elif k == 'half':
        ctx.rectangle(x0 + w / 2, y0, w / 2, h); ctx.fill()
    elif k == 'vee':
        ctx.move_to(x0, y0 + h * 0.15); ctx.line_to(x0 + w / 2, y0 + h * 0.7); ctx.line_to(x0 + w, y0 + h * 0.15)
        ctx.line_to(x0 + w, y0 + h * 0.35); ctx.line_to(x0 + w / 2, y0 + h * 0.9); ctx.line_to(x0, y0 + h * 0.35); ctx.close_path(); ctx.fill()
    elif k == 'ring':
        ctx.set_line_width(w * 0.14); ctx.arc(x0 + w / 2, y0 + h / 2, w * 0.36, 0, 2 * math.pi); ctx.stroke()
    elif k == 'vstripes':
        n = 5
        for i in range(1, n, 2):
            ctx.rectangle(x0 + w * i / n, y0, w / n, h); ctx.fill()


def disc(ctx, team, x, y, r, ang=0.0):
    # shadow
    ctx.save(); ctx.translate(x + 6, y + 8); ctx.scale(1, 0.9)
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.clip()
    fill_kit(ctx, team, -r, -r, 2 * r, 2 * r)
    # shine
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, 0, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(0.6, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(g); ctx.paint()
    ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(0.08, 0.08, 0.1); ctx.set_line_width(4); ctx.stroke()


class Video:
    def __init__(self, path):
        self.path = path
        self.surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.ctx = cairo.Context(self.surf)
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                                   '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                                   '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', path],
                                  stdin=subprocess.PIPE)
        self.n = 0

    @property
    def t(self):
        return self.n / FPS

    def emit(self):
        self.surf.flush()
        self.p.stdin.write(bytes(self.surf.get_data()))
        self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()


# ---------------- audio ----------------
def _t(d): return np.arange(int(d * SR)) / SR
_rng = np.random.default_rng(7)
def _noise(n): return _rng.uniform(-1, 1, n)
def _lp(x, k): return np.convolve(x, np.ones(k) / k, mode='same')


def snd_kick():
    t = _t(0.14); f = 160 * np.exp(-t * 25) + 55
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * 0.9 + _noise(len(t)) * np.exp(-t * 90) * 0.25

def snd_wall():
    t = _t(0.08); return np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * 0.25

def snd_clack():
    t = _t(0.18)
    return (np.sin(2 * np.pi * 820 * t) * 0.4 + np.sin(2 * np.pi * 1330 * t) * 0.25 + _noise(len(t)) * 0.5) * np.exp(-t * 35) \
        + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 20) * 0.6

def snd_whistle(d=0.55):
    t = _t(d); env = np.minimum(1, t * 40) * np.minimum(1, (d - t) * 20)
    return np.sin(2 * np.pi * 2900 * t + 4 * np.sin(2 * np.pi * 32 * t)) * env * 0.3

def snd_crowd(d=2.6):
    t = _t(d); env = np.minimum(1, t * 4) * np.exp(-np.maximum(0, t - 0.8) * 1.6)
    return _lp(_noise(len(t)), 9) * env * 1.6

def snd_shatter():
    t = _t(0.9); out = _lp(_noise(len(t)), 2) * np.exp(-t * 6) * 0.8
    for _ in range(14):
        i = int(_rng.uniform(0, 0.5) * SR); s = snd_wall() * _rng.uniform(0.6, 1.6)
        out[i:i + len(s)] += s[:len(out) - i]
    t2 = _t(0.5); out[:len(t2)] += np.sin(2 * np.pi * 60 * t2) * np.exp(-t2 * 8) * 0.9
    return out

SOUNDS = dict(kick=snd_kick, wall=snd_wall, clack=snd_clack, whistle=snd_whistle,
              crowd=snd_crowd, shatter=snd_shatter, long_whistle=lambda: snd_whistle(1.1))


class Audio:
    def __init__(self): self.ev = []
    def add(self, t, kind, vol=1.0): self.ev.append((t, kind, vol))
    def render(self, dur, path):
        out = np.zeros(int(SR * (dur + 2)))
        for t, k, v in self.ev:
            s = SOUNDS[k]() * v; i = int(t * SR)
            if i < len(out): out[i:i + len(s)] += s[:len(out) - i]
        out = np.tanh(out * 0.9)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((out * 32000).astype(np.int16).tobytes())


def mux(video, wav, out):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', wav, '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)


def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def vs_card(ctx, a, b, k, top_line, bottom_line):
    """Intro overlay; k in 0..1 animation progress."""
    ctx.set_source_rgba(0, 0, 0, 0.72); ctx.paint()
    e = ease(k * 2)
    text(ctx, top_line, W / 2, 330, 30, (1, 0.82, 0.1))
    ctx.save(); ctx.translate(-(1 - e) * 500, 0)
    disc(ctx, a, W / 2, 500, 80); text(ctx, TEAMS[a]['name'], W / 2, 625, 58, (1, 1, 1), stroke=((0, 0, 0), 8))
    ctx.restore()
    text(ctx, 'VS', W / 2, 715, 64, (1, 0.82, 0.1), stroke=((0, 0, 0), 8))
    ctx.save(); ctx.translate((1 - e) * 500, 0)
    disc(ctx, b, W / 2, 870, 80); text(ctx, TEAMS[b]['name'], W / 2, 995, 58, (1, 1, 1), stroke=((0, 0, 0), 8))
    ctx.restore()
    if k > 0.35:
        text(ctx, bottom_line, W / 2, 1110, 30, (1, 1, 1))


def outro_card(ctx, winner, score_line, next_line, k):
    ctx.set_source_rgba(0, 0, 0, 0.75); ctx.paint()
    e = ease(k * 2.5)
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(0.5 + 0.5 * e, 0.5 + 0.5 * e)
    disc(ctx, winner, 0, 0, 110); ctx.restore()
    text(ctx, f'¡PASA {TEAMS[winner]["name"]}!', W / 2, 720, 62, (1, 0.82, 0.1), stroke=((0, 0, 0), 8), maxw=660)
    text(ctx, score_line, W / 2, 800, 40, (1, 1, 1))
    if k > 0.3:
        text(ctx, 'PRÓXIMO PARTIDO', W / 2, 950, 26, (0.8, 0.8, 0.8))
        text(ctx, next_line, W / 2, 1000, 36, (1, 1, 1))
        text(ctx, 'Seguí la cuenta para ver quién sale campeón', W / 2, 1110, 24, (1, 0.82, 0.1))


# ---------------- stadium ambience (procedural) ----------------
def _fftconv(x, h):
    n = len(x) + len(h); N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:len(x)]

_IR = None
def reverb(x, wet=0.35, dur=1.2):
    global _IR
    if _IR is None:
        t = _t(dur); _IR = _lp(_rng.uniform(-1, 1, len(t)), 3) * np.exp(-t * 4.5); _IR /= np.sqrt((_IR ** 2).sum())
    return x * (1 - wet) + _fftconv(x, _IR) * wet * 1.4

def voices(d, f0_curve, n=70, bright=0.5, seed=0):
    r = np.random.default_rng(seed); t = _t(d); out = np.zeros(len(t))
    for _ in range(n):
        f = f0_curve(t) * r.uniform(0.75, 1.9) * (1 + 0.012 * np.sin(2 * np.pi * r.uniform(4, 7) * t + r.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6)
        v = np.sin(ph) + bright * 0.5 * np.sin(2 * ph) + bright * 0.3 * np.sin(3 * ph)
        on = r.uniform(0, 0.15)
        out += v * np.clip((t - on) * 8, 0, 1) * r.uniform(0.5, 1)
    return out / n

def crowd_bed(d):
    t = _t(d); n = _lp(_noise(len(t)), 14)
    am = 0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * t) * np.sin(2 * np.pi * 0.05 * t + 1)
    chant = voices(d, lambda t: 190 + 25 * np.sign(np.sin(2 * np.pi * 0.9 * t)), n=40, bright=0.3, seed=3)
    chant *= 0.5 + 0.5 * (np.sin(2 * np.pi * 0.07 * t) > -0.2)
    return reverb(n * am * 1.3 + _lp(chant, 6) * 0.9, 0.5)

def bombos(d, bpm=128):
    out = np.zeros(int(d * SR)); step = 60 / bpm / 2
    pat = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0]
    hit_t = _t(0.4); f = 70 * np.exp(-hit_t * 9) + 48
    hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-hit_t * 9) + _lp(_noise(len(hit_t)), 4) * np.exp(-hit_t * 60) * 0.3
    pl_t = _t(0.25); plato = _noise(len(pl_t)) * np.exp(-pl_t * 14) * 0.18
    i = 0; tt = 0.0
    while tt < d - 0.5:
        k = int(tt * SR)
        if pat[i % len(pat)]: out[k:k + len(hit)] += hit * _rng.uniform(0.8, 1.0)
        if i % 4 == 2: out[k:k + len(plato)] += plato
        i += 1; tt += step * _rng.uniform(0.985, 1.015)
    return reverb(out, 0.4)

def snd_roar():
    d = 4.5; t = _t(d); env = np.minimum(1, t * 6) * np.exp(-np.maximum(0, t - 1.2) * 0.9)
    v = voices(d, lambda t: 260 + 60 * np.minimum(1, t * 3), n=90, bright=0.8, seed=5)
    return reverb((v * 1.4 + _lp(_noise(len(t)), 4) * 0.9) * env, 0.45) * 1.3

def snd_uuh():
    d = 2.2; t = _t(d); env = np.minimum(1, t * 3) * np.exp(-np.maximum(0, t - 0.9) * 3)
    v = voices(d, lambda t: 200 + 90 * np.minimum(1, t / 0.8) - 120 * np.maximum(0, t - 0.8), n=80, bright=0.2, seed=9)
    return reverb(_lp(v, 8) * env * 2.2 + _lp(_noise(len(t)), 10) * env * 0.4, 0.45)

def snd_final():
    out = np.zeros(int(4 * SR))
    for k, (s, d) in enumerate([(0, 0.35), (0.5, 0.35), (1.0, 1.0)]):
        w = snd_whistle(d); i = int(s * SR); out[i:i + len(w)] += w
    a = snd_roar() * 0.7; i = int(1.2 * SR); out[i:i + len(a)] += a[:len(out) - i]
    return out

SOUNDS.update(roar=snd_roar, uuh=snd_uuh, final=snd_final)


class StadiumAudio(Audio):
    def render(self, dur, path):
        n = int(SR * (dur + 2)); out = np.zeros(n)
        out += crowd_bed(dur + 2)[:n] * 0.55 + bombos(dur + 2)[:n] * 0.5
        cache = {}
        for t, k, v in self.ev:
            if k not in cache: cache[k] = SOUNDS[k]()
            s = cache[k] * v; i = int(t * SR)
            if i < n: out[i:i + len(s)] += s[:n - i]
        fade = np.minimum(1, np.arange(n) / (0.4 * SR)); out *= fade
        out = np.tanh(out * 0.85)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((out * 32000).astype(np.int16).tobytes())


def final_card(ctx, a, b, ga, gb, winner, k, goals=None):
    ctx.set_source_rgba(0, 0, 0, 0.7); ctx.paint()
    e = ease(k * 3)
    text(ctx, 'FINAL DEL PARTIDO', W / 2, 470, 34, (0.85, 0.85, 0.85))
    disc(ctx, a, 120, 620, 62); disc(ctx, b, W - 120, 620, 62)
    ctx.save(); ctx.translate(W / 2, 620); ctx.scale(0.6 + 0.4 * e, 0.6 + 0.4 * e)
    text(ctx, f'{ga} - {gb}', 0, 0, 86, stroke=((0, 0, 0), 8)); ctx.restore()
    text(ctx, TEAMS[a]['name'], 120, 725, 28, maxw=220); text(ctx, TEAMS[b]['name'], W - 120, 725, 28, maxw=220)
    msg = '¡EMPATE!' if winner == 'draw' else f'¡GANÓ {TEAMS[winner]["name"]}!'
    text(ctx, msg, W / 2, 850, 58, (1, 0.82, 0.1), stroke=((0, 0, 0), 8), maxw=660)
    for side, team, x, al in ((0, a, 40, 'left'), (1, b, W - 40, 'right')):
        lst = [g for g in (goals or []) if g['team'] == team]
        for i, g in enumerate(lst[:6]):
            yy = 940 + i * 34; bx = x + 9 if al == 'left' else x - 9
            ball_icon(ctx, bx, yy, 9)
            text(ctx, f"{g['s']} {g['min']}'", bx + 18 if al == 'left' else bx - 18, yy, 22, (0.95, 0.95, 0.95), align=al, maxw=290)


def ball_icon(ctx, x, y, r):
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(0.05, 0.05, 0.05); ctx.set_line_width(max(1, r * 0.15)); ctx.stroke()
    ctx.arc(x, y, r * 0.32, 0, 2 * math.pi); ctx.fill()
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2; ctx.arc(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, r * 0.2, 0, 2 * math.pi); ctx.fill()


# ---------------- música de la banda (pack de referencia del usuario) ----------------
import os as _os, hashlib as _hl
MUSIC_FILE = '/mnt/user-data/uploads/Pack_Sonidos_FX_AMBIENTE_HINCHADA_FÚTBOL__1_2_.mp3'
# (inicio, fin) en segundos de temas donde las trompetas van al frente
MUSIC_NORMAL = [(0, 55), (654, 713), (817, 860), (926, 1034), (1306, 1430), (1782, 1927), (1927, 2018), (2176, 2236),
                (2236, 2322), (2536, 2629), (2629, 2715), (2944, 3022), (3147, 3267), (3425, 3502), (3502, 3847)]
MUSIC_EUFORIA = [(522, 654), (817, 860), (2420, 2536), (2715, 2816), (3309, 3425)]

def music_clip(start, dur, path_dir='/home/claude/musiccache'):
    _os.makedirs(path_dir, exist_ok=True)
    out = f'{path_dir}/{start:.1f}_{dur:.1f}.raw'
    if not _os.path.exists(out):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(start), '-t', str(dur), '-i', MUSIC_FILE,
                        '-ac', '1', '-ar', str(SR), '-f', 's16le', out], check=True)
    return np.fromfile(out, dtype=np.int16).astype(np.float64) / 32768

def pick_music(key, dur, euphoric=False):
    lst = MUSIC_EUFORIA if euphoric else MUSIC_NORMAL
    h = int(_hl.md5(str(key).encode()).hexdigest(), 16)
    for k in range(len(lst)):
        a, b = lst[(h + k) % len(lst)]
        if b - a >= dur + 6: return a + 4 + (h % max(1, int(b - a - dur - 6)))
    a, b = lst[h % len(lst)]; return a  # tema más corto: se completa en bucle


class BandAudio(StadiumAudio):
    """Banda real de fondo + tribuna baja; sube en goles."""
    def __init__(self, key, euphoric=False):
        super().__init__(); self.key = key; self.eu = euphoric
    def render(self, dur, path):
        n = int(SR * (dur + 2)); out = np.zeros(n)
        st = pick_music(self.key, dur + 2, self.eu); m = music_clip(st, dur + 2)
        if len(m) < n: m = np.tile(m, n // max(1, len(m)) + 1)
        m = m[:n]; m = m / (np.percentile(np.abs(m), 99) + 1e-9) * 0.6
        gain = np.full(n, 0.75)
        for t, k, v in self.ev:
            if k in ('roar', 'final'):
                i = int(t * SR); L = int(3.5 * SR); env = np.ones(L) * 0.45; env[int(2.5 * SR):] = np.linspace(0.45, 0, L - int(2.5 * SR))
                gain[i:i + L] += env[:max(0, min(L, n - i))]
        out += m * gain
        out += crowd_bed(dur + 2)[:n] * 0.22
        cache = {}
        for t, k, v in self.ev:
            if k not in cache: cache[k] = SOUNDS[k]()
            s = cache[k] * v * (0.55 if k in ('roar', 'uuh', 'final') else 0.8); i = int(t * SR)
            if i < n: out[i:i + len(s)] += s[:n - i]
        fade = np.minimum(1, np.arange(n) / (0.3 * SR)); out *= fade
        out = np.tanh(out * 0.9)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((out * 32000).astype(np.int16).tobytes())


# ---------------- loop de repique del usuario (banda de fondo oficial) ----------------
LOOP_FILE = '/home/claude/assets/repique_loop.raw'

def loop_bed(key, n):
    lp = np.fromfile(LOOP_FILE, dtype=np.int16).astype(np.float64) / 32768
    off = int(_hl.md5(str(key).encode()).hexdigest(), 16) % len(lp)
    reps = (n + off) // len(lp) + 2
    return np.tile(lp, reps)[off:off + n]

def _band_render(self, dur, path):
    n = int(SR * (dur + 2)); out = np.zeros(n)
    m = loop_bed(self.key, n); m = m / (np.percentile(np.abs(m), 99) + 1e-9) * 0.6
    gain = np.full(n, 0.85 if self.eu else 0.75)
    for t, k, v in self.ev:
        if k in ('roar', 'final'):
            i = int(t * SR); L = int(3.5 * SR); env = np.ones(L) * 0.45; env[int(2.5 * SR):] = np.linspace(0.45, 0, L - int(2.5 * SR))
            gain[i:i + L] += env[:max(0, min(L, n - i))]
    out += m * gain + crowd_bed(dur + 2)[:n] * 0.22
    cache = {}
    for t, k, v in self.ev:
        if k not in cache: cache[k] = SOUNDS[k]()
        s = cache[k] * v * (0.55 if k in ('roar', 'uuh', 'final') else 0.8); i = int(t * SR)
        if i < n: out[i:i + len(s)] += s[:n - i]
    out *= np.minimum(1, np.arange(n) / (0.3 * SR)); out = np.tanh(out * 0.9)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32000).astype(np.int16).tobytes())

BandAudio.render = _band_render
