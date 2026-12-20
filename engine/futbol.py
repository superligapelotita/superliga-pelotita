import sys, math, random, os
import pymunk
from common import *

A, B = sys.argv[1], sys.argv[2]          # A attacks top goal, B attacks bottom
SEED = int(sys.argv[3]); OUT = sys.argv[4]
NEXT = sys.argv[5] if len(sys.argv) > 5 else 'RACING vs INDEPENDIENTE'
MODE = sys.argv[6] if len(sys.argv) > 6 else 'cup'
HEADER = sys.argv[7] if len(sys.argv) > 7 else 'TORNEO ALEATORIO · OCTAVOS'
LEAGUE = MODE == 'league'
import json as _json
ROSTERS = _json.load(open('/home/claude/liga/rosters.json', encoding='utf-8'))
goals = []
def pick_goal(team, minute):
    g = random.Random(SEED * 7919 + len(goals) * 31 + 7)
    sq = ROSTERS[team]; sc = g.choices(sq, weights=[p['wg'] for p in sq])[0]
    ast = None
    if g.random() < 0.72:
        others = [p for p in sq if p is not sc]; ast = g.choices(others, weights=[p['wa'] for p in others])[0]
    goals.append(dict(team=team, s=sc['s'], n=sc['n'], a=ast['n'] if ast else None, min=minute))
random.seed(SEED)
vr = random.Random(SEED + 999)

FX0, FX1, FY0, FY1 = 40, 680, 250, 1200
GX0, GX1, DEPTH = 200, 520, 44
PR, BR = 38, 18
GOALS_TO_WIN, CAP = 3, 27.0

space = pymunk.Space(); space.damping = 1.0
ALL = pymunk.ShapeFilter.ALL_MASKS()
def seg(a, b, filt=None):
    s = pymunk.Segment(space.static_body, a, b, 4); s.elasticity = 0.9; s.friction = 0.2
    s.collision_type = 9
    if filt: s.filter = filt
    space.add(s)
C = 36
for a, b in [((FX0 + C, FY0), (GX0, FY0)), ((GX1, FY0), (FX1 - C, FY0)), ((FX0 + C, FY1), (GX0, FY1)), ((GX1, FY1), (FX1 - C, FY1)),
             ((FX0, FY0 + C), (FX0, FY1 - C)), ((FX1, FY0 + C), (FX1, FY1 - C)),
             ((FX0, FY0 + C), (FX0 + C, FY0)), ((FX1 - C, FY0), (FX1, FY0 + C)), ((FX0, FY1 - C), (FX0 + C, FY1)), ((FX1 - C, FY1), (FX1, FY1 - C)),
             ((GX0, FY0), (GX0, FY0 - DEPTH)), ((GX0, FY0 - DEPTH), (GX1, FY0 - DEPTH)), ((GX1, FY0 - DEPTH), (GX1, FY0)),
             ((GX0, FY1), (GX0, FY1 + DEPTH)), ((GX0, FY1 + DEPTH), (GX1, FY1 + DEPTH)), ((GX1, FY1 + DEPTH), (GX1, FY1))]:
    seg(a, b)
blk = pymunk.ShapeFilter(categories=4, mask=2)
seg((GX0, FY0), (GX1, FY0), blk); seg((GX0, FY1), (GX1, FY1), blk)

def make(r, m, ct, filt):
    b = pymunk.Body(m, pymunk.moment_for_circle(m, 0, r)); s = pymunk.Circle(b, r)
    s.elasticity = 0.85; s.friction = 0.4; s.collision_type = ct; s.filter = filt
    space.add(b, s); return b
pA = make(PR, 9, 1, pymunk.ShapeFilter(categories=2, mask=ALL))
pB = make(PR, 9, 1, pymunk.ShapeFilter(categories=2, mask=ALL))
ball = make(BR, 1, 2, pymunk.ShapeFilter(categories=8, mask=ALL ^ 4))

FAST = OUT == 'none'
class _V:
    n = 0; ctx = None
    t = property(lambda s: s.n / FPS)
    def emit(s): s.n += 1
    def close(s): pass
