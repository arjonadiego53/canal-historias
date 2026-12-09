"""Genera un video completo a partir de un archivo de escenas.

Uso:
    python -m pipeline.make_video escenas/01-no-tengo-boca.json
    TTS_PROVIDER=silent IMAGE_PROVIDER=placeholder python -m pipeline.make_video escenas/01-no-tengo-boca.json  # prueba sin gastar

Salida en output/<id>/: video.mp4, portada.jpg, post.json (textos por red) y costo.json.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import captions, images, qa, render, tts
from .config import ROOT, Config


def expand(prompt: str, personajes: dict) -> str:
    for k, v in personajes.items():
        prompt = prompt.replace("{" + k + "}", v)
    return prompt


def con_afiliado(descripcion: str, vid: str) -> str:
    """Agrega el link de afiliado (afiliados/links.json) y el aviso, si la historia tiene url."""
    archivo = ROOT / "afiliados" / "links.json"
    if not archivo.exists():
        return descripcion
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    link = datos.get("links", {}).get(vid, {})
    if not link.get("url") or link["url"] in descripcion:
        return descripcion
    return f"{descripcion}\n🛒 {link['producto']}: {link['url']}\n{datos.get('aviso', '')}".rstrip()


def cover(cfg: Config, img: Path, title: str, out: Path):
    im = Image.open(img).convert("RGB").resize(cfg.size)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 92 if cfg.formato == "short" else 72)
    except OSError:
        f = ImageFont.load_default()
    text = "\n".join(textwrap.wrap(title.upper(), 16 if cfg.formato == "short" else 28))
    w, h = cfg.size
    d.multiline_text((w // 2, int(h * 0.42)), text, font=f, fill="white", anchor="mm", align="center",
                     stroke_width=8, stroke_fill="black")
    im.save(out, quality=92)


def render_ffmpeg(cfg, escenas, voces, imgs, clips, outdir, work) -> float:
    # escenas de video con la duración de su narración + pausa
    segs, all_words, t = [], [], 0.0
    for i, ((audio, words, dur), img) in enumerate(zip(voces, imgs)):
        seconds = dur + cfg.pause
        seg = work / f"seg_{i:02d}.mp4"
        render.scene_clip(cfg, img, seconds, escenas[i].get("movimiento", "zoom_in"), seg, clips[i])
        segs.append(seg)
        all_words += [{"w": w["w"], "start": t + w["start"], "end": t + w["end"]} for w in words]
        t += seconds

    render.concat(segs, work / "mudo.mp4", work)
    render.voice_track(cfg, [v[0] for v in voces], work / "voz.wav", work)
    captions.build_ass(cfg, all_words, work / "subs.ass")
    render.final(cfg, work / "mudo.mp4", work / "voz.wav", work / "subs.ass", outdir / "video.mp4")
    return t

def cargar_dibujo(valor):
    """El dibujo puede venir dentro del JSON o como ruta a un .svg (ej. dibujos/01-no-tengo-boca/00.svg)."""
    if not valor:
        return None
    if valor.strip().endswith(".svg") and not valor.lstrip().startswith("<"):
        return (ROOT / valor).read_text(encoding="utf-8")
    return valor


def render_remotion(cfg, spec, escenas, voces, imgs, clips, outdir, work) -> float:
    """Arma props.json y deja que Remotion (carpeta video/) haga el montaje."""
    vid = spec["id"]
    pub = ROOT / "video" / "public" / vid
    if pub.exists():
        shutil.rmtree(pub)
    pub.mkdir(parents=True)
    render.voice_track(cfg, [v[0] for v in voces], work / "voz.wav", work)
    render.run(["-i", str(work / "voz.wav"), "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "44100", str(pub / "voz.wav")])
    musicas = sorted(cfg.music_dir.glob("*.mp3")) if cfg.music_dir.exists() else []
    musica = None
    if musicas:
        import random
        # misma sonoridad que la voz (-14 LUFS); el volumen final lo pone MUSIC_VOLUME
        render.run(["-i", str(random.choice(musicas)), "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "44100",
                    "-b:a", "160k", str(pub / "musica.mp3")])
        musica = f"{vid}/musica.mp3"
    props_escenas, palabras, t = [], [], 0.0
    animado = spec.get("_visual") == "animado"
    for i, ((audio, words, dur), img) in enumerate(zip(voces, imgs)):
        seconds = dur + cfg.pause
        imagen = None
        if img is not None:
            dst = pub / f"img_{i:02d}{img.suffix}"
            shutil.copy(img, dst)
            imagen = f"{vid}/{dst.name}"
        clip = None
        if clips[i] and clips[i].exists():
            shutil.copy(clips[i], pub / f"clip_{i:02d}.mp4")
            clip = f"{vid}/clip_{i:02d}.mp4"
        props_escenas.append({"imagen": imagen, "clip": clip, "inicio": round(t, 3),
                              "duracion": round(seconds, 3), "movimiento": escenas[i].get("movimiento", "zoom_in"),
                              "dibujo": cargar_dibujo(escenas[i].get("dibujo")),
                              "titulo": escenas[i].get("titulo"), "seccion": escenas[i].get("seccion")})
        palabras += [{"w": w["w"], "start": round(t + w["start"], 3), "end": round(t + w["end"], 3)} for w in words]
        t += seconds
    props = {"titulo": spec["titulo"], "gancho": spec.get("gancho", spec["titulo"]), "formato": cfg.formato,
             "visual": "animado" if animado else "imagenes",
             "audio": f"{vid}/voz.wav", "musica": musica, "musicaVolumen": cfg.music_volume, "escenas": props_escenas, "palabras": palabras,
             "duracion": round(t + 0.5, 2)}
    props_file = work / "props.json"
    props_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    comp = "Animado" if animado else ("Short" if cfg.formato == "short" else "Largo")
    extra = [f"--props={props_file.resolve()}", "--log=error"]
    if os.getenv("REMOTION_BROWSER"):
        extra.append(f"--browser-executable={os.environ['REMOTION_BROWSER']}")
    subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, str((outdir / "video.mp4").resolve())] + extra,
                   check=True, cwd=ROOT / "video")
    if animado:  # la portada es un cuadro del propio video (titular + primer dibujo)
        subprocess.run(["npx", "remotion", "still", "src/index.ts", comp, str((outdir / "portada.jpg").resolve()),
                        "--frame=50", "--image-format=jpeg"] + extra, check=True, cwd=ROOT / "video")
    shutil.rmtree(pub)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("escenas", type=Path)
    ap.add_argument("--keep", action="store_true", help="no borrar archivos intermedios")
    args = ap.parse_args()

    spec = json.loads(args.escenas.read_text(encoding="utf-8"))
    control = qa.revisar(args.escenas)
    cfg = Config(formato=spec.get("formato", "short"))
    cuenta = qa.cuentas().get(spec.get("cuenta", "historias"), {})
    if cuenta.get("estilo") and not os.getenv("STYLE"):
        cfg.style = cuenta["estilo"]  # cada cuenta tiene su estilo visual
    if cuenta.get("voz_var") and os.getenv(cuenta["voz_var"]):
        cfg.elevenlabs_voice = os.getenv(cuenta["voz_var"])  # y su propia voz
    vid = spec["id"]
    outdir = ROOT / "output" / vid
    work = outdir / "work"
    work.mkdir(parents=True, exist_ok=True)

    escenas = spec["escenas"]
    textos = [e["texto"] for e in escenas]
    prompts = [expand(e.get("imagen", ""), spec.get("personajes", {})) for e in escenas]
    seed0 = int(hashlib.md5(vid.encode()).hexdigest()[:6], 16) % 100000

    print(f"▶ {vid}: {len(escenas)} escenas · voz={cfg.tts} · visual={spec.get('visual') or cuenta.get('visual', 'imagenes')} · imágenes={cfg.images}")
    voces = tts.narrate(cfg, textos, work)
    visual = spec.get("visual") or cuenta.get("visual", "imagenes")
    spec["_visual"] = visual
    if visual == "animado":
        # todo se dibuja con código en Remotion: no se generan imágenes ni se gasta cuota
        cfg.images, cfg.clips, cfg.renderer = "ninguna", False, "remotion"
        imgs = [None] * len(escenas)
    else:
        imgdir = ROOT / "cache" / "imagenes" / vid   # GitHub la guarda entre corridas (actions/cache)
        imgdir.mkdir(parents=True, exist_ok=True)
        imgs = images.make_images(cfg, prompts, imgdir)  # se guardan para no volver a pagarlas

    clips = [None] * len(escenas)
    n_clips = 0
    if cfg.clips and cfg.images == "fal":
        for i, e in enumerate(escenas):
            if e.get("clip_ia") and n_clips < 2:
                c = work / f"clip_{i:02d}.mp4"
                if not c.exists():
                    images.fal_clip(cfg, imgs[i], prompts[i], c)
                clips[i] = c
                n_clips += 1

    if cfg.renderer == "remotion":
        t = render_remotion(cfg, spec, escenas, voces, imgs, clips, outdir, work)
    else:
        t = render_ffmpeg(cfg, escenas, voces, imgs, clips, outdir, work)
    if imgs[0] is not None:
        cover(cfg, imgs[0], spec["titulo"], outdir / "portada.jpg")

    spec["descripcion"] = con_afiliado(spec["descripcion"], vid)
    caption = f"{spec['titulo']}\n\n{spec['descripcion']}\n\n{' '.join(spec['hashtags'])}"
    (outdir / "post.json").write_text(json.dumps({
        "id": vid,
        "cuenta": spec.get("cuenta", "historias"),
        "calidad": {"puntaje": control["puntaje"], "avisos": control["avisos"]},
        "titulo_youtube": spec["titulo"][:95] + " #shorts" if cfg.formato == "short" else spec["titulo"][:100],
        "texto_tiktok": caption[:2200],
        "texto_instagram": caption[:2200],
        "descripcion_youtube": f"{spec['descripcion']}\n\n{' '.join(spec['hashtags'])}",
        "duracion_s": round(t, 1),
        "etiqueta_ia": True,
        "verificar": spec.get("verificar", []),
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    chars = sum(len(x) for x in textos)
    costo = {
        "voz_usd": round(chars / 1000 * 0.08, 3) if cfg.tts == "elevenlabs" else 0,
        "imagenes_usd": round(len(imgs) * images.PRICE_IMAGE.get(cfg.fal_image_model, 0.05), 3)
        if cfg.images == "fal" else 0,
        "clips_usd": round(n_clips * images.PRICE_CLIP, 2),
    }
    costo["total_usd"] = round(sum(costo.values()), 3)
    (outdir / "costo.json").write_text(json.dumps(costo, indent=2))
    if not args.keep:
        shutil.rmtree(work)
    print(f"✓ {outdir / 'video.mp4'} · {t:.1f} s · costo aprox US${costo['total_usd']}")


if __name__ == "__main__":
    main()
