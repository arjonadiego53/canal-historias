# Biblia de estilo

Claude lee este archivo antes de escribir cada guion. Si una regla choca con lo que pide una historia, gana la regla de originalidad.

## Identidad

- **Canal:** Abismo de Historias (@abismodehistorias en TikTok, YouTube e Instagram). Confirmado por Diego el 30-nov-2026.
- **Promesa:** historias de libros, videojuegos y mitos que el cine nunca adaptó, contadas y explicadas en español de México.
- **Narrador:** una sola voz, siempre la misma. Grave, calmada, con pausas antes de cada giro. Nunca grita.
- **Tono:** serio, curioso, un poco inquietante. Cero memes, cero "¡no vas a creer!".
- **Español:** neutro mexicano. "Ustedes", nunca "vosotros". Sin modismos regionales fuertes.

## Reglas de originalidad (protegen la monetización)

1. **30 % mínimo de análisis propio** en cada guion: qué significa, por qué el autor lo escribió así, qué dice de nosotros, comparación con otra obra o una pregunta abierta. Se marca en el guion con `[ANÁLISIS]`.
2. **Nunca leer texto literal** del libro o juego. Máximo una cita de menos de 15 palabras por video, entre comillas y con el autor.
3. **Cero material oficial:** ni portadas, ni pósters, ni arte, ni capturas, ni gameplay. Todo visual se genera con el estilo del canal. Los personajes se inspiran en la descripción del texto, no en el diseño oficial.
4. **Variar estructura.** Rotar las 4 estructuras de abajo; nunca 3 videos seguidos con la misma.
5. **Hechos verificados.** Antes de escribir, Claude arma una ficha (personajes, orden de eventos, nombres) y después revisa el guion contra ella. Lo que no se pueda verificar se marca con ⚠ y no se publica hasta confirmarlo.
6. **Etiquetas de IA:** activar "contenido alterado o sintético" en YouTube y la etiqueta de IA en TikTok cuando alguna imagen parezca una foto real.

## Formato

| Pieza | Short (TikTok, Reels, Shorts) | Video largo (YouTube) |
| --- | --- | --- |
| Duración | 65–90 s (más de 1 min para Creator Rewards) | 10–15 min |
| Palabras | 160–230 | 1,500–2,200 |
| Escenas | 1 imagen cada 3–4 s (18–28 imágenes) | 1 imagen cada 6–8 s (80–120) |
| Clips de video IA | 0–2 (gancho o giro) | 0–6 |
| Subtítulos | Grandes, palabra por palabra, centrados abajo del medio | Opcionales, más pequeños |
| Formato | 1080×1920 | 1920×1080 |

## Estructuras (rotarlas)

- **A. Mito roto:** gancho que contradice lo que la gente cree → la historia → por qué la creencia está mal [ANÁLISIS] → pregunta.
- **B. In medias res:** abrir en el momento más fuerte → "pero para entenderlo hay que volver al inicio" → historia → significado [ANÁLISIS] → pregunta.
- **C. Segunda persona:** "Eres..." Cuenta la historia como si le pasara al espectador → al final se revela quién eras → [ANÁLISIS].
- **D. Pregunta abierta:** una pregunta filosófica al inicio ("¿Y si la conciencia fuera un error?") → la historia como respuesta → [ANÁLISIS] → la pregunta regresa al espectador.

## Fórmulas de gancho (primeros 2 segundos)

- "[Personaje] NO [lo que todos creen]."
- "Lo peor que te puede pasar en [obra] no es [obvio]. Es [peor]."
- "En [año], [hecho imposible]."
- "Eres [personaje] y [situación límite]."
- "Este libro tiene [dato] y nadie se ha atrevido a llevarlo al cine."
- "[Algo pequeño o cotidiano] [hace algo] casi tan [extremo] como [referencia enorme]." (Camarón pistola de @desarmadoyoutube: 2.7M vistas.) El dato tiene que ser medible y estar en la ficha verificada.

En la descripción: 1 a 3 fuentes concretas y, si el video corrige un mito, una línea con ⚠️ que diga qué es falso.

## Cierre

- Una pregunta que se responda en comentarios ("¿Tú te quedarías en Omelas?").
- Si hay parte 2: "La parte 2 ya está en mi perfil" (solo si ya existe).
- Nada de "dale like y suscríbete" en los Shorts.

## Estilo visual

El estilo elegido se fija como sufijo en todos los prompts de imagen. Diego escoge uno de estos tres (pendiente):

1. **Óleo oscuro (recomendado):** `dark oil painting, chiaroscuro lighting, muted desaturated palette with a single accent color, volumetric fog, visible brush strokes, film grain, cinematic composition, vertical 9:16`
2. **Grabado cósmico:** `etching and ink illustration, cross-hatching, sepia and black, occult manuscript style, high contrast, subtle gold leaf accents, vertical 9:16`
3. **Cómic noir:** `graphic novel panel, heavy black shadows, limited palette of deep blue and blood red, bold ink lines, dramatic low angle, vertical 9:16`

Reglas de prompt:
- Nunca nombrar artistas vivos ni franquicias ("in the style of God of War").
- Describir al personaje por rasgos ("a pale bald warrior with red tattoos and ash-white skin"), no por nombre.
- Sin texto dentro de la imagen.
- Para un mismo personaje en varias escenas, usar la misma descripción exacta y una imagen de referencia.

## Voz

- Por defecto: ElevenLabs, voz masculina grave en español latino (Diego elige entre 5 muestras).
- Ajustes: stability 0.45, similarity 0.8, style 0.2, velocidad 0.95.
- Respaldo gratis para pruebas: Edge TTS `es-MX-JorgeNeural`.

## Descripción y hashtags

```
{título con gancho}

{2 líneas: de qué trata y qué pregunta deja}

📖 Obra: {título original} ({autor}, {año})
🛒 {link de afiliado cuando exista}

#{nicho} #{obra sin espacios} #historias #resumen #parati
```

- Máximo 5 hashtags. Uno de nicho (#terrorcosmico, #cienciaficcion, #lore, #mitologia), uno de la obra, y genéricos.
- Las palabras clave también van dichas en la narración y escritas en pantalla, porque TikTok las lee para la búsqueda.
