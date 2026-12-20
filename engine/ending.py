"""Cierre de fecha: resultados, tabla, goleadores/asistencias, jugador de la fecha, prode próxima fecha."""
import sys, json, math
from common import *

D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
N = D['fecha']; res = D['results']; prev = D['prev']; new = D['new']
prank = {r['team']: i for i, r in enumerate(prev)} if any(r['pj'] for r in prev) else None
audio = BandAudio(f'end{N}', euphoric=True); vid = Video('/home/claude/_e.mp4'); ctx = vid.ctx
GOLD = (1, 0.82, 0.1)


def bg():
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.06, 0.09, 0.14); g.add_color_stop_rgb(1, 0.02, 0.03, 0.05)
    ctx.set_source(g); ctx.paint()


def title(top, big):
    text(ctx, top, W / 2, 120, 28, GOLD); text(ctx, big, W / 2, 172, 46, maxw=680)


def tick(t, ti):
    if abs(t - ti) < 0.5 / FPS: audio.add(vid.t, 'kick', 0.5)


def score_row(m, y, e, h=88):
    ctx.save(); ctx.translate((1 - e) * W, 0)
    ctx.set_source_rgba(1, 1, 1, 0.06); ctx.rectangle(30, y - h / 2, W - 60, h - 6); ctx.fill()
    disc(ctx, m['a'], 72, y - 3, 24); disc(ctx, m['b'], W - 72, y - 3, 24)
    text(ctx, TEAMS[m['a']]['name'], 106, y - 3, 25, align='left', maxw=178)
    text(ctx, TEAMS[m['b']]['name'], W - 106, y - 3, 25, align='right', maxw=178)
    if 'ga' in m:
        ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.rectangle(W / 2 - 58, y - 30, 116, 54); ctx.fill()
        text(ctx, f"{m['ga']} - {m['gb']}", W / 2, y - 3, 34, GOLD if m['ga'] != m['gb'] else (1, 1, 1))
    else:
        text(ctx, '¿ - ?', W / 2, y - 3, 34, (0.7, 0.7, 0.75))
    ctx.restore()


# 1) resultados
n = int(3.6 * FPS)
for f in range(n):
    t = f / FPS; bg(); title(f'FECHA {N}', 'RESULTADOS')
    for i, m in enumerate(res):
        ti = 0.2 + i * 0.18
        if t < ti: continue
        tick(t, ti); score_row(m, 270 + i * 96, ease((t - ti) * 4))
    vid.emit()

# 2) tabla
n = int(6.0 * FPS); RH = 46; Y0 = 265
for f in range(n):
    t = f / FPS; bg()
    text(ctx, f'TABLA · FECHA {N} DE {D["total"]}', W / 2, 130, 40)
    text(ctx, 'LOS 8 MEJORES VAN A LA COPA', W / 2, 180, 24, GOLD)
    for x, s in ((330, 'PJ'), (390, 'G'), (440, 'E'), (490, 'P'), (560, 'DG'), (650, 'PTS')):
        text(ctx, s, x, Y0 - 34, 20, (0.7, 0.7, 0.75))
    k = ease((t - 0.4) / 1.0) if prank else 1.0
    for i, r in enumerate(new):
        j = prank[r['team']] if prank else i
        y = Y0 + (j + (i - j) * k) * RH + RH / 2
        a = 1 if prank else ease((t - 0.04 * i) * 3)
        ctx.save(); ctx.translate((1 - a) * -W, 0)
        if i < 8:
            ctx.set_source_rgba(1, 0.82, 0.1, 0.10); ctx.rectangle(20, y - RH / 2 + 2, W - 40, RH - 4); ctx.fill()
            ctx.set_source_rgb(*GOLD); ctx.rectangle(20, y - RH / 2 + 2, 6, RH - 4); ctx.fill()
        elif i % 2:
            ctx.set_source_rgba(1, 1, 1, 0.04); ctx.rectangle(20, y - RH / 2 + 2, W - 40, RH - 4); ctx.fill()
        text(ctx, str(i + 1), 52, y, 22)
        disc(ctx, r['team'], 92, y, 15)
        text(ctx, TEAMS[r['team']]['name'], 118, y, 22, align='left', maxw=165)
        dg = r['gf'] - r['gc']
        for x, v in ((330, r['pj']), (390, r['g']), (440, r['e']), (490, r['p']), (560, f'{dg:+d}' if dg else '0')):
            text(ctx, str(v), x, y, 22, (0.9, 0.9, 0.9), bold=False)
        text(ctx, str(r['pts']), 650, y, 26, GOLD if i == 0 else (1, 1, 1))
        if prank and t > 1.4 and prank[r['team']] != i:
            up = prank[r['team']] > i
            # triangle arrow
            ctx.new_path(); cx, cy = 297, y
            if up: ctx.move_to(cx - 6, cy + 5); ctx.line_to(cx + 6, cy + 5); ctx.line_to(cx, cy - 6)
            else: ctx.move_to(cx - 6, cy - 5); ctx.line_to(cx + 6, cy - 5); ctx.line_to(cx, cy + 6)
            ctx.close_path(); ctx.set_source_rgb(*((0.3, 0.9, 0.4) if up else (0.95, 0.3, 0.3))); ctx.fill()
        ctx.restore()
    ctx.set_source_rgba(1, 0.82, 0.1, 0.6); ctx.set_line_width(2); ctx.set_dash([8, 6])
    ctx.move_to(20, Y0 + 8 * RH); ctx.line_to(W - 20, Y0 + 8 * RH); ctx.stroke(); ctx.set_dash([])
    text(ctx, 'Campeón de liga vs campeón de copa en la SUPERFINAL', W / 2, 1225, 20, (0.8, 0.8, 0.85), maxw=680)
    vid.emit()


