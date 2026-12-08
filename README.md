# canal-historias

Pipeline del canal **Abismo de Historias** (@abismodehistorias): historias de libros, videojuegos y mitos sin adaptación al cine, narradas con IA para TikTok, YouTube Shorts e Instagram Reels.

- Plan general: https://claude.ai/artifact/AZQPCum9ZiJxjkhLzGh7so
- Investigación: `Investigacion/canales-historias-ia/resumen.md`

## Carpetas

| Carpeta | Qué tiene |
| --- | --- |
| `docs/` | Biblia de estilo, nombres revisados, cómo funciona la automatización |
| `cuentas.json` | La red de cuentas por nicho (activa, en espera) |
| `historias/cola.json` | Las historias en orden de producción, con su cuenta |
| `guiones/` | Guiones escritos (Shorts y el primer video largo) |
| `escenas/` | Guiones ya divididos en escenas con prompt de imagen: lo que se renderiza |
| `pipeline/` | Código: voz, imágenes, control de calidad |
| `video/` | Plantilla de Remotion que arma el video (con skills de Remotion para Claude Code) |
| `.github/workflows/render.yml` | Renderiza en GitHub y publica el video como release |
| `afiliados/` | Plan de afiliados y `links.json` (un link por historia; el pipeline lo pone en la descripción) |
| `assets/music/` | Pon aquí música libre de derechos (.mp3); si está vacía, el video va sin música |

## Probar sin gastar

```bash
pip install -r requirements.txt   # y tener ffmpeg instalado
python -m pipeline.qa escenas/*.json   # control de calidad
TTS_PROVIDER=silent IMAGE_PROVIDER=placeholder python -m pipeline.make_video escenas/01-no-tengo-boca.json
```

## Producción real

Con los secretos configurados (ver `docs/automatizacion.md`), cada archivo nuevo en `escenas/` que llegue a `main` se renderiza solo. También se puede lanzar a mano en Actions › Renderizar video.

Costo aproximado de un Short de 16 escenas: voz ~US$0.20, imágenes ~US$0.10. Con 2 clips de video IA (`AI_CLIPS=1`): +US$0.70.
