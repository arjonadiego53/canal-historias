"""Configuración del pipeline. Todo sale de variables de entorno (secretos de GitHub)."""
import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Sufijos de estilo de docs/biblia-de-estilo.md. Diego elige uno con STYLE=oleo|grabado|noir.
STYLES = {
    "oleo": "dark oil painting, chiaroscuro lighting, muted desaturated palette with a single accent color, "
            "volumetric fog, visible brush strokes, film grain, cinematic composition",
    "grabado": "etching and ink illustration, cross-hatching, sepia and black, occult manuscript style, "
               "high contrast, subtle gold leaf accents",
    "noir": "graphic novel panel, heavy black shadows, limited palette of deep blue and blood red, "
            "bold ink lines, dramatic low angle",
}
NEGATIVE = "no text, no letters, no watermark, no logo"


@dataclass
class Config:
    formato: str = "short"                       # short (1080x1920) | largo (1920x1080)
    tts: str = os.getenv("TTS_PROVIDER", "elevenlabs")      # elevenlabs | edge | silent
    images: str = os.getenv("IMAGE_PROVIDER", "fal")        # fal | cloudflare | placeholder
    renderer: str = os.getenv("RENDERER", "remotion")       # remotion | ffmpeg
    clips: bool = os.getenv("AI_CLIPS", "0") == "1"         # clips de video IA en escenas con clip_ia
    style: str = os.getenv("STYLE", "oleo")
    elevenlabs_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    elevenlabs_voice: str = os.getenv("ELEVENLABS_VOICE_ID", "")
    elevenlabs_model: str = os.getenv("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    edge_voice: str = os.getenv("EDGE_VOICE", "es-MX-JorgeNeural")
    fal_key: str = os.getenv("FAL_KEY", "")
    cf_account: str = os.getenv("CLOUDFLARE_ACCOUNT_ID", "")
    cf_token: str = os.getenv("CLOUDFLARE_API_TOKEN", "")
    fal_image_model: str = os.getenv("FAL_IMAGE_MODEL", "fal-ai/flux/schnell")
    fal_video_model: str = os.getenv("FAL_VIDEO_MODEL", "fal-ai/kling-video/v2.5-turbo/pro/image-to-video")
    fps: int = 30
    pause: float = float(os.getenv("PAUSE", "0.08"))     # silencio entre escenas (s)
    # Ritmo de narración. Referencia (2-dic): ~3.2 palabras/s en TikTok. ElevenLabs acepta speed 0.7–1.2;
    # lo demás se acelera con atempo de FFmpeg (no cambia el tono de la voz).
    voice_speed: float = float(os.getenv("VOICE_SPEED", "1.15"))
    tempo: float = float(os.getenv("TEMPO", "1.1"))   # depende de la voz: con la voz de Diego (2-dic) 1.1 ≈ 3.2 palabras/s
    music_volume: float = float(os.getenv("MUSIC_VOLUME", "0.5"))  # música ~6-7 dB debajo de la voz, como la referencia
    max_cost_usd: float = float(os.getenv("MAX_COST_USD", "3"))   # tope de gasto por video
    font: str = os.getenv("CAPTION_FONT", "DejaVu Sans")
    music_dir: Path = field(default_factory=lambda: ROOT / "assets" / "music")

    @property
    def size(self) -> tuple[int, int]:
        return (1080, 1920) if self.formato == "short" else (1920, 1080)

    @property
    def style_suffix(self) -> str:
        aspect = "vertical 9:16" if self.formato == "short" else "widescreen 16:9"
        return f"{STYLES.get(self.style, STYLES['oleo'])}, {aspect}, {NEGATIVE}"
