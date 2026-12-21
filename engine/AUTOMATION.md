# Automatización de Superliga Pelotita

Estado: `engine/liga/state.json` (resultados, fixture, `reel_parts`, `published`, `jdf`) y `engine/liga/schedule.json` (cada reel: fecha, parte, fecha/hora, id de Metricool, published).
Marca de Metricool: `superligapelotitas`, brand_id 9097940, zona America/Argentina/Buenos_Aires. Redes: Instagram (REEL), TikTok, YouTube (short, madeForKids false, categoría SPORTS).

El repositorio es público: nunca guardar ahí videos (.mp4) ni links a videos. Serían spoilers de fechas no publicadas.

## Preparación (siempre)
1. Agregar el repo `superligapelotita/superliga-pelotita` con acceso push y clonarlo en /home/claude/superliga-pelotita.
2. `pip install pymunk cairocffi numpy --break-system-packages`
3. `cp -r /home/claude/superliga-pelotita/engine/* /home/claude/` (el motor usa rutas fijas en /home/claude).

## Tarea diaria: actualizar la página
1. Leer `/home/claude/liga/schedule.json`. Para cada post con published=false cuya fecha/hora ya pasó, consultar Metricool (getScheduledPosts del brand 9097940, con un rango que incluya esa fecha y extendedRange). Si el post ya no figura como programado o figura publicado, marcarlo published=true. Si sigue como borrador sin aprobar, dejarlo como está.
2. Recalcular `state.json["published"]`: para cada fecha, cantidad de partes consecutivas publicadas desde la parte 1.
3. `cd /home/claude && SITE_OUT=/home/claude/superliga-pelotita/docs python3 gen_site.py` (copia solo los archivos fijos de `engine/site_static/`: logo, banner, `.nojekyll`; si hay que cambiar el logo, se reemplaza ahí), copiar `liga/state.json` y `liga/schedule.json` a `engine/liga/`, commit y push a main. Si no cambió nada, no commitear.

## Tarea semanal (domingo): preparar la semana siguiente
1. Ver la última fecha jugada en `state.json` (máxima `fecha` en results) y la última fecha/hora en `schedule.json`.
2. Jugar fechas nuevas en orden (`cd /home/claude && python3 league.py fecha N`) hasta tener reels para cubrir 7 días, uno por día a las 19:30, empezando el día siguiente al último programado. No pasar de la fecha 19: después viene la Copa, y hay que avisarle al usuario en vez de inventarla.
3. Subir cada reel nuevo a Higgsfield (media_upload tipo video, PUT con curl, media_confirm) y usar su URL de lectura solo para crear el post en Metricool. No guardarla en el repo.
4. Crear en Metricool un borrador por reel (createScheduledPost con draft=true y autoPublish=true), con el mismo formato de texto que los anteriores:
   - gancho "⚽ Fecha N · Parte k/K"
   - lista de partidos de esa parte, sin resultados
   - cierre: si es la última parte, "🏆 Al final: tabla, goleadores, jugador de la fecha y el PRODE de la fecha N+1" y la invitación a comentar los 10 resultados; si no, "👀 Sigue en la parte k+1"
   - "📊 Tabla y prode: link en la bio"
   - hashtags `#futbolargentino #ligaprofesional #futbol #boca #river #racing #independiente #sanlorenzo #simulacion #superligapelotita`
   - título de TikTok/YouTube: "Superliga Pelotita · Fecha N parte k/K ⚽ Liga aleatoria del fútbol argentino"
5. Agregar los posts a `schedule.json` (published=false), copiar `state.json` y `schedule.json` a `engine/liga/`, regenerar la página (no muestra nada nuevo hasta que se publique), commit y push.
6. Avisarle al usuario que la tanda de la semana está en borrador en Metricool para aprobar, con la lista de días.

Nunca publicar sin aprobación: siempre draft=true.
