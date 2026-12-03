"""Guion -> voz.mp3 + palabras.json + tiempos.json (sin gastar tokens de Claude).

Uso:
  python scripts/voz.py <slug>                 voz con ElevenLabs (clave en .env)
  python scripts/voz.py <slug> --motor edge    voz gratis de prueba (edge-tts, no oficial)
  python scripts/voz.py --buscar-voces         voces en español de la biblioteca de ElevenLabs (con link de muestra)
  python scripts/voz.py --mis-voces            voces que ya tienes en tu cuenta (sus IDs van en ELEVENLABS_VOICE_ID)
  python scripts/voz.py --prueba               autoprueba sin internet
Velocidad: VOICE_SPEED en .env (o variable de entorno). ElevenLabs acepta 0.7–1.2.

Entrada: public/episodios/<slug>/guion.md
  - Las líneas "[ESCENA n]" (o "[ESCENA n | nota]") marcan dónde empieza cada escena.
  - Las líneas que empiezan con "#" o ">" no se leen en voz alta.
Salida (misma carpeta):
  voz.mp3       audio
  palabras.json lista de palabras con tiempos (formato Caption de @remotion/captions)
  tiempos.json  {"duracionMs", "escenas": [{"n", "inicioMs"}]}
"""
import argparse
import base64
import json
import os
import re
import sys
import array
import io
import urllib.error
import wave
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MARCA = re.compile(r"^\[ESCENA\s+(\d+)[^\]]*\]\s*$", re.I)


def leer_env():
    env = {}
    archivo = RAIZ / ".env"
    if archivo.exists():
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.strip().startswith("#"):
                k, v = linea.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return {**env, **{k: v for k, v in os.environ.items() if k.startswith("ELEVENLABS_") or k == "VOICE_SPEED"}}


def leer_guion(texto, con_caps=False):
    """Devuelve (texto_limpio, [(n_escena, offset_caracter)]) y, con con_caps, el set de escenas que abren capítulo."""
    partes, escenas, largo, caps = [], [], 0, set()
    for linea in texto.splitlines():
        s = linea.strip()
        m = MARCA.match(s)
        if m:
            escenas.append((int(m.group(1)), largo + (1 if partes else 0)))
            if re.search(r"\|\s*cap\b", s, re.I):
                caps.add(int(m.group(1)))
            continue
        if not s or s.startswith("#") or s.startswith(">"):
            continue
        if partes:
            largo += 1
        partes.append(s)
        largo += len(s)
    limpio = " ".join(partes)
    assert len(limpio) == largo
    return (limpio, escenas, caps) if con_caps else (limpio, escenas)


# Silencio (ms) después de cada frase según cómo termina: da tiempo al suspenso.
PAUSAS = {"…": 650, "?": 600, "!": 500, ".": 420, ":": 300}


def segmentar(texto, escenas, caps):
    """Corta el texto en un bloque por escena (dentro de la escena la voz fluye sola con la puntuación).
    Devuelve [(ini, fin, pausa_ms)]: el silencio va después del bloque, según cómo termina y si sigue capítulo."""
    cortes = {0, len(texto)}
    inicio_escena = {off: n for n, off in escenas}
    cortes |= set(inicio_escena) - {0}
    puntos = sorted(cortes)
    segs = []
    for a, b in zip(puntos, puntos[1:]):
        trozo = texto[a:b].rstrip()
        if not trozo:
            continue
        fin = a + len(trozo)
        ult = "…" if trozo.endswith("...") else trozo[-1]
        pausa = PAUSAS.get(ult, 200)
        if b in inicio_escena:
            pausa += 100 + (300 if inicio_escena[b] in caps else 0)
        segs.append((a, fin, pausa if b < len(texto) else 0))
    return segs


def palabras_desde_caracteres(chars, inicios, finales):
    """Agrupa los tiempos por carácter de ElevenLabs en palabras. Devuelve (palabras, indice_char->palabra)."""
    palabras, mapa, actual = [], [], None
    for i, c in enumerate(chars):
        if c.isspace():
            actual = None
            mapa.append(len(palabras))  # un espacio apunta a la palabra que sigue
            continue
        if actual is None:
            actual = {"text": c, "startMs": round(inicios[i] * 1000), "endMs": round(finales[i] * 1000)}
            palabras.append(actual)
        else:
            actual["text"] += c
            actual["endMs"] = round(finales[i] * 1000)
        mapa.append(len(palabras) - 1)
    return palabras, mapa


