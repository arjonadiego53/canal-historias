"""Imágenes por escena (fal.ai o Cloudflare Workers AI gratis) y clips de video IA opcionales."""
import base64
import hashlib
import json
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .config import Config

# Precios aproximados para el tope de gasto (USD). Ajustar si cambia el modelo.
PRICE_IMAGE = {"fal-ai/flux/schnell": 0.006, "fal-ai/flux/dev": 0.05}
PRICE_CLIP = 0.35  # clip de 5 s


def _http(url, key, body=None, method="POST"):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Key {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def _queue(cfg: Config, model: str, body: dict) -> dict:
    """API de cola de fal: envía, espera y devuelve el resultado."""
    sub = _http(f"https://queue.fal.run/{model}", cfg.fal_key, body)
    status_url, resp_url = sub["status_url"], sub["response_url"]
    for _ in range(240):
        st = _http(status_url, cfg.fal_key, method="GET")
        if st.get("status") == "COMPLETED":
            return _http(resp_url, cfg.fal_key, method="GET")
        if st.get("status") in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal falló: {st}")
        time.sleep(3)
    raise TimeoutError("fal tardó demasiado")


def _download(url: str, out: Path):
    with urllib.request.urlopen(url, timeout=300) as r:
        out.write_bytes(r.read())


def fal_image(cfg: Config, prompt: str, out: Path, seed: int):
    if not cfg.fal_key:
        raise RuntimeError("Falta FAL_KEY")
    w, h = cfg.size
    res = _queue(cfg, cfg.fal_image_model, {
        "prompt": f"{prompt}, {cfg.style_suffix}",
        "image_size": {"width": w, "height": h},
        "num_images": 1, "seed": seed, "enable_safety_checker": True,
    })
    _download(res["images"][0]["url"], out)


def cloudflare_image(cfg: Config, prompt: str, out: Path, seed: int):
    """FLUX.1 schnell en Cloudflare Workers AI: entra en el plan gratis diario. Devuelve 1024x1024;
    Remotion la recorta al formato vertical, así que el sujeto debe ir al centro."""
    if not cfg.cf_account or not cfg.cf_token:
        raise RuntimeError("Faltan CLOUDFLARE_ACCOUNT_ID o CLOUDFLARE_API_TOKEN")
    url = (f"https://api.cloudflare.com/client/v4/accounts/{cfg.cf_account}"
           "/ai/run/@cf/black-forest-labs/flux-1-schnell")
    body = {"prompt": f"{prompt}, centered composition, {cfg.style_suffix}"[:2000], "steps": 8}  # este modelo no acepta seed
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {cfg.cf_token}", "Content-Type": "application/json"})
    for intento in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            detalle = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503) and intento < 2:
                time.sleep(5 * (intento + 1))
                continue
            raise RuntimeError(f"Cloudflare respondió {e.code}: {detalle}") from None
    img = data.get("result", {}).get("image")
    if not img:
        raise RuntimeError(f"Cloudflare no devolvió imagen: {str(data)[:300]}")
    out.write_bytes(base64.b64decode(img))


def placeholder(cfg: Config, prompt: str, out: Path, seed: int):
    """Imagen de prueba: degradado oscuro con el prompt, para probar el montaje sin gastar."""
    w, h = cfg.size
    hues = [(40, 10, 10), (10, 20, 40), (25, 25, 30), (35, 20, 5), (10, 30, 25)]
    base = hues[seed % len(hues)]
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(c * (0.4 + 1.6 * k)) for c in base))
    for i in range(6):
        r = 120 + 60 * i
        cx, cy = (seed * 137 + i * 211) % w, (seed * 89 + i * 307) % h
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 60, 40) if i % 2 else (90, 90, 110), width=4)
    img = img.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 34)
    except OSError:
        f = ImageFont.load_default()
    d.multiline_text((60, 120), "\n".join(textwrap.wrap(f"[escena {seed}] {prompt}", 48)), font=f,
                     fill=(220, 220, 220))
    img.save(out)


def fal_clip(cfg: Config, image: Path, prompt: str, out: Path):
    """Clip de 5 s a partir de la imagen de la escena (Kling vía fal). Probar antes de activar."""
    import base64
    data_uri = "data:image/png;base64," + base64.b64encode(image.read_bytes()).decode()
    res = _queue(cfg, cfg.fal_video_model, {"prompt": f"subtle cinematic motion, {prompt}",
                                             "image_url": data_uri, "duration": "5"})
    _download(res["video"]["url"], out)


# Palabras que disparan el filtro de contenido de los modelos gratis (Cloudflare marca NSFW con facilidad).
SUAVIZAR = ["body horror implied", "not graphic", "body horror", "horror", "starving", "starved", "gaunt",
            "ragged", "torn", "dirty", "sunken eyes", "like a spear", "spear", "blood", "bloody", "corpse",
            "dead", "torture", "tortured", "weapon", "knife", "gore", "naked", "skin", "tears", "despair"]


def suavizar(prompt: str) -> str:
    import re
    for w in SUAVIZAR:
        prompt = re.sub(rf"\b{re.escape(w)}\b", "", prompt, flags=re.I)
    prompt = re.sub(r"\s+,", ",", re.sub(r"\s{2,}", " ", prompt))
    prompt = re.sub(r"\b(with|and|like)\s*,", ",", prompt)
    return re.sub(r",(\s*,)+", ",", prompt).strip(" ,")


def make_images(cfg: Config, prompts: list[str], workdir: Path) -> list[Path]:
    fn = {"fal": fal_image, "cloudflare": cloudflare_image}.get(cfg.images, placeholder)
    cost = PRICE_IMAGE.get(cfg.fal_image_model, 0.05) * len(prompts) if cfg.images == "fal" else 0
    if cost > cfg.max_cost_usd:
        raise RuntimeError(f"Costo estimado US${cost:.2f} supera el tope US${cfg.max_cost_usd}")
    paths = []
    for i, p in enumerate(prompts):
        # el nombre depende del prompt, estilo y proveedor: si cambia el prompt, se vuelve a generar
        h = hashlib.md5(f"{cfg.images}|{cfg.style_suffix}|{p}".encode()).hexdigest()[:8]
        out = workdir / f"img_{i:02d}_{h}.png"
        if not out.exists():
            intentos = [p, suavizar(p), "dark cinematic atmosphere, mysterious empty place, dramatic red light, fog"]
            for n, prompt in enumerate(intentos):
                try:
                    fn(cfg, prompt, out, seed=1000 + i)
                    if n:
                        print(f"  ⚠ escena {i + 1}: el filtro bloqueó el prompt; se usó versión {'suavizada' if n == 1 else 'genérica'}")
                    break
                except RuntimeError as e:
                    if "NSFW" not in str(e) or n == len(intentos) - 1:
                        raise RuntimeError(f"Escena {i + 1}: {e}") from None
        paths.append(out)
    return paths
