import sys
from common import *
N, nxt, tot, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
audio = BandAudio(f'cont{N}{nxt}'); vid = Video('/home/claude/_c.mp4'); ctx = vid.ctx
n = int(1.5 * FPS)
for f in range(n):
    k = f / n
    ctx.set_source_rgb(0.04, 0.06, 0.1); ctx.paint()
    text(ctx, f'FECHA {N}', W / 2, 520, 34, (1, 0.82, 0.1))
    ctx.save(); ctx.translate(W / 2, 620); s = 0.7 + 0.3 * ease(k * 3); ctx.scale(s, s)
    text(ctx, f'SIGUE EN LA PARTE {nxt}', 0, 0, 56, stroke=((0, 0, 0), 6), maxw=680); ctx.restore()
    text(ctx, 'con la tabla, goleadores y el prode' if nxt == tot else 'Seguí la cuenta para no perdértela', W / 2, 720, 26, (0.85, 0.85, 0.9))
    vid.emit()
dur = vid.t; vid.close(); audio.render(dur, '/home/claude/_c.wav'); mux('/home/claude/_c.mp4', '/home/claude/_c.wav', OUT)
