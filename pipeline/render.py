"""Montaje con FFmpeg: movimiento por escena, unión, voz, música opcional y subtítulos."""
import random
import subprocess
from pathlib import Path

from .config import Config


def run(cmd: list[str], cwd: Path | None = None):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *cmd], check=True, cwd=cwd)


def _motion(kind: str, frames: int) -> str:
    p = f"(on/{frames})"
    center_x, center_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if kind == "zoom_out":
        return f"z='1.15-0.15*{p}':x='{center_x}':y='{center_y}'"
    if kind == "pan_right":
        return f"z='1.12':x='(iw-iw/zoom)*{p}':y='{center_y}'"
    if kind == "pan_left":
        return f"z='1.12':x='(iw-iw/zoom)*(1-{p})':y='{center_y}'"
    if kind == "pan_up":
        return f"z='1.12':x='{center_x}':y='(ih-ih/zoom)*(1-{p})'"
    return f"z='1+0.15*{p}':x='{center_x}':y='{center_y}'"  # zoom_in


def scene_clip(cfg: Config, image: Path, seconds: float, kind: str, out: Path, clip: Path | None = None):
    w, h = cfg.size
    frames = max(1, round(seconds * cfg.fps))
    fade = "fade=t=in:st=0:d=0.25"
    if clip and clip.exists():
        # clip de video IA: ajustar al tamaño y repetir/cortar a la duración de la escena
        run(["-stream_loop", "-1", "-i", str(clip), "-t", f"{seconds:.3f}",
             "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={cfg.fps},{fade},format=yuv420p",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)])
        return
    # escalar al doble antes de zoompan evita el temblor del movimiento
    vf = (f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2},"
          f"zoompan={_motion(kind, frames)}:d={frames}:s={w}x{h}:fps={cfg.fps},"
          f"vignette=PI/5,{fade},format=yuv420p")
    run(["-i", str(image), "-vf", vf, "-frames:v", str(frames),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)])


def concat(files: list[Path], out: Path, workdir: Path):
    lst = workdir / f"{out.stem}_list.txt"
    lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])


def voice_track(cfg: Config, audios: list[Path], out: Path, workdir: Path):
    """Une las voces con una pausa entre escenas."""
    pad = workdir / "pausa.wav"
    run(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{cfg.pause}", str(pad)])
    parts = []
    for a in audios:
        wav = a.with_suffix(".wav")
        run(["-i", str(a), "-ar", "44100", "-ac", "1", str(wav)])
        parts += [wav, pad]
    lst = workdir / "voz_list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "pcm_s16le", str(out)])


def final(cfg: Config, video: Path, voice: Path, ass: Path, out: Path):
    music = sorted(cfg.music_dir.glob("*.mp3")) if cfg.music_dir.exists() else []
    sub = f"subtitles={ass.name}"  # ruta relativa: ffmpeg corre dentro de la carpeta del .ass
    video, voice, out = video.resolve(), voice.resolve(), out.resolve()
    if music:
        track = random.choice(music).resolve()
        fc = (f"[2:a]volume=0.25,aloop=loop=-1:size=2e9[m];"
              f"[m][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
              f"[1:a][duck]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5[a];"
              f"[0:v]{sub}[v]")
        run(["-i", str(video), "-i", str(voice), "-i", str(track), "-filter_complex", fc,
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], cwd=ass.parent)
    else:
        run(["-i", str(video), "-i", str(voice), "-filter_complex",
             f"[0:v]{sub}[v];[1:a]loudnorm=I=-14:TP=-1.5[a]", "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", str(out)], cwd=ass.parent)
