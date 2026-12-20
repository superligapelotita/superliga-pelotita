# Superliga Pelotita

Liga aleatoria del fútbol argentino simulada con física. Reels para Instagram/TikTok + página con tabla, goleadores y prode.

- `docs/` — página pública (GitHub Pages, rama `main`, carpeta `/docs`).
- `engine/` — motor: simulación (`futbol.py`), liga y reels por fecha (`league.py`), cierre de fecha (`ending.py`, `cont.py`), página (`gen_site.py`), recursos (`assets/`, loop de repique) y estado (`liga/state.json`, planteles 2026 en `liga/rosters.json`).

## Correr una fecha
```bash
pip install pymunk cairocffi numpy --break-system-packages
cp -r engine/* /home/claude/          # el motor usa rutas en /home/claude
cd /home/claude && python3 league.py fecha N
SITE_OUT=/ruta/al/repo/docs python3 gen_site.py
cp /home/claude/liga/state.json /ruta/al/repo/engine/liga/
```
Los videos salen en `/home/claude/liga/Fecha_NN_parte_X_de_Y.mp4` (no se suben al repo; van a Releases).
