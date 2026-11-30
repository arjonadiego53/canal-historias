# Control de calidad (todas las cuentas)

La meta ya no es una cuenta, es una **red de cuentas por nicho**. Lo que mata una red así es bajar la calidad para subir el volumen: @archivo_scp pasó de ~13K a ~3K vistas medianas en un mes publicando 3 videos diarios. Por eso cada video pasa 3 filtros y ninguna cuenta publica más de lo que su calidad aguanta.

## Filtro 1: automático (`python -m pipeline.qa escenas/<id>.json`)

Corre antes de gastar un centavo en voz o imágenes. Si hay un BLOQUEO, GitHub no renderiza el video.

| Revisa | Bloquea si | Aviso si |
| --- | --- | --- |
| Duración estimada | menos de 62 s (Short) | más de 110 s |
| Análisis propio | menos de 30 % de las palabras | |
| Gancho | | más de 14 palabras |
| Cierre | | no termina en pregunta |
| Prompts de imagen | piden póster, logo, gameplay, arte oficial o una palabra de `prohibidos` | |
| Personajes | un `{clave}` que no existe | |
| Datos | queda algo con ⚠ en `verificar` | hay puntos para que Diego revise |
| Licencia | cuenta con fuente CC BY-SA sin "CC BY-SA 3.0", autor y link en la descripción | |
| Español | | "vosotros", "vuestro", "os lo…" |

Puntaje: 10 − 3 por bloqueo − 1 por aviso. Pasa con 7 o más y cero bloqueos. El puntaje y los avisos viajan en `post.json` y en la nota del borrador de Metricool.

## Filtro 2: Claude antes de dejar el borrador

1. Ficha de datos verificada contra fuentes; lo dudoso se quita.
2. La estructura (A/B/C/D) es distinta a la de los 2 videos anteriores **de esa cuenta**.
3. El gancho no repite la fórmula de los últimos 3 videos.
4. Revisa 4 cuadros del video (inicio, giro, final, portada): sin texto deforme, sin manos rotas, sin parecido a un diseño oficial.

## Filtro 3: Diego en Metricool (5 min por video)

Ver los primeros 5 segundos con sonido. Si no engancha, no se programa: se pide otro gancho.

## Ritmo máximo por cuenta

| Etapa de la cuenta | Videos por día |
| --- | --- |
| Primeras 4 semanas | 1 |
| Retención a 3 s > 70 % y mediana estable 4 semanas | hasta 2 |
| Nunca | 3 o más |

Si la mediana de vistas de las últimas 10 publicaciones cae más de 40 % contra las 10 anteriores, esa cuenta baja a 1 diario y se revisa el gancho antes de seguir.

## Puerta para abrir una cuenta nueva

Una cuenta nueva (ver `cuentas.json`) solo se abre cuando **todas** las activas cumplen durante 4 semanas seguidas:

- 90 % o más de sus videos pasan el filtro 1 a la primera.
- Retención a 3 s arriba de 70 % y mediana de vistas sin caer.
- La revisión diaria de Diego, sumando todas las cuentas, cabe en 20 minutos.

Cada cuenta nueva lleva su propio nicho, voz y estilo visual, para que YouTube y TikTok no las vean como plantillas repetidas.
