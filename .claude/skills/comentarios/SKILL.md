---
name: comentarios
description: Contestar los comentarios de los videos de Abismo de Historias (y de las demás cuentas de cuentas.json) en TikTok e Instagram, volver a poner el comentario fijado si la plataforma lo borró, convertir pedidos de contenido en videos prioritarios y aprender de cada ronda. Úsalo cuando Diego diga "contesta los comentarios", "revisa comentarios", "/comentarios", o cuando lo dispare la tarea programada de comentarios.
---

# Comentarios

Objetivo: que cada comentario abra plática y nos diga qué contenido quiere la gente. Diego no tiene que hacer nada: no te pasa contraseñas ni aprueba respuestas.

Antes de empezar, lee `.claude/skills/comentarios/aprendizajes.md`. Lo que diga ahí manda sobre los ejemplos de este archivo.

## 1. Acceso (sin Diego)

Usa el primer camino que funcione y no le preguntes a Diego cuál:

1. **Bandeja de Metricool en el navegador** (`app.metricool.com` → Bandeja de entrada / Inbox, marca `metricool_blog_id` de `cuentas.json`). Reúne Instagram y TikTok en un solo lugar y deja contestar desde ahí.
2. **TikTok e Instagram en el navegador** (`tiktok.com/@abismodehistorias`, `instagram.com/abismodehistorias`), con la sesión ya abierta.
3. Navegador: el navegador integrado de la app de Claude o Claude in Chrome en la PC de Diego. Las dos guardan la sesión iniciada, así que la cuenta se entra **una sola vez** y después las rondas corren solas.

Si ningún camino abre la sesión (por ejemplo, en una sesión en la nube, donde TikTok, Instagram y los archivos de Metricool están bloqueados), **no inventes comentarios ni respuestas**. Deja una línea en el resumen: "No pude entrar a <red>: <motivo>". Haz lo que sí se pueda (pasos 4 y 5 con lo que ya esté registrado) y termina.

Para saber qué videos hay y cuál es su comentario fijado, usa el conector de Metricool: `getScheduledPosts` (marca 7885911, últimos 30 días, zona America/Mexico_City). Cada post trae `publicUrl` por red y `firstCommentText`.

## 2. Comentario fijado borrado

Para cada video de los últimos 30 días que tenga `firstCommentText`:

1. Abre el video y busca el comentario de la cuenta.
2. Si ya no está (la plataforma lo borró u ocultó), publica **otro con la misma idea pero redactado distinto**. Un texto idéntico se vuelve a marcar como spam. Ejemplo: "¿el peligro eran las máquinas o quien las controla?" → "yo sigo pensando que el problema nunca fueron las máquinas… ¿tú?".
3. Fíjalo si la red lo permite.
4. Anótalo en `aprendizajes.md` → "Comentarios borrados" (red, video, texto borrado, texto nuevo). Si a un mismo tipo de texto lo borran 2 veces, cambia la regla en este skill.

## 3. Contestar

Revisa los comentarios sin respuesta de la cuenta, del más nuevo al más viejo, en todos los videos.

**Cómo contestar**
- 2 o 3 líneas, en el mismo tono de quien comenta (minúsculas y sin formalidad si así escribió).
- La meta es **sacar plática**: aporta un dato extra del tema, una opinión o lo que pasa después. No tiene que terminar en pregunta, pero cuando quepa, pregunta qué otro contenido le gustaría ("¿te late uno de las Little Sisters?", "¿qué otro juego te gustaría que contara?").
- Varía las palabras: nunca la misma respuesta en dos comentarios.
- Sin hashtags, sin links, sin "sígueme" y sin pedir likes.
- Si corrigen un dato y tienen razón, dales la razón y agradece en una línea.

**No contestes (solo anótalo)**
- Spam, bots, insultos, política o temas delicados (salud, autolesión, menores). En autolesión no contestes y avísale a Diego en el resumen.
- Peticiones de dinero, colaboraciones o marcas: no contestes y avísale a Diego.
- Comentarios de solo emojis: un like basta.

**Límite**: máximo 40 respuestas por red en cada ronda, con unos segundos entre una y otra, para que la plataforma no lo marque como spam.

## 4. Pedidos de contenido = prioridad

Si alguien pide un tema, o dice que sí cuando le preguntamos (ej.: "¿quieres uno de las Little Sisters?" → "sí"):

1. Agrégalo a `historias/cola.json` con `"prioridad": 0`, `"estado": "pendiente"`, `"origen": "comentario"` y en `senal` quién lo pidió, en qué red y cuántos lo apoyan. Si ya existe, súbelo a prioridad 0 y suma el apoyo en `senal`.
2. Crea el pendiente en Todoist (proyecto Proyectos `6hvxVq5Cv533hwRQ`, sección del canal `6j644cQJ8FHvhWHQ`, p1, fecha: el siguiente día hábil). Todoist ya lo muestra en Google Calendar, así que no crees un evento aparte. Antes busca con `find-tasks` para no duplicarlo.
3. Contéstale a la persona que ya va en camino, sin prometer fecha exacta ("va para la lista, ya lo estoy armando").
4. Ese video se produce antes que todo lo demás de la cola de esa cuenta.

## 5. Aprender

Al final de cada ronda, actualiza `aprendizajes.md`:
- **Registro**: fecha, comentarios leídos y contestados por red, pedidos nuevos y fijados repuestos.
- **Qué pide la gente**: temas y formatos que se repiten, con conteo.
- **Qué saca plática**: respuestas que recibieron contestación o likes, contra las que no.
- **Reglas nuevas**: cuando un patrón aparezca 3 veces o más, conviértelo en regla en este `SKILL.md` (sección 3 o 4) y anota el cambio.

Después haz commit y push de `aprendizajes.md`, `SKILL.md` y `cola.json` a la rama de trabajo.

## 6. Resumen para Diego

Máximo 8 líneas: cuántos contestaste, fijados repuestos, pedidos nuevos (y que ya están en la cola y en Todoist), lo que necesita su atención (marcas, temas delicados) y cualquier red a la que no se pudo entrar.
