"""Liga aleatoria con planteles reales 2026.
Uso: python3 league.py init | python3 league.py fecha N
Cada fecha: los 10 partidos jugados + cierre (resultados, tabla, goleadores, jugador de la fecha, prode),
repartidos en reels de hasta 178 s.
"""
import sys, json, random, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from common import TEAMS

BASE = '/home/claude/liga'; ST = f'{BASE}/state.json'
os.makedirs(BASE, exist_ok=True)
MASTER_SEED = 2026
MAXREEL = 179.5


def fixture(teams, seed):
    r = random.Random(seed); t = teams[:]; r.shuffle(t); n = len(t); rounds = []
    for k in range(n - 1):
        rnd = [(t[i], t[n - 1 - i]) if (k + i) % 2 == 0 else (t[n - 1 - i], t[i]) for i in range(n // 2)]
        rounds.append(rnd); t = [t[0]] + [t[-1]] + t[1:-1]
    return rounds


def standings(results):
    tb = {k: dict(team=k, pj=0, g=0, e=0, p=0, gf=0, gc=0, pts=0) for k in TEAMS}
    for m in results:
        for X, gf, gc in ((tb[m['a']], m['ga'], m['gb']), (tb[m['b']], m['gb'], m['ga'])):
            X['pj'] += 1; X['gf'] += gf; X['gc'] += gc
            if gf > gc: X['g'] += 1; X['pts'] += 3
            elif gf == gc: X['e'] += 1; X['pts'] += 1
            else: X['p'] += 1
    rows = list(tb.values())
    rows.sort(key=lambda x: (-x['pts'], -(x['gf'] - x['gc']), -x['gf'], TEAMS[x['team']]['rank']))
    return rows


def leaders(results, key):
    c = defaultdict(int); team = {}
    for m in results:
        for g in m['goals']:
            p = g['n'] if key == 'n' else g['a']
            if p: c[p] += 1; team[p] = g['team']
    return [dict(n=p, team=team[p], v=v) for p, v in sorted(c.items(), key=lambda x: (-x[1], x[0]))]


def sim(a, b, seed, header, out='none'):
    o = subprocess.run(['python3', '/home/claude/futbol.py', a, b, str(seed), out, 'x', 'league', header],
                       capture_output=True, text=True, check=True).stdout
    return json.loads([l for l in o.splitlines() if l.startswith('RESULT')][0][7:])


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


if sys.argv[1] == 'init':
    json.dump(dict(fixture=fixture(list(TEAMS), MASTER_SEED), results=[]), open(ST, 'w'), indent=1)
    print('fechas', len(fixture(list(TEAMS), MASTER_SEED))); sys.exit()

st = json.load(open(ST)); N = int(sys.argv[2]); matches = st['fixture'][N - 1]
d = f'{BASE}/f{N}'; os.makedirs(d, exist_ok=True)
seeds = [MASTER_SEED * 1000 + N * 100 + i for i in range(len(matches))]
jobs = [(m[0], m[1], seeds[i], f'FECHA {N} · PARTIDO {i + 1}/{len(matches)}', f'{d}/m{i:02d}.mp4') for i, m in enumerate(matches)]
with ThreadPoolExecutor(2) as ex:
    res = list(ex.map(lambda j: sim(*j[:4], j[4] if not os.path.exists(j[4]) else 'none'), jobs))
for r in res: r['fecha'] = N

prev = standings([r for r in st['results'] if r['fecha'] < N])
st['results'] = [r for r in st['results'] if r['fecha'] != N] + res
json.dump(st, open(ST, 'w'), indent=1)
new = standings(st['results'])

# jugador de la fecha
pts = defaultdict(lambda: [0, 0]); info = {}
for m in res:
    for g in m['goals']:
        pts[(g['n'], g['team'])][0] += 1
        if g['a']: pts[(g['a'], g['team'])][1] += 1
    for g in m['goals']:
        for who in (g['n'], g['a']):
            if who:
                rival = m['b'] if g['team'] == m['a'] else m['a']
                info[(who, g['team'])] = (rival, f"{TEAMS[m['a']]['name']} {m['ga']}-{m['gb']} {TEAMS[m['b']]['name']}")
rng = random.Random(MASTER_SEED + N)
best = max(pts.items(), key=lambda kv: (kv[1][0] * 3 + kv[1][1] * 2, kv[1][0], rng.random()))
(jn, jt), (jg, ja) = best
jdf = dict(n=jn, team=jt, g=jg, a=ja, rival=info[(jn, jt)][0], score=info[(jn, jt)][1])
st.setdefault('jdf', {})[str(N)] = jdf
json.dump(st, open(ST, 'w'), indent=1)

nxt = [dict(a=a, b=b) for a, b in st['fixture'][N]] if N < len(st['fixture']) else None
json.dump(dict(fecha=N, results=res, prev=prev, new=new, total=len(st['fixture']), scorers=leaders(st['results'], 'n'),
               assists=leaders(st['results'], 'a'), jdf=jdf, next=nxt), open(f'{d}/ending.json', 'w'), ensure_ascii=False)
subprocess.run(['python3', '/home/claude/ending.py', f'{d}/ending.json', f'{d}/ending.mp4'], check=True)

# reparto en reels (el cierre va en el último)
segs = [(j[4], dur(j[4])) for j in jobs]; E = dur(f'{d}/ending.mp4'); CONT = 1.5
ds = [x[1] for x in segs]; n = len(ds)
def ok(groups):
    for gi, g in enumerate(groups):
        t = sum(ds[i] for i in g) + (E if gi == len(groups) - 1 else CONT)
        if t > MAXREEL: return None
    return max(sum(ds[i] for i in g) + (E if gi == len(groups) - 1 else CONT) for gi, g in enumerate(groups))
best = None
for k in range(1, 5):
    import itertools
    for cuts in itertools.combinations(range(1, n), k - 1):
        b = (0,) + cuts + (n,); groups = [list(range(b[i], b[i + 1])) for i in range(k)]
        m = ok(groups)
        if m is not None and (best is None or m < best[0]): best = (m, groups)
    if best: break
reels = [[segs[i] for i in g] for g in best[1]]
nre = len(reels); outs = []
st['reel_parts'] = st.get('reel_parts', {}); st['reel_parts'][str(N)] = [[int(os.path.basename(x[0])[1:3]) for x in rl] for rl in reels]
json.dump(st, open(ST, 'w'), indent=1)
for ri, rl in enumerate(reels):
    files = [s[0] for s in rl] + ([f'{d}/ending.mp4'] if ri == nre - 1 else [])
    if ri < nre - 1:
        cf = f'{d}/cont{ri}.mp4'
        subprocess.run(['python3', '/home/claude/cont.py', str(N), str(ri + 2), str(nre), cf], check=True); files.append(cf)
    open(f'{d}/list{ri}.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    out = f'{BASE}/Fecha_{N:02d}_parte_{ri + 1}_de_{nre}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list{ri}.txt', '-c:v', 'libx264',
                    '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', out], check=True)
    outs.append((out, round(dur(out), 1)))
print('OK', outs)
for r in res:
    print(f"  {TEAMS[r['a']]['name']} {r['ga']}-{r['gb']} {TEAMS[r['b']]['name']}  " + ', '.join(f"{g['n']} {g['min']}'" for g in r['goals']))
print('JDF', jdf)