audio = BandAudio(f'{A}-{B}-{SEED}'); vid = _V() if FAST else Video(OUT + '.tmp.mp4'); ctx = vid.ctx
events = []
def on_kick(arb, sp, data):
    if arb.is_first_contact and arb.total_impulse.length > 150:
        events.append(('kick', min(1.0, arb.total_impulse.length / 900), arb.contact_point_set.points[0].point_a))
def on_wall(arb, sp, data):
    if arb.is_first_contact and arb.total_impulse.length > 120:
        events.append(('wall', min(1.0, arb.total_impulse.length / 600), None))
space.on_collision(1, 2, post_solve=on_kick)
space.on_collision(2, 9, post_solve=on_wall)

def reset():
    ball.position = (W / 2, (FY0 + FY1) / 2); ball.velocity = (random.uniform(-60, 60), random.uniform(-60, 60))
    pA.position = (W / 2 + random.uniform(-80, 80), FY1 - 190); pB.position = (W / 2 + random.uniform(-80, 80), FY0 + 190)
    for p in (pA, pB): p.velocity = (0, 0); p.angular_velocity = 0
reset()

brain = {id(pA): dict(w=0, sp=470, tgt=(W / 2, FY0)), id(pB): dict(w=0, sp=470, tgt=(W / 2, FY1))}
def steer(p, dt):
    st = brain[id(p)]
    if random.random() < dt * 2.5: st['w'] = random.uniform(-0.45, 0.45)
    st['sp'] = max(430, min(660, st['sp'] + random.uniform(-40, 40)))
    g = pymunk.Vec2d(*st['tgt']); bp = ball.position
    d = (bp - g).normalized(); behind = bp + d * (PR + BR + 12)
    rel = p.position - bp
    if rel.dot(d) > 0: aim = bp - d * 30
    else:
        perp = d.perpendicular(); side = 1 if rel.dot(perp) > 0 else -1
        aim = behind + perp * side * 70
    v = (aim - p.position)
    if v.length < 1: return
    v = v.normalized().rotated(st['w']) * st['sp']
    p.velocity = p.velocity + (v - p.velocity) * 0.07

# ---- static field layer ----
field = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); fc = cairo.Context(field)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.07, 0.1); g.add_color_stop_rgb(1, 0.02, 0.03, 0.05)
fc.set_source(g); fc.paint()
hc1, hc2 = TEAMS[A]['c1'], TEAMS[A]['c2']
def mix(c, k): return tuple(x * k for x in c)
fc.set_source_rgb(*mix(hc1, 0.45)); fc.rectangle(0, 200, W, H - 200); fc.fill()
sr = random.Random(77)
for yy in range(204, H, 9):
    for xx in range(0, W, 9):
        if FX0 - 4 < xx < FX1 + 4 and FY0 - DEPTH - 6 < yy < FY1 + DEPTH + 6: continue
        c = sr.choice([hc1, hc1, hc2, hc2, (1, 1, 1), mix(hc1, 0.6)])
        fc.arc(xx + sr.uniform(-2, 2), yy + sr.uniform(-2, 2), sr.uniform(2.2, 3.6), 0, 2 * math.pi); fc.set_source_rgb(*mix(c, sr.uniform(0.6, 0.95))); fc.fill()
for i in range(10):
    y0 = FY0 + (FY1 - FY0) * i / 10
    fc.set_source_rgb(*(0.13, 0.52, 0.22) if i % 2 else (0.15, 0.58, 0.25)); fc.rectangle(FX0, y0, FX1 - FX0, (FY1 - FY0) / 10 + 1); fc.fill()