def a_captions(palabras):
    out = []
    for i, p in enumerate(palabras):
        out.append({
            "text": (" " if i else "") + p["text"],
            "startMs": p["startMs"],
            "endMs": max(p["endMs"], p["startMs"] + 1),
            "timestampMs": (p["startMs"] + p["endMs"]) // 2,
            "confidence": None,
        })
    return out


def tiempos_escenas(escenas, mapa, palabras):
    res = []
    for n, offset in escenas:
        idx = mapa[offset] if offset < len(mapa) else len(palabras) - 1
        idx = min(idx, len(palabras) - 1)
        res.append({"n": n, "inicioMs": 0 if not res else palabras[idx]["startMs"]})
    return res


class ErrorAPI(Exception):
    pass


def pedir(url, clave, datos=None, con_id=False):
    req = urllib.request.Request(url, data=json.dumps(datos).encode() if datos else None,
                                 headers={"xi-api-key": clave, "Content-Type": "application/json"},
                                 method="POST" if datos else "GET")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            cuerpo = json.loads(r.read())
            return (cuerpo, r.headers.get("request-id")) if con_id else cuerpo
    except urllib.error.HTTPError as e:
        msg = f"ElevenLabs respondió {e.code}: {e.read().decode(errors='ignore')[:400]}"
        if con_id:
            raise ErrorAPI(msg)
        sys.exit(msg)


HZ = 24000  # pcm_24000: disponible en todos los planes de pago


def recortar_silencio(pcm, umbral=500, antes=0.04, despues=0.08):
    """Quita el silencio que ElevenLabs deja al inicio y final de cada frase (deja un margen corto).
    Devuelve (pcm_recortado, segundos_recortados_al_inicio)."""
    m = array.array("h", pcm)
    sonoros = [i for i in range(0, len(m), 48) if abs(m[i]) > umbral]
    if not sonoros:
        return pcm, 0.0
    a = max(0, sonoros[0] - int(antes * HZ))
    b = min(len(m), sonoros[-1] + int(despues * HZ))
    return m[a:b].tobytes(), a / HZ


