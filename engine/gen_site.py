"""Genera la web estática de Superliga Pelotita desde liga/state.json.
Salida: /home/claude/site/  (index, fechas, goleadores, equipos/*, partidos/*, prode)
"""
import json, os, shutil, html
from collections import defaultdict
from common import TEAMS

BASE = '/home/claude/liga'; OUT = os.environ.get('SITE_OUT', '/home/claude/site')
st = json.load(open(f'{BASE}/state.json'))
reels = json.load(open(f'{BASE}/reels.json')) if os.path.exists(f'{BASE}/reels.json') else {}
prode = json.load(open(f'{BASE}/prode_ranking.json')) if os.path.exists(f'{BASE}/prode_ranking.json') else []
fix = st['fixture']; pub = st.get('published', {}); parts = st.get('reel_parts', {})
def _visible(m):
    n = str(m['fecha']); k = int(pub.get(n, 0)); idx = fix[m['fecha'] - 1].index([m['a'], m['b']]) if [m['a'], m['b']] in fix[m['fecha'] - 1] else -1
    return any(idx in p for p in parts.get(n, [])[:k])
res = [m for m in st['results'] if _visible(m)]
complete = {n for n in pub if parts.get(n) and int(pub[n]) >= len(parts[n])}
jdf = {n: v for n, v in st.get('jdf', {}).items() if n in complete}
played = sorted({r['fecha'] for r in res}); last = max(played) if played else 0
next_prode = max([int(n) for n in pub if int(pub[n]) > 0], default=0)  # fecha en juego o última empezada
E = html.escape
NAME = 'Superliga Pelotita'; HANDLE = '@superligapelotita'


def rgb(c): return 'rgb(%d,%d,%d)' % tuple(int(x * 255) for x in c)


def badge(k, size=22):
    t = TEAMS[k]; c1, c2 = rgb(t['c1']), rgb(t['c2']); kit = t['kit']
    bg = {
        'band': f'linear-gradient({c1} 0 36%,{c2} 36% 64%,{c1} 64%)',
        'sash': f'linear-gradient(45deg,{c1} 0 38%,{c2} 38% 62%,{c1} 62%)',
        'vstripes': f'repeating-linear-gradient(90deg,{c1} 0 20%,{c2} 20% 40%)',
        'half': f'linear-gradient(90deg,{c1} 0 50%,{c2} 50%)',
        'vee': f'linear-gradient(160deg,{c1} 0 45%,{c2} 45% 60%,{c1} 60%)',
        'ring': f'radial-gradient({c1} 0 42%,{c2} 42% 62%,{c1} 62%)',
        'solid': c1}[kit]
    return f'<span class="b" style="width:{size}px;height:{size}px;background:{bg}"></span>'


def standings(results):
    tb = {k: dict(team=k, pj=0, g=0, e=0, p=0, gf=0, gc=0, pts=0, form=[]) for k in TEAMS}
    for m in sorted(results, key=lambda m: m['fecha']):
        for X, gf, gc in ((tb[m['a']], m['ga'], m['gb']), (tb[m['b']], m['gb'], m['ga'])):
            X['pj'] += 1; X['gf'] += gf; X['gc'] += gc
            r = 'G' if gf > gc else 'E' if gf == gc else 'P'
            X['g' if r == 'G' else 'e' if r == 'E' else 'p'] += 1; X['pts'] += {'G': 3, 'E': 1, 'P': 0}[r]; X['form'].append(r)
    rows = list(tb.values())
    rows.sort(key=lambda x: (-x['pts'], -(x['gf'] - x['gc']), -x['gf'], TEAMS[x['team']]['rank']))
    return rows


def leaders(key):
    c = defaultdict(int); team = {}
    for m in res:
        for g in m['goals']:
            p = g['n'] if key == 'n' else g['a']
            if p: c[p] += 1; team[p] = g['team']
    return sorted([(p, team[p], v) for p, v in c.items()], key=lambda x: (-x[2], x[0]))


def mid(m): return f"f{m['fecha']}-{m['a']}-{m['b']}"


CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:linear-gradient(#0f1724,#05080d) fixed;color:#eef1f6}
a{color:inherit}header{position:sticky;top:0;background:#070b12ee;backdrop-filter:blur(6px);border-bottom:2px solid #ffd11a;z-index:5}
.top{max-width:880px;margin:auto;padding:12px 16px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.logo{font-weight:900;letter-spacing:.5px;color:#ffd11a;text-decoration:none;font-size:20px;margin-right:auto}
nav a{text-decoration:none;font-weight:700;font-size:14px;padding:6px 10px;border-radius:8px;color:#cfd6e3}nav a.on,nav a:hover{background:#ffd11a;color:#111}
main{max-width:880px;margin:auto;padding:16px}h1{font-size:26px;margin:8px 0 4px}h2{font-size:19px;margin:26px 0 10px;color:#ffd11a}
.sub{color:#9aa6b8;font-size:14px;margin-bottom:14px}.card{background:#ffffff0d;border:1px solid #ffffff14;border-radius:14px;padding:12px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font-size:14px}th{color:#9aa6b8;font-weight:600;text-align:center;padding:6px 4px;font-size:12px}
td{padding:8px 4px;text-align:center;border-top:1px solid #ffffff10}td.t{text-align:left}tr.copa td:first-child{box-shadow:inset 4px 0 #ffd11a}
tr.copa{background:#ffd11a12}.pts{font-weight:900;font-size:16px}.b{display:inline-block;border-radius:50%;border:2px solid #111;vertical-align:middle;margin-right:8px;flex:none}
.tm{display:flex;align-items:center;text-decoration:none;font-weight:700}.form span{display:inline-block;width:18px;height:18px;border-radius:4px;font-size:11px;line-height:18px;margin:0 1px;font-weight:800;color:#111}
.G{background:#3ad16b}.E{background:#c8cdd6}.P{background:#ef5350}
.match{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px;padding:10px 4px;border-top:1px solid #ffffff10;text-decoration:none}
.match:first-child{border-top:0}.match .r{justify-content:flex-end}.score{background:#0b0f16;border-radius:8px;padding:4px 12px;font-weight:900;font-size:18px;min-width:70px;text-align:center}
.goals{grid-column:1/4;font-size:12px;color:#9aa6b8;display:flex;justify-content:space-between;gap:10px}.goals div:last-child{text-align:right}
.hero{display:flex;gap:14px;align-items:center}.big{font-size:22px;font-weight:900;color:#ffd11a}.muted{color:#9aa6b8;font-size:13px}
.btn{display:inline-block;background:#ffd11a;color:#111;font-weight:800;text-decoration:none;padding:10px 14px;border-radius:10px;border:0;font-size:15px;cursor:pointer}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}.stat{text-align:center}.stat b{display:block;font-size:24px;color:#ffd11a}
input{background:#0b0f16;border:1px solid #ffffff30;color:#fff;border-radius:8px;padding:8px;font-size:16px}.pr input[type=number]{width:52px;text-align:center}
footer{text-align:center;color:#6f7c90;font-size:12px;padding:30px 10px}.scroll{overflow-x:auto}
@media(max-width:560px){.hide-s{display:none}td,th{padding:7px 2px}}
"""


def page(path, title, active, body):
    depth = path.count('/')
    up = '../' * depth
    links = [('index.html', 'Tabla', 'tabla'), ('fechas.html', 'Fechas', 'fechas'), ('goleadores.html', 'Goleadores', 'goleadores'),
             ('equipos.html', 'Equipos', 'equipos'), ('prode.html', 'Prode', 'prode')]
    nav = ''.join(f'<a href="{up}{h}" class="{"on" if a == active else ""}">{t}</a>' for h, t, a in links)
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · {NAME}</title><meta name="claude:search" content="Sitio de una liga de fútbol argentino simulada: tabla de posiciones, fechas con resultados y goles, goleadores, asistidores, equipos y prode. Fondo oscuro con detalles dorados y escudos con los colores de cada club."><meta name="description" content="Liga aleatoria del fútbol argentino: tabla, goleadores y prode. {HANDLE}">
<link rel="stylesheet" href="{up}style.css"></head><body><header><div class="top"><a class="logo" href="{up}index.html">⚽ {NAME.upper()}</a><nav>{nav}</nav></div></header>
<main>{body}</main><footer>{NAME} · {HANDLE} · Resultados 100% aleatorios simulados con física. Planteles reales 2026.</footer></body></html>"""
    os.makedirs(os.path.dirname(f'{OUT}/{path}') or OUT, exist_ok=True)
    open(f'{OUT}/{path}', 'w', encoding='utf-8').write(doc)


def tm(k, up='', size=22, link=True):
    inner = f'{badge(k, size)}<span>{E(TEAMS[k]["name"])}</span>'
    return f'<a class="tm" href="{up}equipos/{k}.html">{inner}</a>' if link else f'<span class="tm">{inner}</span>'


def match_row(m, up=''):
    ga = [g for g in m['goals'] if g['team'] == m['a']]; gb = [g for g in m['goals'] if g['team'] == m['b']]
    f = lambda L: '<br>'.join(f"⚽ {E(g['n'])} {g['min']}'" for g in L)
    return (f'<a class="match" href="{up}partidos/{mid(m)}.html"><span class="tm">{badge(m["a"])}<span>{E(TEAMS[m["a"]]["name"])}</span></span>'
            f'<span class="score">{m["ga"]} - {m["gb"]}</span><span class="tm r"><span>{E(TEAMS[m["b"]]["name"])}</span>{badge(m["b"])}</span>'
            f'<span class="goals"><div>{f(ga)}</div><div>{f(gb)}</div></span></a>')


if os.path.exists(OUT): shutil.rmtree(OUT)
# archivos fijos (logo, banner, .nojekyll): viven en site_static/ y se copian tal cual
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site_static')
if os.path.isdir(STATIC): shutil.copytree(STATIC, OUT)
else: os.makedirs(OUT)
open(f'{OUT}/style.css', 'w').write(CSS)
tab = standings(res)

# ---- index: tabla ----
rows = ''
for i, r in enumerate(tab):
    dg = r['gf'] - r['gc']
    form = ''.join(f'<span class="{x}">{x}</span>' for x in r['form'][-5:])
    rows += (f'<tr class="{"copa" if i < 8 else ""}"><td>{i + 1}</td><td class="t">{tm(r["team"])}</td><td>{r["pj"]}</td>'
             f'<td class="hide-s">{r["g"]}</td><td class="hide-s">{r["e"]}</td><td class="hide-s">{r["p"]}</td><td>{dg:+d}</td>'
             f'<td class="form hide-s">{form}</td><td class="pts">{r["pts"]}</td></tr>')
leader = tab[0]
inprog = last and str(last) not in complete
estado = 'Antes de arrancar la liga' if not last else (f'Fecha {last} en juego' if inprog else f'Después de la fecha {last} de {len(fix)}')
j = jdf.get(str(last))
body = f"""<h1>Tabla de posiciones</h1><div class="sub">{estado} · Los 8 primeros (en dorado) juegan la Copa. El campeón de la liga juega la Superfinal contra el campeón de la Copa.</div>
<div class="card scroll"><table><tr><th>#</th><th style="text-align:left">Equipo</th><th>PJ</th><th class="hide-s">G</th><th class="hide-s">E</th><th class="hide-s">P</th><th>DG</th><th class="hide-s">Últimos</th><th>PTS</th></tr>{rows}</table></div>"""
sc = leaders('n')
if sc:
    body += f'<h2>Goleador</h2><div class="card hero">{badge(sc[0][1], 44)}<div><div class="big">{E(sc[0][0])}</div><div class="muted">{E(TEAMS[sc[0][1]]["name"])} · {sc[0][2]} goles</div></div></div>'
if j:
    body += f'<h2>Jugador de la fecha {last}</h2><div class="card hero">{badge(j["team"], 44)}<div><div class="big">{E(j["n"])}</div><div class="muted">{E(TEAMS[j["team"]]["name"])} · {j["g"]} gol(es), {j["a"]} asistencia(s) · {E(j["score"])}</div></div></div>'
if last:
    body += f'<h2>{"Fecha " + str(last) + " (en juego)" if inprog else "Última fecha"}</h2><div class="card">' + ''.join(match_row(m) for m in res if m['fecha'] == last) + '</div>'
nf_show = last if inprog else last + 1
if nf_show <= len(fix):
    shown = {(m['a'], m['b']) for m in res}
    pend = [(a, b) for a, b in fix[nf_show - 1] if (a, b) not in shown]
    if pend:
        body += f'<h2>{"Faltan jugarse" if inprog else "Próxima: fecha " + str(nf_show)}</h2><div class="card">' + ''.join(
            f'<div class="match"><span class="tm">{badge(a)}<span>{E(TEAMS[a]["name"])}</span></span><span class="score">vs</span><span class="tm r"><span>{E(TEAMS[b]["name"])}</span>{badge(b)}</span></div>' for a, b in pend) + '</div>'
body += '<p><a class="btn" href="prode.html">Jugá el prode de la próxima fecha →</a></p>'
page('index.html', 'Tabla', 'tabla', body)

# ---- fechas ----
body = '<h1>Fechas</h1><div class="sub">Todos los resultados, con goles y el video de cada fecha.</div>'
for n in sorted(played, reverse=True):
    lnk = reels.get(str(n), [])
    vids = ' '.join(f'<a class="btn" style="padding:6px 10px;font-size:13px" href="{E(u)}" target="_blank">Ver parte {i + 1}</a>' for i, u in enumerate(lnk))
    jj = jdf.get(str(n))
    jtxt = f'<div class="muted" style="margin:6px 0">⭐ Jugador de la fecha: <b>{E(jj["n"])}</b> ({E(TEAMS[jj["team"]]["name"])})</div>' if jj else ''
    body += f'<h2>Fecha {n}</h2>{jtxt}<div class="card">' + ''.join(match_row(m) for m in res if m['fecha'] == n) + f'</div><div>{vids}</div>'
if last < len(fix) and not (last and str(last) not in complete):
    body += f'<h2>Próxima: fecha {last + 1}</h2><div class="card">' + ''.join(
        f'<div class="match"><span class="tm">{badge(a)}<span>{E(TEAMS[a]["name"])}</span></span><span class="score">vs</span><span class="tm r"><span>{E(TEAMS[b]["name"])}</span>{badge(b)}</span></div>'
        for a, b in fix[last]) + '</div>'
page('fechas.html', 'Fechas', 'fechas', body)

# ---- goleadores ----
def ltable(L, label):
    r = ''.join(f'<tr><td>{i + 1}</td><td class="t"><b>{E(p)}</b></td><td class="t">{tm(t, size=18)}</td><td class="pts">{v}</td></tr>' for i, (p, t, v) in enumerate(L[:25]))
    return f'<div class="card scroll"><table><tr><th>#</th><th style="text-align:left">Jugador</th><th style="text-align:left">Equipo</th><th>{label}</th></tr>{r}</table></div>'
body = '<h1>Goleadores y asistidores</h1><div class="sub">Planteles reales 2026, goles simulados.</div><h2>Goleadores</h2>' + ltable(leaders('n'), 'Goles') + '<h2>Asistencias</h2>' + ltable(leaders('a'), 'Asist.')
body += '<h2>Jugadores de la fecha</h2><div class="card">' + ''.join(
    f'<div class="match" style="grid-template-columns:auto 1fr auto"><span class="muted">Fecha {n}</span><span class="tm">{badge(jdf[n]["team"])}<b>{E(jdf[n]["n"])}</b></span><span class="muted">{jdf[n]["g"]}G {jdf[n]["a"]}A</span></div>'
    for n in sorted(jdf, key=int, reverse=True)) + '</div>'
page('goleadores.html', 'Goleadores', 'goleadores', body)

# ---- equipos ----
pos = {r['team']: i + 1 for i, r in enumerate(tab)}
body = '<h1>Equipos</h1><div class="sub">Tocá un equipo para ver sus estadísticas.</div><div class="grid">' + ''.join(
    f'<a class="card tm" href="equipos/{k}.html">{badge(k, 28)}<span>{E(TEAMS[k]["name"])}<br><span class="muted">{pos[k]}° · {next(r["pts"] for r in tab if r["team"] == k)} pts</span></span></a>'
    for k in sorted(TEAMS, key=lambda k: pos[k])) + '</div>'
page('equipos.html', 'Equipos', 'equipos', body)
for k in TEAMS:
    r = next(x for x in tab if x['team'] == k); ms = [m for m in res if k in (m['a'], m['b'])]
    own = [(p, v) for p, t, v in leaders('n') if t == k]
    stats = ''.join(f'<div class="card stat"><b>{v}</b><span class="muted">{l}</span></div>' for l, v in
                    [('Posición', f'{pos[k]}°'), ('Puntos', r['pts']), ('Partidos', r['pj']), ('Ganados', r['g']), ('Empatados', r['e']), ('Perdidos', r['p']),
                     ('Goles a favor', r['gf']), ('Goles en contra', r['gc'])])
    form = ''.join(f'<span class="{x}">{x}</span>' for x in r['form'][-5:]) or '—'
    body = (f'<div class="hero" style="margin:10px 0">{badge(k, 56)}<div><h1 style="margin:0">{E(TEAMS[k]["name"])}</h1><div class="form">{form}</div></div></div>'
            f'<div class="grid">{stats}</div><h2>Goleadores del equipo</h2><div class="card">'
            + (''.join(f'<div>⚽ <b>{E(p)}</b> — {v}</div>' for p, v in own) or '<span class="muted">Todavía sin goles.</span>') + '</div>'
            + '<h2>Partidos</h2><div class="card">' + (''.join(match_row(m, '../') for m in sorted(ms, key=lambda m: -m['fecha'])) or '<span class="muted">Sin partidos.</span>') + '</div>')
    page(f'equipos/{k}.html', TEAMS[k]['name'], 'equipos', body)

# ---- partidos ----
for m in res:
    lnk = reels.get(str(m['fecha']), [])
    v = (f'<a class="btn" href="{E(lnk[0])}" target="_blank">Ver el partido en video</a>' if lnk else '<span class="muted">Video de la fecha: próximamente en nuestras redes.</span>')
    body = (f'<div class="sub">Fecha {m["fecha"]} · Liga</div><div class="card">{match_row(m, "../")}</div>'
            f'<div class="card">' + (''.join(f'<div style="padding:4px 0">{badge(g["team"], 16)}⚽ <b>{E(g["n"])}</b> {g["min"]}\'' + (f' <span class="muted">(asist. {E(g["a"])})</span>' if g["a"] else '') + '</div>' for g in m['goals']) or '<span class="muted">Sin goles.</span>') + f'</div>{v}'
            f'<p><a href="../fechas.html">← Todas las fechas</a></p>')
    page(f'partidos/{mid(m)}.html', f'{TEAMS[m["a"]]["name"]} {m["ga"]}-{m["gb"]} {TEAMS[m["b"]]["name"]}', 'fechas', body)

# ---- prode ----
body = '<h1>Prode</h1><div class="sub">Pronosticá los resultados de la próxima fecha. Resultado exacto: 3 puntos · acertar ganador o empate: 1 punto. Sin premio (por ahora): se juega por la gloria y el ranking.</div>'
if last < len(fix):
    nf = last + 1
    rows_p = ''.join(
        f'<div class="match"><span class="tm">{badge(a)}<span>{E(TEAMS[a]["name"])}</span></span><span class="score">¿ - ?</span>'
        f'<span class="tm r"><span>{E(TEAMS[b]["name"])}</span>{badge(b)}</span></div>' for a, b in fix[last])
    body += (f'<h2>Fecha {nf}: ¿cómo salen?</h2><div class="card">{rows_p}</div>'
             f'<div class="card"><b>Cómo jugar:</b> comentá tus 10 resultados en nuestro último reel en '
             f'<a href="https://instagram.com/superligapelotita" target="_blank">Instagram</a> o '
             f'<a href="https://tiktok.com/@superligapelotita" target="_blank">TikTok</a>, en orden, por ejemplo: <i>2-1, 0-0, 1-3…</i>. '
             f'Vale el último comentario antes de que salga la fecha {nf}.</div>')
body += '<h2>Ranking del prode</h2><div class="card scroll">'
if prode:
    body += '<table><tr><th>#</th><th style="text-align:left">Usuario</th><th>Exactos</th><th>Puntos</th></tr>' + ''.join(
        f'<tr><td>{i + 1}</td><td class="t"><b>{E(p["usuario"])}</b></td><td>{p["exactos"]}</td><td class="pts">{p["puntos"]}</td></tr>' for i, p in enumerate(prode[:50])) + '</table>'
else:
    body += '<span class="muted">El ranking arranca con la primera fecha que se juegue con prode.</span>'
body += '</div>'
page('prode.html', 'Prode', 'prode', body)
page('gracias.html', 'Gracias', 'prode', '<h1>¡Prode recibido! ✅</h1><p>Seguí la fecha en nuestras redes y mirá el ranking acá después de cada fecha.</p><p><a class="btn" href="index.html">Ver la tabla</a></p>')
open(f'{OUT}/netlify.toml', 'w').write('[build]\n  publish = "."\n')
print('ok', sum(len(f) for _, _, f in os.walk(OUT)), 'archivos')
