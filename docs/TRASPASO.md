# Traspaso: canal de historias con IA (estado al 2-dic-2026, 7:50 PM CDMX)

Este documento basta para continuar el proyecto en una sesión nueva de Claude Code. Habla con Diego en español de México, en la hora de CDMX.

## 1. Meta
- Una red de cuentas faceless de historias narradas con IA, en TikTok, YouTube Shorts y Reels, en español de México. Cada cuenta es de un nicho distinto y la calidad va antes que el volumen.
- Monetización:
  - TikTok Creator Rewards: 10K seguidores y videos de más de 1 min (~mar 2027).
  - Membresías de YouTube: 500 suscriptores (~abr 2027).
  - YPP completo: reglas 2027, 1,000 suscriptores y 8,000 h o 20M vistas de Shorts (~sep 2027).
- Cuenta 1: **Abismo de Historias (@abismodehistorias)**. Son historias y lore de obras como I Have No Mouth, Kratos o All Tomorrows, con al menos 30 % de análisis propio. **Lanzamiento: 21-dic-2026.**
- Cuentas futuras:
  - SCP: licencia CC BY-SA, ~feb 2027.
  - Mitos: ~abr 2027.
  - Evolución especulativa: ~jun 2027.
- Una cuenta nueva solo se abre después de 4 semanas en que todas las activas pasen la puerta de calidad:
  - 90 % de los videos pasan qa.py a la primera.
  - Retención a 3 s mayor a 70 %.
  - Mediana de vistas estable.
  - La revisión diaria de Diego toma menos de 20 min.
- Ritmo: máximo 1 video al día por cuenta las primeras 4 semanas.
- Plan completo (Claude Doc): https://claude.ai/artifact/AZQPCum9ZiJxjkhLzGh7so
- Feedback del 30-nov: [feedback-2026-11-30.md](../feedback-2026-11-30.md). Veredicto amarillo: costo bajo, pero todo el ingreso es supuesto; el riesgo principal son los derechos y las políticas.

## 2. Reglas de Diego
- Todo **pendiente** va a **Todoist** (proyecto Proyectos › sección "Canal de historias IA", id `6j644cQJ8FHvhWHQ`) **y** a **Google Calendar**.
- Las llaves nunca pasan por el chat: van directo a GitHub Secrets. No pagar ni contratar nada por él.
- Usa su número personal; nunca números virtuales.
- Tiempo que dedica: ~8.5 h a la semana.
  - Diario de 19:00 a 19:45: aprobar videos, comentarios y comunidad.
  - Martes y jueves a las 18:00: grabar con su voz la narración de los videos largos.
  - Domingos de 10:30 a 11:30.

## 3. Repo
https://github.com/arjonadiego53/canal-historias, rama `main`, público. Metricool necesita una URL pública del video y Actions es gratis en repos públicos.

| Ruta | Qué es |
| --- | --- |
| `pipeline/make_video.py` | Orquesta todo: QA → voz → imágenes o dibujos → Remotion → portada, post.json y costo.json |
| `pipeline/tts.py` | ElevenLabs `with-timestamps` (tiempos por palabra). Acelera con `atempo` y ajusta los tiempos |
| `pipeline/images.py` | Proveedores: `cloudflare` (FLUX schnell gratis), `fal` (de pago), `placeholder`. Si el filtro marca NSFW, reintenta con un prompt suavizado y luego con uno genérico |
| `pipeline/qa.py` | Control de calidad que **bloquea** el render: duración, % de análisis, ⚠ sin confirmar, prompts con arte oficial, atribución CC BY-SA, SVG del formato animado |
| `pipeline/config.py` | Todo sale de variables de entorno (lista en la sección 5) |
| `pipeline/musica_ambiente.py` | Genera 3 pistas propias de suspenso en `assets/music/`. El pipeline elige una al azar |
| `video/` | Proyecto Remotion 4.0.548. Composiciones `Short` (1080x1920), `Largo` (1920x1080) y **`Animado`** (nueva). Fuentes Anton e Inter ExtraBold incluidas en `public/fonts` |
| `video/.agents/skills` | Agent skills oficiales de Remotion (`npx remotion skills add`) |
| `escenas/*.json` | Guiones listos (01 No tengo boca pasa el QA con 9/10; Kratos dura de más; All Tomorrows tiene 2 ⚠) |
| `historias/cola.json` | 26 historias en cola, cada una con su `cuenta` (las SCP 21–26 son de la cuenta scp) |
| `cuentas.json` | Por cuenta: nombre, handle, estilo, variable de voz, marca de Metricool (historias = 7885911), licencia |
| `docs/` | biblia-de-estilo, control-de-calidad, voces, nombres, automatizacion, este traspaso |
| `.github/workflows/render.yml` | Dispatch con inputs `escenas`, `prueba` e `imagenes` (predeterminado, fal, cloudflare o placeholder). Corre QA → render → prerelease `video-<id>` (video.mp4, portada.jpg, post.json, costo.json). Cachea las imágenes generadas entre corridas |

