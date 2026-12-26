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

## Control de lógica (obligatorio antes de programar y antes de cada push)
`cd /home/claude && python3 validar.py /home/claude/superliga-pelotita/docs`
Controla: 20 equipos, 19 fechas, todos contra todos una sola vez, cada equipo juega una vez por fecha, localías parejas (9 o 10), resultados iguales al fixture y a los goles, reels en orden y uno por día, y que la tabla del sitio sea la de los partidos ya publicados.
Si no dice `LIGA OK`: no programar ni publicar la página, no "arreglar" resultados a mano, y avisar al usuario qué falló.

## Tarea diaria: actualizar la página
1. Leer `/home/claude/liga/schedule.json`. Para cada post con published=false cuya fecha/hora ya pasó, consultar Metricool (getScheduledPosts del brand 9097940, con un rango que incluya esa fecha y extendedRange). Si el post ya no figura como programado o figura publicado, marcarlo published=true. Si sigue como borrador sin aprobar, dejarlo como está.
2. Recalcular `state.json["published"]`: para cada fecha, cantidad de partes consecutivas publicadas desde la parte 1. Los posts con `"tipo": "resumen"` se marcan published pero NO cuentan como parte.
3. `cd /home/claude && SITE_OUT=/home/claude/superliga-pelotita/docs python3 gen_site.py` (copia solo los archivos fijos de `engine/site_static/`: logo, banner, `.nojekyll`; si hay que cambiar el logo, se reemplaza ahí), correr el control (sección "Control de lógica") con la carpeta docs; si da LIGA OK, guardar el estado cifrado (sección "Guardar el estado"), commit y push a main. Si no cambió nada, no commitear.

## Tarea semanal (domingo): preparar la semana siguiente
1. Ver la última fecha jugada en `state.json` (máxima `fecha` en results) y la última fecha/hora en `schedule.json`.
2. Jugar fechas nuevas en orden (`cd /home/claude && python3 league.py fecha N`) hasta tener reels para cubrir 7 días, uno por día a las 19:30, empezando el día siguiente al último programado (si ese día ya pasó, desde el próximo 19:30 disponible). Los partidos salen SIEMPRE del fixture guardado en `state.json`: no rearmarlo ni correr `league.py init`. No pasar de la fecha 19: después viene la Copa, y hay que avisarle al usuario en vez de inventarla.
   Los videos ya traen el pedido de seguir (lo dibuja el motor): un cartel en los segundos 6 y 19 de cada partido y en la franja de abajo, alternando una frase para el hincha de ese partido y otra de la liga (lo que viene en la próxima parte o fecha, o el resumen después de las fechas 5, 10 y 15), más "SEGUIME" en el corte entre partes y en el cierre de la fecha. Las frases nunca usan resultados de la fecha que se está jugando.
3. Subir cada reel nuevo a Higgsfield (media_upload tipo video, PUT con curl, media_confirm) y usar su URL de lectura solo para crear el post en Metricool. No guardarla en el repo.
   **Resumen del torneo (cada 5 fechas: 5, 10 y 15):** después de la última parte de esas fechas va un reel extra, en su propio día: `python3 resumen.py N` (genera `liga/Resumen_fecha_NN.mp4`, unos 39 s; incluye la explicación de liga, Copa y Superfinal). La fecha N+1 arranca al día siguiente. En `schedule.json` va como `{"fecha": N, "parte": 0, "tipo": "resumen", ...}`. Texto: "📊 Así viene el torneo · después de N fechas", una línea con el puntero, "¿Quién sale campeón? Dejalo en los comentarios 👇", "📊 Tabla y prode: link en la bio" y los mismos hashtags. Título: "Superliga Pelotita · Así viene el torneo después de N fechas ⚽".
4. Correr el control de lógica y, si da LIGA OK, crear en Metricool un post programado por reel (createScheduledPost con draft=false y autoPublish=true), con el mismo formato de texto que los anteriores. El motor deja en `liga/fN/captions.json` (va cifrado, nunca suelto en el repo) un `gancho`, una línea `seguime` y un `comentario` por parte, ya adaptados y sin resultados:
   - primera línea: el `gancho` de esa parte (pregunta con tensión sobre el primer partido del reel, p. ej. "¿Gimnasia o Racing? Mirá cómo sale 👀")
   - después "⚽ Fecha N · Parte k/K"; si la parte arranca con Boca o River, agregar "· Juega BOCA" / "· Juega RIVER" (y lo mismo al final del título de TikTok/YouTube)
   - lista de partidos de esa parte, sin resultados, en el orden en que aparecen en el video (el de `reel_parts[N][k-1]`: el motor pone a Boca y a River abriendo reels distintos, alternando cuál va primero según la fecha)
   - cierre: si es la última parte, "🏆 Al final: tabla, goleadores, jugador de la fecha y el PRODE de la fecha N+1" y la invitación a comentar los 10 resultados; si no, "👀 Sigue en la parte k+1"
   - la línea `seguime` de esa parte (p. ej. "🔔 Seguime: en la parte 2 juega Boca"), en tono futbolero
   - "📊 Tabla y prode: link en la bio"
   - primer comentario (`firstCommentText`): el `comentario` de captions.json
   - hashtags `#futbolargentino #ligaprofesional #futbol #boca #river #racing #independiente #sanlorenzo #simulacion #superligapelotita`
   - título de TikTok/YouTube: "Superliga Pelotita · Fecha N parte k/K ⚽ Liga aleatoria del fútbol argentino"
5. Agregar los posts a `schedule.json` (published=false), guardar el estado cifrado, regenerar la página (no muestra nada nuevo hasta que se publique), commit y push.
6. Avisarle al usuario qué reels quedaron programados, con día y contenido, y que puede frenar cualquiera diciendo que no.

Aprobación (decidido por el usuario el 25/12/2026): la tanda semanal se considera aprobada salvo que diga que no, siempre que el control de lógica dé LIGA OK. Si un reel no pasa el control, dejarlo con draft=true y avisar.

## Copa de los 8 (cruces decididos por el usuario el 25/12/2026)
Al terminar la fecha 19: 1° vs 8°, 2° vs 7°, 3° vs 6° y 4° vs 5° según la tabla final, a partido único. Falta definir con el usuario qué pasa si un partido termina empatado, y programar el motor de la Copa: no inventarlo.