fc.set_source_rgba(1, 1, 1, 0.85); fc.set_line_width(4)
fc.rectangle(FX0 + 6, FY0 + 6, FX1 - FX0 - 12, FY1 - FY0 - 12); fc.stroke()
fc.move_to(FX0 + 6, (FY0 + FY1) / 2); fc.line_to(FX1 - 6, (FY0 + FY1) / 2); fc.stroke()
fc.arc(W / 2, (FY0 + FY1) / 2, 90, 0, 2 * math.pi); fc.stroke()
fc.rectangle(W / 2 - 170, FY0 + 6, 340, 150); fc.stroke(); fc.rectangle(W / 2 - 170, FY1 - 156, 340, 150); fc.stroke()
for (y0, h) in [(FY0 - DEPTH, DEPTH), (FY1, DEPTH)]:
    fc.set_source_rgb(0.92, 0.92, 0.95); fc.rectangle(GX0, y0, GX1 - GX0, h); fc.fill()
fc.set_source_rgb(*(hc2 if sum(hc2) > 0.6 else hc1)); fc.set_line_width(10)
fc.move_to(FX0 + C, FY0); fc.line_to(FX1 - C, FY0); fc.line_to(FX1, FY0 + C); fc.line_to(FX1, FY1 - C); fc.line_to(FX1 - C, FY1)
fc.line_to(FX0 + C, FY1); fc.line_to(FX0, FY1 - C); fc.line_to(FX0, FY0 + C); fc.close_path(); fc.stroke()

score = {A: 0, B: 0}; trail = []
parts = []; fx = dict(shake=0.0, zoom=0.0, zc=(W / 2, H / 2), ripple={0: 0.0, 1: 0.0}, uy=0.0, uy_t=0.0)
def spark(p, n, col=(1, 1, 1), sp=350):
    for _ in range(n):
        a = vr.uniform(0, 2 * math.pi); v = vr.uniform(0.3, 1) * sp
        parts.append(dict(k='spark', p=pymunk.Vec2d(*p), v=pymunk.Vec2d(math.cos(a), math.sin(a)) * v, life=vr.uniform(0.2, 0.4), col=col))
def confetti(team, n=170):
    cs = [TEAMS[team]['c1'], TEAMS[team]['c2']]
    for _ in range(n):
        parts.append(dict(k='conf', p=pymunk.Vec2d(vr.uniform(0, W), vr.uniform(-400, 200)), v=pymunk.Vec2d(vr.uniform(-80, 80), vr.uniform(100, 350)),
                          life=vr.uniform(1.6, 2.6), col=vr.choice(cs), rot=vr.uniform(0, 6), w=vr.uniform(-10, 10), sz=vr.uniform(7, 13), ph=vr.uniform(0, 6)))
def step_parts(dt):
    for q in parts:
        q['life'] -= dt
        if q['k'] == 'conf':
            q['v'] = pymunk.Vec2d(q['v'].x * 0.99 + math.sin(q['ph'] + q['life'] * 5) * 12, min(420, q['v'].y + 300 * dt)); q['rot'] += q['w'] * dt
        elif q['k'] == 'flame': q['v'] = q['v'] * 0.92
        else: q['v'] = q['v'] * 0.9
        q['p'] = q['p'] + q['v'] * dt
    parts[:] = [q for q in parts if q['life'] > 0]
def draw_parts(kinds):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for q in parts:
        if q['k'] not in kinds: continue
        x, y = q['p']
        if q['k'] == 'flame':
            f = q['life'] / q['max']; r = q['sz'] * (0.4 + 0.6 * f)
            ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.3 + 0.6 * f, 0.05 * f, 0.75 * f); ctx.fill()
        elif q['k'] == 'spark':
            ctx.move_to(x, y); ctx.line_to(*(q['p'] - q['v'] * 0.04)); ctx.set_source_rgba(*q['col'], min(1, q['life'] * 4)); ctx.set_line_width(3); ctx.stroke()
        elif q['k'] == 'ring':
            f = q['life'] / 0.3; ctx.arc(x, y, BR + 40 * (1 - f), 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.7 * f); ctx.set_line_width(4); ctx.stroke()
        elif q['k'] == 'conf':
            ctx.save(); ctx.translate(x, y); ctx.rotate(q['rot']); ctx.scale(1, abs(math.sin(q['rot'] * 1.3)) + 0.2)
            ctx.rectangle(-q['sz'] / 2, -q['sz'] / 4, q['sz'], q['sz'] / 2); ctx.set_source_rgba(*q['col'], min(1, q['life'])); ctx.fill_preserve()
            ctx.set_source_rgba(0, 0, 0, 0.25 * min(1, q['life'])); ctx.set_line_width(1); ctx.stroke(); ctx.restore()