Disparar un render:
```
gh api -X POST repos/arjonadiego53/canal-historias/actions/workflows/render.yml/dispatches \
  -f ref=main -f 'inputs[escenas]=escenas/01-no-tengo-boca.json' -f 'inputs[imagenes]=cloudflare'
```
Render local de Remotion: `cd video && npm ci && npx remotion render src/index.ts Animado out.mp4 --props=props.json`. El `props.json` lo arma `render_remotion()` en make_video.py.

## 4. Servicios y cuentas (configurados por Diego)
- Las cuentas @abismodehistorias en TikTok, YouTube e Instagram existen y están conectadas a Metricool. Metricool todavía está en el plan gratis (20 posts al mes); Starter queda pendiente para el 10-dic.
- **ElevenLabs Starter pagado (2-dic).** Diego eligió una voz de la Voice Library y ya funciona por API. El plan gratis no permite voces de la Voice Library (error 402).
- **Cloudflare Workers AI**, plan gratis: 10K neurons al día, unas 30 imágenes, o sea ~1 Short diario. La cuota se renueva a las 00:00 UTC (6 PM CDMX). Workers Paid cuesta US$5 al mes. El modelo no acepta `seed` y marca NSFW con facilidad; hay que pedir "adults" explícitamente o dibuja niños.
- fal.ai: la cuenta existe, pero sin saldo.

## 5. Secretos y variables del repo (sin valores)
- Secrets: `ELEVENLABS_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `FAL_KEY`.
- Variable (vars, **no** secret): `ELEVENLABS_VOICE_ID`.
- Variables opcionales con su valor por defecto en config.py:

| Variable | Valor por defecto |
| --- | --- |
| `IMAGE_PROVIDER` | cloudflare en el workflow |
| `RENDERER` | remotion |
| `STYLE` | vacío = estilo de la cuenta |
| `VOICE_SPEED` | 1.15 |
| `TEMPO` | 1.1 |
| `PAUSE` | 0.08 |
| `MUSIC_VOLUME` | 0.5 |
| `MAX_COST_USD` | 3 |
| `AI_CLIPS` | 0 |

## 6. Referencias analizadas (notas en `Investigacion/canales-historias-ia/`)
- @desarmadoyoutube (camarón pistola), @wmtopk, @miniiitoon, @archivo_scp (mediana de 3.4K vistas; cae con 3 posts al día).
- **@cbbling.simpsons** ("arcángel batería"): es la referencia de **ritmo y música**. Habla a ~3.2 palabras/s y la música va ~6 dB debajo de la voz. El pipeline ya está calibrado a eso.
- **@inside.gear** (https://vt.tiktok.com/ZSs4bjAor/, KRISS Vector, 427K vistas, etiquetado como IA): es la referencia de **formato visual**, elegida por Diego el 2-dic. Está hecho 100 % con código:
  - Fondo azul marino tipo plano técnico con viñeta.
  - Dibujos planos en contorno y muñequitos simples.
  - Flechas y etiquetas que aparecen.
  - Titular arriba en mayúsculas blancas con palabras en amarillo o verde.
  - Etiqueta chica de sección ("1 · Por qué saltan").
  - Subtítulos al centro y abajo, con la palabra clave en caja amarilla de texto oscuro.

## 7. Decisiones tomadas
- Nombre: Abismo de Historias (respaldos: abismodelore, abismo.relatos).
- Cuidar derechos con análisis propio, arte propio, etiqueta de IA y citar la obra.
- Ritmo de ~3 palabras/s y música propia al 0.5.
- **2-dic: Diego eligió "Historias en este formato".** La cuenta de historias usará el formato animado estilo @inside.gear en lugar de pinturas de IA. Ventaja extra: no gasta cuota de imágenes.
- La voz del narrador quedó definida: la de Voice Library que eligió Diego, con ElevenLabs Starter.

## 8. Lo que estaba a medio hacer: formato animado (commit d25287e)
Hecho:
- `video/src/Animado.tsx`:
  - Fondo con cuadrícula en movimiento.
  - Titular con `*palabra*` en amarillo, que se mantiene entre escenas hasta que otra trae uno nuevo.
  - Etiqueta `seccion`.
  - Subtítulos con la palabra activa en caja amarilla, en la parte de abajo.
  - Barra de progreso y música con fundidos.
- Cada escena trae un **SVG de 1080x1080** en el campo `dibujo`, ya sea en línea o como ruta (`dibujos/<id>/NN.svg`). Se dibuja en la zona y = 400 a 1480 del video.
  - Animación con atributos en los elementos: `data-a` = `fade | pop | draw | up | down | left | right | grow | pulse | float | blink | spin | shake` (se pueden combinar con espacios); `data-in` = segundo desde que empieza la escena; `data-d` = duración (0.5 por defecto); `data-out` = segundo de salida.
  - `draw` funciona en trazos y en grupos `<g>`.
  - El motor clona el SVG en cada cuadro con DOMParser y XMLSerializer, así que es determinista.
- make_video.py:
  - Si `"visual": "animado"` (en el JSON de escenas o en la cuenta de `cuentas.json`), no genera imágenes, renderiza la composición `Animado` y saca la portada con `remotion still --frame=50`.
  - Los campos `titulo` y `seccion` de cada escena se pasan a los props.
- qa.py exige un `dibujo` válido en cada escena del formato animado y avisa si el SVG no tiene viewBox de 1080 o si nada está animado.

Falta, en orden:
1. Dibujar los 16 SVG de `escenas/01-no-tengo-boca.json`, cada uno con `titulo` y `seccion`. Estilo: contorno plano sobre el azul, trazos azul claro y blanco, acentos en amarillo `#FFC83D`, rojo `#FF4D4D` y verde `#3DDC84`, sin detalles gore.
   - Ideas de escenas: AM como supercomputadora con ojo rojo, ciudad en ruinas, 3 computadoras de la Guerra Fría, cables que se unen ("AM"), 5 muñequitos con nombres, una cueva, latas sin abridor, ojo en primer plano, mente encerrada en una caja, Ted con el carámbano, la masa sin boca, máquina de escribir "1967", servidor moderno, el ojo que se apaga.
