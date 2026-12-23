# Automatización de Superliga Pelotita

Estado: `liga/state.json` (resultados, fixture, `reel_parts`, `published`, `jdf`) y `liga/schedule.json` (cada reel: fecha, parte, fecha/hora, id de Metricool, published).

**Anti-spoilers:** el motor (`*.py`) y todo `liga/` (resultados, semillas, fixture) viven SOLO dentro de `privado.enc`, cifrado con AES-256. La clave (`SLP_KEY`) está en el prompt de las tareas programadas, nunca en el repo. En el repo público, en texto plano, solo pueden estar `docs/` (que muestra solo lo publicado), este archivo, `engine/assets/` y `engine/site_static/`. Nunca commitear `.py` del motor, `state.json`, `schedule.json`, `ending_f*.json` ni nada de `liga/` sin cifrar.
Marca de Metricool: `superligapelotitas`, brand_id 9097940, zona America/Argentina/Buenos_Aires. Redes: Instagram (REEL), TikTok, YouTube (short, madeForKids false, categoría SPORTS).

El repositorio es público: nunca guardar ahí videos (.mp4), links a videos, resultados ni el motor. Serían spoilers de fechas no publicadas.

## Preparación (siempre)
1. Agregar el repo `superligapelotita/superliga-pelotita` con acceso push y clonarlo en /home/claude/superliga-pelotita.
2. `pip install pymunk cairocffi numpy --break-system-packages`
3. Descifrar el motor y el estado en /home/claude (el motor usa rutas fijas ahí), con `SLP_KEY` exportada con el valor que da el prompt de la tarea:
   `cd /home/claude && openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:SLP_KEY -in superliga-pelotita/privado.enc | tar xz && cp -r superliga-pelotita/engine/assets superliga-pelotita/engine/site_static /home/claude/`
   Si falla el descifrado, parar y avisar al usuario: no inventar ni regenerar el estado.

## Guardar el estado (cuando cambió state.json o schedule.json)
`cd /home/claude && tar czf - --exclude='*.mp4' *.py liga | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:SLP_KEY -out superliga-pelotita/privado.enc`
Volver a cifrar solo si cambió algo (cada cifrado genera un archivo distinto y agranda el historial). Antes de commitear, `git status` no debe mostrar ningún `.py` ni `.json` de `liga/`.

## Tarea diaria: actualizar la página
1. Leer `/home/claude/liga/schedule.json`. Para cada post con published=false cuya fecha/hora ya pasó, consultar Metricool (getScheduledPosts del brand 9097940, con un rango que incluya esa fecha y extendedRange). Si el post ya no figura como programado o figura publicado, marcarlo published=true. Si sigue como borrador sin aprobar, dejarlo como está.
2. Recalcular `state.json["published"]`: para cada fecha, cantidad de partes consecutivas publicadas desde la parte 1.
3. `cd /home/claude && SITE_OUT=/home/claude/superliga-pelotita/docs python3 gen_site.py` (copia solo los archivos fijos de `engine/site_static/`: logo, banner, `.nojekyll`; si hay que cambiar el logo, se reemplaza ahí), guardar el estado cifrado (sección "Guardar el estado"), commit y push a main. Si no cambió nada, no commitear.

## Tarea semanal (domingo): preparar la semana siguiente
1. Ver la última fecha jugada en `state.json` (máxima `fecha` en results) y la última fecha/hora en `schedule.json`.
2. Jugar fechas nuevas en orden (`cd /home/claude && python3 league.py fecha N`) hasta tener reels para cubrir 7 días, uno por día a las 19:30, empezando el día siguiente al último programado. No pasar de la fecha 19: después viene la Copa, y hay que avisarle al usuario en vez de inventarla.
3. Subir cada reel nuevo a Higgsfield (media_upload tipo video, PUT con curl, media_confirm) y usar su URL de lectura solo para crear el post en Metricool. No guardarla en el repo.
4. Crear en Metricool un borrador por reel (createScheduledPost con draft=true y autoPublish=true), con el mismo formato de texto que los anteriores:
   - gancho "⚽ Fecha N · Parte k/K"; si la parte arranca con Boca o River, agregar "· Juega BOCA" / "· Juega RIVER" (y lo mismo al final del título de TikTok/YouTube)
   - lista de partidos de esa parte, sin resultados, en el orden en que aparecen en el video (el de `reel_parts[N][k-1]`: el motor pone a Boca y a River abriendo reels distintos, alternando cuál va primero según la fecha)
   - cierre: si es la última parte, "🏆 Al final: tabla, goleadores, jugador de la fecha y el PRODE de la fecha N+1" y la invitación a comentar los 10 resultados; si no, "👀 Sigue en la parte k+1"
   - "📊 Tabla y prode: link en la bio"
   - hashtags `#futbolargentino #ligaprofesional #futbol #boca #river #racing #independiente #sanlorenzo #simulacion #superligapelotita`
   - título de TikTok/YouTube: "Superliga Pelotita · Fecha N parte k/K ⚽ Liga aleatoria del fútbol argentino"
5. Agregar los posts a `schedule.json` (published=false), guardar el estado cifrado, regenerar la página (no muestra nada nuevo hasta que se publique), commit y push.
6. Avisarle al usuario que la tanda de la semana está en borrador en Metricool para aprobar, con la lista de días.

Nunca publicar sin aprobación: siempre draft=true.