def voz_elevenlabs(texto, env, segmentos):
    """Genera frase por frase (con el texto de antes y después para que la entonación fluya)
    y mete silencios reales entre frases. Devuelve WAV."""
    clave = env.get("ELEVENLABS_API_KEY")
    if not clave:
        sys.exit("Falta ELEVENLABS_API_KEY (en .env, o usa scripts/voz_github.py).")
    voz = env.get("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB"
    ajustes = {
        # Menos estabilidad y más estilo = narración más viva y con emoción.
        "stability": float(env.get("VOICE_STABILITY", "0.4")),
        "similarity_boost": 0.85,
        "style": float(env.get("VOICE_STYLE", "0.3")),
        "use_speaker_boost": True,
        "speed": max(0.7, min(1.2, float(env.get("VOICE_SPEED", "1.05")))),
    }
    pcm = bytearray()
    ini_t, fin_t = [None] * len(texto), [None] * len(texto)
    t = 0.0
    modelo = env.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    ids = []  # request stitching: cada bloque continúa la actuación de los 3 anteriores
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=pcm_{HZ}"
    for a, b, pausa in segmentos:
        datos = {"text": texto[a:b], "model_id": modelo, "voice_settings": ajustes, "next_text": texto[b:b + 400]}
        if ids:
            datos["previous_request_ids"] = ids[-3:]
        else:
            datos["previous_text"] = texto[max(0, a - 400):a]
        try:
            r, rid = pedir(url, clave, datos, con_id=True)
        except ErrorAPI as e:
            if modelo == "eleven_multilingual_v2" or ids:
                sys.exit(str(e))
            print(f"{modelo} no disponible ({str(e)[:120]}); uso eleven_multilingual_v2")
            modelo = datos["model_id"] = "eleven_multilingual_v2"
            r, rid = pedir(url, clave, datos, con_id=True)
        if rid:
            ids.append(rid)
        trozo, recorte = recortar_silencio(base64.b64decode(r["audio_base64"]))
        al = r["alignment"]
        n = min(b - a, len(al["characters"]))
        dur = len(trozo) / (2 * HZ)
        for k in range(n):
            ini_t[a + k] = t + min(dur, max(0.0, al["character_start_times_seconds"][k] - recorte))
            fin_t[a + k] = t + min(dur, max(0.0, al["character_end_times_seconds"][k] - recorte))
        pcm += trozo
        t += len(trozo) / (2 * HZ)
        silencio = int(HZ * pausa / 1000)
        pcm += b"\x00\x00" * silencio
        t += silencio / HZ
    ultimo = 0.0  # espacios entre frases (y algún carácter sin tiempo) toman el último tiempo conocido
    for i in range(len(texto)):
        if ini_t[i] is None:
            ini_t[i] = fin_t[i] = ultimo
        ultimo = fin_t[i]
    palabras, mapa = palabras_desde_caracteres(list(texto), ini_t, fin_t)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes(bytes(pcm))
    print(f"Modelo: {modelo} · {len(ids)} bloques encadenados")
    return buf.getvalue(), palabras, mapa, t


def voz_edge(texto, voz, velocidad=1.0):
    import asyncio
    import edge_tts

    async def correr():
        audio, marcas = bytearray(), []
        async for parte in edge_tts.Communicate(texto, voz, rate=f"{round((velocidad - 1) * 100):+d}%", boundary="WordBoundary").stream():
            if parte["type"] == "audio":
                audio.extend(parte["data"])
            elif parte["type"] == "WordBoundary":
                marcas.append(parte)
        return bytes(audio), marcas

    audio, marcas = asyncio.run(correr())
    # Las palabras del guion conservan la puntuación; si el conteo no coincide se usa el texto de edge.
    tokens = [(m.start(), m.group()) for m in re.finditer(r"\S+", texto)]
    palabras, pos = [], 0
    for i, m in enumerate(marcas):
        if len(tokens) == len(marcas):
            pos, texto_p = tokens[i]
        else:
            encontrado = texto.find(m["text"], pos)
            pos, texto_p = (encontrado if encontrado >= 0 else pos), m["text"]
        ini = round(m["offset"] / 10000)
        palabras.append({"text": texto_p, "startMs": ini, "endMs": ini + round(m["duration"] / 10000), "char": pos})
    mapa, k = [], 0  # carácter -> primera palabra que empieza en o después de él
    for i in range(len(texto) + 1):
        while k < len(palabras) - 1 and palabras[k]["char"] < i:
            k += 1
        mapa.append(k)
    return audio, palabras, mapa, None


def generar(slug, motor, voz_edge_nombre):
    carpeta = RAIZ / "public" / "episodios" / slug
    guion = carpeta / "guion.md"
    if not guion.exists():
        sys.exit(f"No existe {guion}")
    texto, escenas, caps = leer_guion(guion.read_text(encoding="utf-8"), con_caps=True)
    if not escenas:
        escenas = [(1, 0)]
    print(f"{len(texto)} caracteres, {len(texto.split())} palabras, {len(escenas)} escenas. Motor: {motor}")
    if motor == "elevenlabs":
        segs = segmentar(texto, escenas, caps)
        print(f"{len(segs)} bloques (uno por escena)")
        audio, palabras, mapa, dur = voz_elevenlabs(texto, leer_env(), segs)
        archivo = "voz.wav"
    else:
        audio, palabras, mapa, _ = voz_edge(texto, voz_edge_nombre, float(leer_env().get("VOICE_SPEED", "1.08")))
        archivo = "voz.mp3"
    for viejo in ("voz.wav", "voz.mp3"):
        (carpeta / viejo).unlink(missing_ok=True)
    (carpeta / archivo).write_bytes(audio)
    caps_ = a_captions(palabras)
    (carpeta / "palabras.json").write_text(json.dumps(caps_, ensure_ascii=False, indent=1), encoding="utf-8")
    tiempos = {"duracionMs": caps_[-1]["endMs"] + 900, "motor": motor, "audio": archivo, "escenas": tiempos_escenas(escenas, mapa, palabras)}
    (carpeta / "tiempos.json").write_text(json.dumps(tiempos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Listo: {archivo} ({tiempos['duracionMs'] / 1000:.1f} s), {len(caps_)} palabras.")
    for e in tiempos["escenas"]:
        print(f"  escena {e['n']}: {e['inicioMs'] / 1000:.2f} s")


def buscar_voces(env):
    clave = env.get("ELEVENLABS_API_KEY") or sys.exit("Falta ELEVENLABS_API_KEY en .env")
    r = pedir("https://api.elevenlabs.io/v1/shared-voices?language=es&page_size=30&sort=usage_character_count_1y", clave)
    for v in r.get("voices", []):
        print(f"- {v.get('name')} | {v.get('gender')} | acento: {v.get('accent')} | uso: {v.get('use_case')}\n  voice_id: {v.get('voice_id')}\n  muestra: {v.get('preview_url')}")
    print("\nPara usar una: agrégala a 'My Voices' en elevenlabs.io y pon su voice_id en ELEVENLABS_VOICE_ID del .env")


def mis_voces(env):
    clave = env.get("ELEVENLABS_API_KEY") or sys.exit("Falta ELEVENLABS_API_KEY en .env")
    for v in pedir("https://api.elevenlabs.io/v1/voices", clave).get("voices", []):
        print(f"- {v['name']} | {v.get('labels', {})} | voice_id: {v['voice_id']}")


def prueba():
    t, esc = leer_guion("# titulo\n[ESCENA 1]\nHola mundo.\n> nota\n[ESCENA 2 | cap]\nAdiós, amigos.\n")
    assert t == "Hola mundo. Adiós, amigos." and esc == [(1, 0), (2, 12)], (t, esc)
    chars = list(t)
    ini = [i * 0.1 for i in range(len(chars))]
    fin = [i * 0.1 + 0.1 for i in range(len(chars))]
    pal, mapa = palabras_desde_caracteres(chars, ini, fin)
    assert [p["text"] for p in pal] == ["Hola", "mundo.", "Adiós,", "amigos."]
    assert tiempos_escenas(esc, mapa, pal) == [{"n": 1, "inicioMs": 0}, {"n": 2, "inicioMs": 1200}]
    caps = a_captions(pal)
    assert caps[1]["text"] == " mundo." and caps[0]["text"] == "Hola"
    t2, esc2, cap2 = leer_guion("[ESCENA 1]\nEsto pasa… y luego? Sí.\n[ESCENA 2 | cap 1 · Algo]\nFin.", con_caps=True)
    segs = segmentar(t2, esc2, cap2)
    assert [t2[a:b] for a, b, _ in segs] == ["Esto pasa… y luego? Sí.", "Fin."], segs
    assert [p for *_, p in segs] == [420 + 100 + 300, 0], segs
    tono = array.array("h", [0] * HZ + [3000, -3000] * (HZ // 2) + [0] * HZ).tobytes()
    rec, ini = recortar_silencio(tono)
    assert abs(ini - (1 - 0.04)) < 0.01 and abs(len(rec) / (2 * HZ) - (1 + 0.04 + 0.08)) < 0.01, (ini, len(rec))
    print("Autoprueba OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--motor", choices=["elevenlabs", "edge"], default="elevenlabs")
    ap.add_argument("--voz-edge", default="es-MX-JorgeNeural")
    ap.add_argument("--buscar-voces", action="store_true")
    ap.add_argument("--mis-voces", action="store_true")
    ap.add_argument("--prueba", action="store_true")
    a = ap.parse_args()
    if a.prueba:
        prueba()
    elif a.buscar_voces:
        buscar_voces(leer_env())
    elif a.mis_voces:
        mis_voces(leer_env())
    elif a.slug:
        generar(a.slug, a.motor, a.voz_edge)
    else:
        ap.print_help()