# 3) goleadores + asistencias
def leader_rows(lst, y0, t, t0, label_fn):
    for i, (pl, team, v) in enumerate(lst):
        ti = t0 + i * 0.1
        if t < ti: continue
        e = ease((t - ti) * 4); y = y0 + i * 50
        ctx.save(); ctx.translate((1 - e) * W, 0)
        if i % 2 == 0: ctx.set_source_rgba(1, 1, 1, 0.05); ctx.rectangle(30, y - 23, W - 60, 46); ctx.fill()
        text(ctx, str(i + 1), 60, y, 22, (0.8, 0.8, 0.85))
        disc(ctx, team, 100, y, 15)
        text(ctx, pl, 128, y, 24, align='left', maxw=380)
        text(ctx, TEAMS[team]['name'], 530, y, 18, (0.7, 0.7, 0.75), align='right', maxw=150)
        text(ctx, label_fn(v), 655, y, 26, GOLD)
        ctx.restore()

n = int(5.0 * FPS)
for f in range(n):
    t = f / FPS; bg(); title(f'DESPUÉS DE LA FECHA {N}', 'GOLEADORES')
    leader_rows([(g['n'], g['team'], g['v']) for g in D['scorers'][:10]], 260, t, 0.2, str)
    text(ctx, 'ASISTENCIAS', W / 2, 805, 40)
    leader_rows([(g['n'], g['team'], g['v']) for g in D['assists'][:6]], 870, t, 1.0, str)
    vid.emit()

# 4) jugador de la fecha
J = D['jdf']; n = int(3.2 * FPS)
for f in range(n):
    t = f / FPS; bg(); title(f'FECHA {N}', 'JUGADOR DE LA FECHA')
    e = ease(t * 2)
    ctx.save(); ctx.translate(W / 2, 470); ctx.scale(0.4 + 0.6 * e, 0.4 + 0.6 * e)
    for r in range(3):
        ctx.arc(0, 0, 150 + r * 22, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.82, 0.1, 0.25 - r * 0.07); ctx.set_line_width(6); ctx.stroke()
    disc(ctx, J['team'], 0, 0, 130); ctx.restore()
    if t > 0.4:
        text(ctx, J['n'].upper(), W / 2, 710, 60, GOLD, stroke=((0, 0, 0), 8), maxw=660)
        text(ctx, TEAMS[J['team']]['name'], W / 2, 780, 34)
        parts = []
        if J['g']: parts.append(f"{J['g']} gol" + ('es' if J['g'] > 1 else ''))
        if J['a']: parts.append(f"{J['a']} asistencia" + ('s' if J['a'] > 1 else ''))
        text(ctx, ' · '.join(parts), W / 2, 850, 34, (0.9, 0.9, 0.95))
        text(ctx, J['score'], W / 2, 905, 26, (0.7, 0.7, 0.75), maxw=660)
    vid.emit()

# 5) prode próxima fecha
if D.get('next'):
    n = int(4.6 * FPS)
    for f in range(n):
        t = f / FPS; bg(); title('PRODE', f'FECHA {N + 1}: ¿CÓMO SALEN?')
        for i, m in enumerate(D['next']):
            ti = 0.2 + i * 0.12
            if t < ti: continue
            score_row(m, 270 + i * 92, ease((t - ti) * 4), 84)
        if t > 1.2:
            text(ctx, 'Comentá tus 10 resultados', W / 2, 1210, 34, GOLD)
            text(ctx, 'El que más acierte aparece en el próximo video', W / 2, 1255, 22, (0.85, 0.85, 0.9), maxw=680)
        vid.emit()

audio.add(vid.t - 3.0, 'final', 0.6)
dur = vid.t; vid.close()
audio.render(dur, '/home/claude/_e.wav'); mux('/home/claude/_e.mp4', '/home/claude/_e.wav', OUT)
print('ending', round(dur, 1))
