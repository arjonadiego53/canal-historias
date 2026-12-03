# Cómo funciona la automatización

```
Tarea programada de Claude (diaria, 9:00)        GitHub Actions (gratis en repo público)
  1. Toma la siguiente historia de cola.json   →   3. Voz (ElevenLabs) + imágenes (fal.ai)
  2. Escribe escenas/<id>.json y hace commit        4. Montaje con Remotion + subtítulos
                                                    5. Publica video.mp4 como release (URL pública)
Tarea programada de Claude (diaria, 14:00)
  6. Lee el release y crea el post en Metricool como BORRADOR en TikTok, Shorts y Reels
     con la etiqueta de IA activada y la hora sugerida por Metricool
Diego (19:00, 5–15 min)
  7. Revisa el borrador en Metricool y lo programa (o pide cambios)
```

## Por qué borrador y no "enviar a revisión"

Metricool tiene una función de aprobación (`createScheduledPostForReview`), pero exige un plan con gestión de equipos. El borrador hace lo mismo gratis: Claude lo deja listo y nada se publica hasta que Diego lo programa. Si más adelante pagas un plan con aprobaciones, se cambia una línea.

## Lo que Claude puede hacer solo

- Elegir la siguiente historia, armar la ficha de datos, escribir el guion y las escenas.
- Generar voz, imágenes, video, portada y textos por red.
- Dejar el borrador en Metricool con etiqueta de IA (`isAigc` en TikTok, `isAiGeneratedContent` en YouTube, `isAiGenerated` en Instagram).
- El reporte semanal de métricas de los domingos.

## Lo que necesita a Diego

- Crear cuentas, verificar teléfono y 2FA, conectar redes en Metricool.
- Crear el repo y poner las llaves como secretos.
- Aprobar cada video (programar el borrador).
- Responder comentarios, atender reclamos y el SAT.

## Secretos y variables del repo

| Nombre | Tipo | Valor |
| --- | --- | --- |
| `ELEVENLABS_API_KEY` | Secreto | llave de ElevenLabs |
| `FAL_KEY` | Secreto | llave de fal.ai (imágenes de pago, mejor calidad y formato vertical nativo) |
| `CLOUDFLARE_ACCOUNT_ID` | Secreto | id de tu cuenta de Cloudflare (imágenes gratis) |
| `CLOUDFLARE_API_TOKEN` | Secreto | token de Cloudflare con permiso Workers AI |
| `IMAGE_PROVIDER` | Variable | `cloudflare` (gratis, por defecto) o `fal` |
| `RENDERER` | Variable | `remotion` (por defecto) o `ffmpeg` |
| `ELEVENLABS_VOICE_ID` | Variable | id de la voz elegida |
| `STYLE` | Variable | `oleo`, `grabado` o `noir` |
| `AI_CLIPS` | Variable | `0` al inicio; `1` en el nivel medio de presupuesto |
| `MAX_COST_USD` | Variable | tope por video, `3` por defecto |

## Prompt de la tarea programada diaria (producir)

> Eres el productor del canal Abismo de Historias. En el repo canal-historias: lee docs/biblia-de-estilo.md y historias/cola.json. Lee cuentas.json y docs/control-de-calidad.md. Para cada cuenta activa, toma la historia de esa cuenta con estado "guion" o "pendiente" de menor prioridad. Si ya tiene guion en guiones/, conviértelo a escenas/<id>.json con el formato de escenas/01-no-tengo-boca.json (16–24 escenas, prompts sin nombres de franquicias). Si no tiene guion, primero escribe una ficha de datos verificada y luego el guion siguiendo la biblia (30 % análisis, estructura distinta a los últimos 2 videos). Revisa el guion contra la ficha y lista en "verificar" lo dudoso; si algo marcado ⚠ no se puede confirmar, quítalo del guion. Corre python -m pipeline.qa sobre el archivo y corrige hasta que pase sin bloqueos (puntaje 7+). Cambia el estado a "revisión" en cola.json, haz commit y push a main. No publiques nada.

## Prompt de la tarea programada diaria (borradores)

> En el repo canal-historias, busca releases "video-*" de las últimas 24 h que no tengan borrador. Para cada uno, lee post.json y crea en Metricool (en la marca de su cuenta: metricool_blog_id de cuentas.json según post.json "cuenta") un post con draft=true para TikTok, YouTube (type short) e Instagram (REEL), media = URL pública de video.mp4 del release, textos de post.json, etiqueta de IA activada en las tres redes, y fecha = mejor hora de getBestTimeToPostByNetwork entre 18:00 y 22:00 hora de Ciudad de México. Pon el puntaje de calidad y sus avisos, y si post.json tiene puntos en "verificar", ponlos como primer comentario interno o en la nota del borrador. Avisa en el proyecto qué borradores dejaste.

## Prompt del reporte de los domingos

> Con Metricool (marca 7885911), compara los videos de la última semana: retención, vistas, compartidos y guardados por cada 1,000 vistas, seguidores ganados. Aplica las reglas de la sección "Métricas de cada domingo" del plan y propón 3 cambios concretos para cola.json o la biblia de estilo.

## Varias cuentas

`cuentas.json` define cada cuenta (nicho, estilo, voz, marca de Metricool, licencia). Cada escena lleva `"cuenta"`; el render usa el estilo y la voz de esa cuenta. Solo se producen historias de cuentas activas. Reglas de calidad y cuándo abrir una cuenta nueva: `docs/control-de-calidad.md`.

## Montaje con Remotion

`video/` es un proyecto de [Remotion](https://www.remotion.dev): el video se arma como una página React (movimiento de cámara en cada imagen, fundidos, subtítulos palabra por palabra con la palabra activa en amarillo, cartel blanco del gancho en los primeros 3 s, barra de progreso). Python genera voz e imágenes y le pasa todo en `props.json`. Licencia: gratis para individuos y empresas de hasta 3 personas.

Las skills oficiales de Remotion para Claude Code están en `video/.claude/skills` (instaladas con `npx remotion skills add`). Para cambiar el diseño, abre Claude Code dentro de `video/` y pídelo con `/remotion-markup`; para verlo en vivo, `npm run studio`.
