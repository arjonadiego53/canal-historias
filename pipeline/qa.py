"""Control de calidad automático de un archivo de escenas, antes de gastar en voz e imágenes.

Uso:
    python -m pipeline.qa escenas/01-no-tengo-boca.json [más archivos...]

Sale con código 1 si algún archivo tiene un BLOQUEO (no se renderiza).
Los AVISOS no bloquean, pero quedan en el reporte y en post.json para que Diego los vea.
Reglas: docs/control-de-calidad.md y docs/biblia-de-estilo.md.
"""
import json
import re
import sys
from pathlib import Path

from .config import ROOT

PALABRAS_POR_SEG = 3.0        # ritmo de la referencia de Diego (2-dic: 292 palabras en 91 s); speed 1.15 × atempo 1.3
RANGO_SHORT = (62, 110)       # segundos: >1 min para Creator Rewards, <110 s para no perder retención
RANGO_LARGO = (540, 1080)
MIN_ANALISIS = 0.30
PROHIBIDO_IMAGEN = ["poster", "official art", "screenshot", "gameplay", "logo", "cover art", "movie still"]
PROHIBIDO_TEXTO = [r"\bvosotros\b", r"\bvuestr[oa]s?\b", r"\bos (lo|la|digo)\b", r"¡no vas a creer"]


def cuentas() -> dict:
    p = ROOT / "cuentas.json"
    return {c["id"]: c for c in json.loads(p.read_text(encoding="utf-8"))["cuentas"]} if p.exists() else {}


def revisar(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"))
    bloqueos, avisos = [], []
    escenas = spec.get("escenas", [])
    formato = spec.get("formato", "short")
    palabras = [len(e["texto"].split()) for e in escenas]
    total = sum(palabras) or 1
    seg = total / PALABRAS_POR_SEG

    lo, hi = RANGO_SHORT if formato == "short" else RANGO_LARGO
    if seg < lo:
        bloqueos.append(f"Dura ~{seg:.0f} s; el mínimo es {lo} s (Creator Rewards pide más de 1 min).")
    elif seg > hi:
        avisos.append(f"Dura ~{seg:.0f} s; arriba de {hi} s la retención cae. Recortar.")

    analisis = sum(p for p, e in zip(palabras, escenas) if e.get("analisis")) / total
    if analisis < MIN_ANALISIS:
        bloqueos.append(f"Análisis propio {analisis:.0%}; mínimo {MIN_ANALISIS:.0%} (marca \"analisis\": true en esas escenas).")

    if escenas and palabras[0] > 14:
        avisos.append(f"El gancho tiene {palabras[0]} palabras; debe leerse en 2–3 s (máx. 14).")
    if escenas and not escenas[-1]["texto"].rstrip().endswith("?"):
        avisos.append("El cierre no termina en pregunta al público.")
    if formato == "short" and not 14 <= len(escenas) <= 30:
        avisos.append(f"{len(escenas)} escenas; lo sano es 14–30 (una imagen cada 3–4 s).")

    personajes = spec.get("personajes", {})
    for i, e in enumerate(escenas, 1):
        for k in re.findall(r"\{(\w+)\}", e.get("imagen", "")):
            if k not in personajes:
                bloqueos.append(f"Escena {i}: el prompt usa {{{k}}} pero no está en personajes.")
        low = e.get("imagen", "").lower()
        for w in PROHIBIDO_IMAGEN + [x.lower() for x in spec.get("prohibidos", [])]:
            if w in low:
                bloqueos.append(f"Escena {i}: el prompt de imagen menciona \"{w}\" (nada de material oficial ni marcas).")
        txt = e["texto"].lower()
        for w in PROHIBIDO_TEXTO:
            if re.search(w, txt):
                avisos.append(f"Escena {i}: \"{w}\" (de España) no va con el español de México del canal.")

    cuenta_cfg = cuentas().get(spec.get("cuenta", "historias"), {})
    if (spec.get("visual") or cuenta_cfg.get("visual")) == "animado":
        import xml.etree.ElementTree as ET
        for i, e in enumerate(escenas, 1):
            d = e.get("dibujo")
            if not d:
                bloqueos.append(f"Escena {i}: formato animado sin \"dibujo\" (SVG).")
                continue
            try:
                txt = (ROOT / d).read_text(encoding="utf-8") if d.strip().endswith(".svg") and not d.lstrip().startswith("<") else d
                raiz = ET.fromstring(txt)
                if "1080" not in (raiz.get("viewBox") or ""):
                    avisos.append(f"Escena {i}: el SVG debería usar viewBox=\"0 0 1080 1080\".")
                if not raiz.findall(".//*[@data-a]"):
                    avisos.append(f"Escena {i}: el dibujo no tiene nada animado (data-a).")
            except FileNotFoundError:
                bloqueos.append(f"Escena {i}: no existe el archivo {d}.")
            except ET.ParseError as err:
                bloqueos.append(f"Escena {i}: el SVG está mal formado ({err}).")

    pendientes = [v for v in spec.get("verificar", []) if "⚠" in v]
    if pendientes:
        bloqueos.append(f"{len(pendientes)} dato(s) con ⚠ sin confirmar en \"verificar\".")
    elif spec.get("verificar"):
        avisos.append(f"{len(spec['verificar'])} punto(s) para que Diego revise (van en la nota del borrador).")

    cuenta = cuentas().get(spec.get("cuenta", "historias"))
    if cuenta is None:
        bloqueos.append(f"La cuenta \"{spec.get('cuenta')}\" no existe en cuentas.json.")
    elif cuenta.get("licencia_fuente") and "CC BY-SA" not in spec.get("descripcion", ""):
        bloqueos.append("Fuente con licencia CC BY-SA: la descripción debe citar autor, link y \"CC BY-SA 3.0\".")
    if "Obra:" not in spec.get("descripcion", "") and not (cuenta or {}).get("licencia_fuente"):
        avisos.append("La descripción no cita la obra y el autor (📖 Obra: …).")

    puntos = max(0, 10 - 3 * len(bloqueos) - len(avisos))
    return {"archivo": str(path), "id": spec.get("id"), "cuenta": spec.get("cuenta", "historias"),
            "duracion_estimada_s": round(seg), "analisis": round(analisis, 2), "puntaje": puntos,
            "bloqueos": bloqueos, "avisos": avisos, "aprobado": not bloqueos and puntos >= 7}


def main():
    ok = True
    for a in sys.argv[1:]:
        r = revisar(Path(a))
        ok &= r["aprobado"]
        print(f"{'✓' if r['aprobado'] else '✗'} {r['id']} · {r['puntaje']}/10 · ~{r['duracion_estimada_s']} s · análisis {r['analisis']:.0%}")
        for b in r["bloqueos"]:
            print(f"   BLOQUEO: {b}")
        for w in r["avisos"]:
            print(f"   aviso: {w}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