2. Poner `"visual": "animado"` en ese JSON, o en la cuenta `historias` de cuentas.json.
3. Hacer un render local, revisar cuadros sueltos y después disparar el render en GitHub con la voz real.
4. Escribir `docs/formato-animado.md` (cómo dibujar escenas) y actualizar `docs/biblia-de-estilo.md` con el formato nuevo.
5. Mandarle el video a Diego. Verificar que dure más de 61 s, el mínimo de Creator Rewards.

Pendientes técnicos posteriores:
- Proveedor de audio grabado con la voz de Diego, alineado con WhisperX, para los videos largos.
- Embudo Short → largo.
- Probar el render 16:9.
- Confirmar las reglas de multicuenta de Creator Rewards.

## 9. Pendientes de Diego (Todoist + Calendar)
| Fecha | Pendiente |
| --- | --- |
| 3-dic 18:15 | Pedir el "render final". Con el formato animado ya no depende de la cuota de Cloudflare |
| 10-dic 10:00 | Contratar Metricool Starter |
| 11-dic 11:00 | Elegir voz. Ya resuelto: se puede cerrar |
| 11-dic 12:00 | Marcar las 10 historias |
| 12-dic 18:00 | Revisar el primer video real |
| 17-dic 18:00 | Pilotos |
| 19-dic 18:00 | 7 Shorts listos |
| 20-dic 10:30 | Revisión con /feedback-proyecto |
| 21-dic 19:00 | Lanzamiento |
| 31-ene | Cierre de la fase 3 y decidir la cuenta 2 |

Rutinas en Calendar (desde el 21-dic): diaria de 19:00 a 19:45, martes y jueves a las 18:00 grabación, domingos de 10:30 a 11:30.

## 10. Notas técnicas útiles
- En la nube de claude.ai, ElevenLabs, fal y TikTok están bloqueados, por eso los renders corren en GitHub Actions. En la computadora de Diego puede que no haya ese bloqueo.
- Descargar un video publicado: `gh api -H "Accept: application/octet-stream" repos/arjonadiego53/canal-historias/releases/assets/<id> > video.mp4`. El id sale de `gh api repos/arjonadiego53/canal-historias/releases`.
- Leer un TikTok: los datos y subtítulos están en `__UNIVERSAL_DATA_FOR_REHYDRATION__` → `webapp.video-detail.itemInfo.itemStruct`. `video.subtitleInfos[0].Url` es un WebVTT; sirve para medir palabras por segundo.
