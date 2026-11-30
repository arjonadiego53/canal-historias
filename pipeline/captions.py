"""Subtítulos palabra por palabra en formato ASS (grupos cortos que caben en pantalla, la palabra actual resaltada)."""
from pathlib import Path

from .config import Config


def _t(s: float) -> str:
    s = max(0, s)
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def _esc(w: str) -> str:
    return w.replace("{", "(").replace("}", ")").replace("\\", "")


# Ancho medio de una mayúscula en negritas (DejaVu Sans Bold) como fracción del tamaño de letra.
CHAR_EM = 0.72


def build_ass(cfg: Config, words: list[dict], out: Path, group: int = 3):
    w, h = cfg.size
    short = cfg.formato == "short"
    size = 86 if short else 58
    usable = w - 2 * 80 - 40  # márgenes laterales + contorno
    max_chars = int(usable / (size * CHAR_EM))  # ~13 letras por renglón en vertical
    margin_v = int(h * 0.30) if short else 70
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{cfg.font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    # agrupar cortando también en signos de puntuación
    groups, cur = [], []
    for wd in words:
        largo = sum(len(x["w"]) + 1 for x in cur) + len(wd["w"])
        if cur and largo > max_chars:  # no cabe: la palabra empieza grupo nuevo
            groups.append(cur)
            cur = []
        cur.append(wd)
        if len(cur) == group or wd["w"][-1:] in ".,;:?!…":
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for gi, g in enumerate(groups):
        g_end = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.4
        for i, wd in enumerate(g):
            start = wd["start"]
            end = g[i + 1]["start"] if i + 1 < len(g) else g_end
            n = sum(len(x["w"]) for x in g) + len(g) - 1
            fs = f"{{\\fs{int(size * max_chars / n)}}}" if n > max_chars else ""  # palabra sola muy larga: letra más chica
            txt = fs + " ".join(
                ("{\\c&H00D7FF&}" + _esc(x["w"].upper()) + "{\\c&HFFFFFF&}") if j == i else _esc(x["w"].upper())
                for j, x in enumerate(g))
            lines.append(f"Dialogue: 0,{_t(start)},{_t(end)},Cap,,0,0,0,,{txt}")
    out.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
