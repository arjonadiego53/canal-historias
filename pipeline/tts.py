"""Voz: cada escena se narra por separado y devuelve (audio, palabras con tiempos)."""
import asyncio
import base64
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from .config import Config

Word = dict  # {"w": str, "start": float, "end": float}


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def _words_from_chars(chars, starts, ends) -> list[Word]:
    words, cur, s = [], "", None
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append({"w": cur, "start": s, "end": last_end})
                cur = ""
            continue
        if not cur:
            s = a
        cur += c
        last_end = b
    if cur:
        words.append({"w": cur, "start": s, "end": last_end})
    return words


def elevenlabs(cfg: Config, text: str, out: Path, prev: str = "", nxt: str = "") -> list[Word]:
    if not cfg.elevenlabs_key or not cfg.elevenlabs_voice:
        raise RuntimeError("Faltan ELEVENLABS_API_KEY o ELEVENLABS_VOICE_ID")
    url = (f"https://api.elevenlabs.io/v1/text-to-speech/{cfg.elevenlabs_voice}/with-timestamps"
           "?output_format=mp3_44100_128")
    body = {
        "text": text,
        "model_id": cfg.elevenlabs_model,
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.2, "speed": cfg.voice_speed},
        "previous_text": prev or None,
        "next_text": nxt or None,
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": cfg.elevenlabs_key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        detalle = e.read().decode(errors="replace")[:500]
        pista = {401: "la llave ELEVENLABS_API_KEY está mal o le faltan permisos de Text to Speech",
                 402: "tu plan de ElevenLabs no permite esta voz por API (las voces de la Voice Library piden plan de pago) o se acabaron los créditos",
                 404: "el ELEVENLABS_VOICE_ID no existe"}.get(e.code, "")
        raise RuntimeError(f"ElevenLabs respondió {e.code}: {pista}\n{detalle}") from None
    out.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data.get("alignment") or data.get("normalized_alignment")
    return _words_from_chars(al["characters"], al["character_start_times_seconds"],
                             al["character_end_times_seconds"])


def edge(cfg: Config, text: str, out: Path, **_) -> list[Word]:
    import edge_tts  # pip install edge-tts

    async def run():
        words = []
        com = edge_tts.Communicate(text, cfg.edge_voice, rate="-5%", boundary="WordBoundary")
        with open(out, "wb") as f:
            async for chunk in com.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    s = chunk["offset"] / 1e7
                    words.append({"w": chunk["text"], "start": s, "end": s + chunk["duration"] / 1e7})
        return words

    return asyncio.run(run())


def silent(cfg: Config, text: str, out: Path, **_) -> list[Word]:
    """Para pruebas sin llaves: silencio con la duración estimada (2.6 palabras/s)."""
    toks = text.split()
    per = 1 / 2.6
    dur = max(1.5, len(toks) * per)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=44100:cl=mono", "-t", f"{dur:.2f}", "-q:a", "4", str(out)], check=True)
    return [{"w": t, "start": i * per, "end": (i + 1) * per} for i, t in enumerate(toks)]


def acelerar(audio: Path, words: list[Word], tempo: float) -> list[Word]:
    """Acelera la narración sin cambiar el tono (atempo) y ajusta los tiempos de cada palabra."""
    tmp = audio.with_name(audio.stem + "_rapido" + audio.suffix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-filter:a", f"atempo={tempo}",
                    "-q:a", "2", str(tmp)], check=True)
    tmp.replace(audio)
    return [{"w": w["w"], "start": w["start"] / tempo, "end": w["end"] / tempo} for w in words]


PROVIDERS = {"elevenlabs": elevenlabs, "edge": edge, "silent": silent}


def narrate(cfg: Config, texts: list[str], workdir: Path) -> list[tuple[Path, list[Word], float]]:
    fn = PROVIDERS[cfg.tts]
    res = []
    for i, t in enumerate(texts):
        out = workdir / f"voz_{i:02d}.mp3"
        words = fn(cfg, t, out, prev=texts[i - 1] if i else "", nxt=texts[i + 1] if i + 1 < len(texts) else "")
        if cfg.tempo != 1 and cfg.tts != "silent":
            words = acelerar(out, words, cfg.tempo)
        res.append((out, words, duration(out)))
    return res