def draw_net(top):
    y0 = FY0 - DEPTH if top else FY1; amp = fx['ripple'][0 if top else 1]
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.set_line_width(1.5)
    for x in range(GX0, GX1 + 1, 12):
        ctx.move_to(x, y0)
        for yy in range(0, DEPTH + 1, 4):
            ctx.line_to(x + amp * math.sin(yy * 0.3 + x * 0.12 + simt_g[0] * 30), y0 + yy)
    for yy in range(0, DEPTH + 1, 12):
        ctx.move_to(GX0, y0 + yy)
        for x in range(GX0, GX1 + 1, 6):
            ctx.line_to(x, y0 + yy + amp * 0.8 * math.sin(x * 0.08 + simt_g[0] * 30))
    ctx.stroke()
simt_g = [0.0]
def draw(simt, goal_flash=0.0, banner=None):
    if FAST: return
    ctx.save()
    sh = fx['shake']; ctx.translate(vr.uniform(-1, 1) * sh, vr.uniform(-1, 1) * sh)
    z = 1 + fx['zoom']; cx, cy = fx['zc']; ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)
    ctx.set_source_rgb(0.03, 0.04, 0.06); ctx.paint()
    ctx.set_source_surface(field); ctx.paint()
    draw_net(True); draw_net(False)
    draw_parts(('flame',))
    for i, (x, y) in enumerate(trail):
        ctx.arc(x, y, BR * (0.4 + 0.6 * i / max(1, len(trail))), 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.08 + 0.25 * i / max(1, len(trail))); ctx.fill()
    disc(ctx, A, *pA.position, PR, pA.angle); disc(ctx, B, *pB.position, PR, pB.angle)
    x, y = ball.position
    ctx.arc(x + 3, y + 5, BR, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    ctx.arc(x, y, BR, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(0.05, 0.05, 0.05); ctx.set_line_width(2.5); ctx.stroke()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ball.angle)
    for k in range(5):
        a = k * 2 * math.pi / 5; ctx.arc(math.cos(a) * BR * 0.62, math.sin(a) * BR * 0.62, 3.2, 0, 2 * math.pi); ctx.fill()
    ctx.arc(0, 0, 5, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    draw_parts(('spark', 'ring'))
    ctx.restore()
    ctx.set_source_rgb(0.03, 0.04, 0.06); ctx.rectangle(0, 0, W, 205); ctx.fill()
    if fx['uy_t'] > 0:
        k = 1 - fx['uy_t'] / 0.9; ctx.save(); ctx.translate(W / 2, fx['uy']); s2 = 0.6 + 0.4 * ease(k * 4); ctx.scale(s2, s2)
        text(ctx, '¡UUYYY!', 0, 0, 64, (1, 1, 1), stroke=((0, 0, 0), 8)); ctx.restore()
    # header
    text(ctx, HEADER, W / 2, 38, 22, (1, 0.82, 0.1))
    disc(ctx, A, 70, 120, 34); disc(ctx, B, W - 70, 120, 34)
    text(ctx, TEAMS[A]['name'], 114, 115, 34, align='left', maxw=170); text(ctx, TEAMS[B]['name'], W - 114, 115, 34, align='right', maxw=170)
    if LEAGUE:
        text(ctx, 'LOCAL', 114, 150, 16, (0.75, 0.75, 0.8), align='left'); text(ctx, 'VISITANTE', W - 114, 150, 16, (0.75, 0.75, 0.8), align='right')
    ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.rectangle(W / 2 - 75, 85, 150, 72); ctx.fill()
    text(ctx, f'{score[A]} - {score[B]}', W / 2, 121, 48)
    mm = int(simt * 90 / CAP)
    text(ctx, f"{min(mm, 90)}'" if (simt <= CAP or LEAGUE) else "GOL DE ORO", W / 2, 190, 22, (0.85, 0.85, 0.85))
    ctx.set_source_rgba(0, 0, 0, 0.55); ctx.rectangle(0, 1248, W, 32); ctx.fill()
    text(ctx, '¿QUIÉN GANA? COMENTÁ' if LEAGUE else '¿QUIÉN PASA? COMENTÁ', W / 2, 1264, 24, (1, 1, 1))
    if goal_flash > 0:
        ctx.set_source_rgba(1, 1, 1, goal_flash * 0.6); ctx.paint()
    draw_parts(('conf',))
    if banner:
        team, k = banner; e = ease(k * 4)
        ctx.set_source_rgba(0, 0, 0, 0.6); ctx.rectangle(0, 590, W, 300); ctx.fill()
        ctx.set_source_rgb(*TEAMS[team]['c1']); ctx.rectangle(0, 590, W, 6); ctx.fill(); ctx.rectangle(0, 884, W, 6); ctx.fill()
        ctx.save(); ctx.translate(W / 2, 665); ctx.scale(0.4 + 0.6 * e, 0.4 + 0.6 * e)
        text(ctx, '¡GOOOL!', 0, 0, 96, (1, 0.82, 0.1), stroke=((0, 0, 0), 10)); ctx.restore()
        text(ctx, f'DE {TEAMS[team]["name"]}', W / 2, 745, 40, (1, 1, 1), stroke=((0, 0, 0), 6), maxw=660)
        if goals and k > 0.15:
            gg = goals[-1]; line = f"{gg['n']} {gg['min']}'"
            text(ctx, line, W / 2 + 20, 805, 38, (1, 1, 1), maxw=560); ball_icon(ctx, W / 2 - 20 - min(560, len(line) * 21) / 2 - 10, 805, 15)
            if gg['a']: text(ctx, f"Asistencia: {gg['a']}", W / 2, 852, 26, (0.85, 0.85, 0.9), maxw=640)

# ---- intro ----
NI = int((1.0 if LEAGUE else 1.8) * FPS)
for i in range(NI):
    draw(0); FAST or vs_card(ctx, A, B, i / NI, HEADER if LEAGUE else 'FÚTBOL DE PELOTITAS · 100% ALEATORIO', 'Comentá quién gana' if LEAGUE else 'Comentá quién pasa antes del final'); vid.emit()
audio.add(vid.t, 'whistle')

SUB = 5; dt = 1 / 120; simt = 0.0; hist = []; cool = [0.0]
winner = None
while winner is None:
    for _ in range(SUB):
        steer(pA, dt); steer(pB, dt)
        v = ball.velocity
        if v.length > 1300: ball.velocity = v.normalized() * 1300
        ball.velocity = ball.velocity * 0.9997
        space.step(dt); simt += dt
        hist.append(ball.position); hist[:] = hist[-int(0.8 / dt):]
        if len(hist) > 0.7 / dt and (hist[0] - hist[-1]).length < 60:
            ang = random.uniform(0, 2 * math.pi)
            ball.velocity = pymunk.Vec2d(math.cos(ang), math.sin(ang)) * 800
            for p in (pA, pB): p.velocity = (p.position - ball.position).normalized() * 300
            hist.clear()
    for k, vol, pos in events:
        audio.add(vid.t, k, vol)
        if k == 'kick' and pos is not None:
            parts.append(dict(k='ring', p=pymunk.Vec2d(*pos), v=pymunk.Vec2d(0, 0), life=0.3)); spark(pos, int(4 + 8 * vol))
            if vol > 0.7: fx['shake'] = max(fx['shake'], 5)
    events.clear()
    simt_g[0] = simt
    spd = ball.velocity.length
    if spd > 700:
        for _ in range(3 if spd > 950 else 2):
            parts.append(dict(k='flame', p=ball.position + (vr.uniform(-6, 6), vr.uniform(-6, 6)), v=-ball.velocity.normalized() * vr.uniform(40, 120),
                              life=0.35, max=0.35, sz=BR * vr.uniform(0.8, 1.2)))
    step_parts(1 / FPS); fx['shake'] *= 0.85; fx['zoom'] *= 0.9
    for i in (0, 1): fx['ripple'][i] *= 0.9
    fx['uy_t'] = max(0, fx['uy_t'] - 1 / FPS); cool[0] -= 1 / FPS
    bx, by = ball.position
    near_line = by < FY0 + 30 or by > FY1 - 30
    near_post = (GX0 - 85 < bx < GX0 - BR) or (GX1 + BR < bx < GX1 + 85)
    if near_line and near_post and spd > 450 and cool[0] <= 0:
        audio.add(vid.t, 'uuh'); fx['uy_t'] = 0.9; fx['uy'] = 330 if by < 700 else 1080; cool[0] = 3.0
        fx['shake'] = max(fx['shake'], 4); spark(ball.position, 10)
    trail.append(tuple(ball.position)); trail[:] = trail[-9:]
    scorer = A if ball.position.y < FY0 - BR else B if ball.position.y > FY1 + BR else None
    if scorer:
        score[scorer] += 1
        pick_goal(scorer, max(1, min(90, int(simt * 90 / CAP))))
        audio.add(vid.t, 'whistle'); audio.add(vid.t, 'roar')
        fx['uy_t'] = 0; confetti(scorer); fx['shake'] = 18; fx['zoom'] = 0.08; fx['zc'] = tuple(ball.position)
        fx['ripple'][0 if scorer == A else 1] = 9; spark(ball.position, 30, (1, 0.9, 0.4), 600)
        n = int((1.6 if LEAGUE else 1.9) * FPS)
        for i in range(n):
            step_parts(1 / FPS); fx['shake'] *= 0.88; fx['zoom'] *= 0.93
            for j in (0, 1): fx['ripple'][j] *= 0.94
            simt_g[0] += 1 / FPS
            draw(simt, goal_flash=max(0, 1 - i / 6), banner=(scorer, i / n)); vid.emit()
        parts.clear()
        trail.clear()
        if not LEAGUE and (score[scorer] >= GOALS_TO_WIN or (simt > CAP and score[A] != score[B])): winner = scorer; confetti(scorer, 220); break
        reset(); audio.add(vid.t, 'whistle', 0.6)
        continue
    if LEAGUE and simt > CAP:
        winner = A if score[A] > score[B] else B if score[B] > score[A] else 'draw'
        if winner != 'draw': confetti(winner, 220)
        break
    if simt > CAP and score[A] != score[B]:
        winner = A if score[A] > score[B] else B; break
    if simt > CAP + 15:
        winner = random.choice([A, B]); break
    draw(simt); vid.emit()

audio.add(vid.t, 'final')
n = int((1.6 if LEAGUE else 2.6) * FPS)
for i in range(n):
    step_parts(1 / FPS); draw(min(simt, CAP))
    if not FAST:
        if LEAGUE: final_card(ctx, A, B, score[A], score[B], winner, i / n, goals)
        else: outro_card(ctx, winner, f'{TEAMS[A]["name"]} {score[A]} - {score[B]} {TEAMS[B]["name"]}', NEXT, i / n)
    vid.emit()
dur = vid.t; vid.close()
import json
if FAST: print('RESULT', json.dumps(dict(a=A, b=B, ga=score[A], gb=score[B], seed=SEED, dur=round(dur, 1), goals=goals))); sys.exit()
audio.render(dur, OUT + '.tmp.wav'); mux(OUT + '.tmp.mp4', OUT + '.tmp.wav', OUT); os.remove(OUT + '.tmp.mp4'); os.remove(OUT + '.tmp.wav')
print('RESULT', json.dumps(dict(a=A, b=B, ga=score[A], gb=score[B], seed=SEED, dur=round(dur, 1), goals=goals)))
print('seed', SEED, 'score', score, 'dur', round(dur, 1), 'simt', round(simt, 1))
