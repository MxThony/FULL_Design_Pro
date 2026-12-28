#!/usr/bin/env python3
"""
Gera overlay de legenda dinâmica estilo Curvo Branding (Geist + Reflow real sem sobreposição)
em vídeo transparente (ProRes 4444 .mov) pronto para compor sobre qualquer Reel 1080x1920 a 24fps.

Formato esperado do JSON de entrada (--palavras):
[
  {"word": "Uma", "start": 1.65, "end": 1.85},
  {"word": "identidade", "start": 1.85, "end": 2.35},
  ...
]

Uso:
  python3 gerar_legenda_reflow_geist.py --palavras timestamps.json --duracao 28.5 --saida legenda_overlay.mov
"""

import argparse
import json
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT = 1080, 1920
FPS = 24
SAFE_Y = 1390  # Centro vertical seguro no Instagram Reels (1350-1440px)
MARGIN_LEFT = 135
MARGIN_RIGHT = 145
MAX_LINE_WIDTH = WIDTH - MARGIN_LEFT - MARGIN_RIGHT

PREPOSICOES_ORFA = {"de", "da", "do", "das", "dos", "por", "para", "com", "em", "no", "na", "e", "o", "a", "um", "uma", "que"}


def find_font(candidates: list[str], fallback: str = "/System/Library/Fonts/Helvetica.ttc") -> str:
    for c in candidates:
        p = Path(os.path.expanduser(c))
        if p.exists():
            return str(p)
    return fallback


def group_words(words: list[dict], max_words: int = 3) -> list[list[dict]]:
    """Agrupa em blocos curtos (~3 palavras) evitando preposição/artigo órfão no fim da linha."""
    groups: list[list[dict]] = []
    buf: list[dict] = []
    for w in words:
        buf.append(w)
        clean = w["word"].strip(".,?!;:\"'").lower()
        ends_sentence = any(w["word"].endswith(ch) for ch in [".", "?", "!"])
        if ends_sentence or (len(buf) >= max_words and clean not in PREPOSICOES_ORFA) or len(buf) >= max_words + 1:
            groups.append(buf)
            buf = []
    if buf:
        groups.append(buf)
    return groups


def render_frame(
    group: list[dict] | None,
    t: float,
    font_regular: ImageFont.FreeTypeFont,
    font_bold: ImageFont.FreeTypeFont,
) -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    if not group:
        return img

    shadow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw_shadow = ImageDraw.Draw(shadow_layer)
    draw = ImageDraw.Draw(img)

    # Mede largura real de cada palavra no frame atual (REFLOW REAL — zero sobreposição)
    space_w = int(font_regular.getlength(" ")) + 6
    items = []
    total_w = 0
    for idx, w in enumerate(group):
        active = w["start"] <= t <= w["end"]
        font = font_bold if active else font_regular
        text = w["word"]
        w_len = font.getlength(text)
        items.append((text, font, active, w_len))
        total_w += w_len + (space_w if idx > 0 else 0)

    # Centraliza dentro da Safe Zone respeitando margens laterais
    x = MARGIN_LEFT + (MAX_LINE_WIDTH - total_w) / 2.0

    for text, font, active, w_len in items:
        color = (255, 255, 255, 255) if active else (246, 246, 244, 198)
        y_offset = -3 if active else 0
        # Sombra difusa ultra-suave (estilo boutique, sem contorno grosso)
        draw_shadow.text((x, SAFE_Y + y_offset + 2), text, font=font, fill=(10, 10, 10, 95), anchor="lm")
        draw.text((x, SAFE_Y + y_offset), text, font=font, fill=color, anchor="lm")
        x += w_len + space_w

    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))
    return Image.alpha_composite(shadow_layer, img)


def main() -> None:
    parser = argparse.ArgumentParser(description="Renderiza legenda dinâmica Geist com reflow em ProRes 4444.")
    parser.add_argument("--palavras", required=True, help="JSON com lista de {word, start, end}.")
    parser.add_argument("--duracao", type=float, required=True, help="Duração total em segundos.")
    parser.add_argument("--saida", required=True, help="Arquivo de saída .mov (ProRes 4444 com alpha).")
    args = parser.parse_args()

    words = json.loads(Path(args.palavras).read_text(encoding="utf-8"))
    groups = group_words(words, max_words=3)

    regular_path = find_font([
        "~/Library/Fonts/Geist-Regular.ttf",
        "~/Library/Fonts/Geist-Light.ttf",
        "/Library/Fonts/Geist-Regular.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ])
    bold_path = find_font([
        "~/Library/Fonts/Geist-Bold.ttf",
        "~/Library/Fonts/Geist-SemiBold.ttf",
        "/Library/Fonts/Geist-Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ])

    font_regular = ImageFont.truetype(regular_path, 48)
    font_bold = ImageFont.truetype(bold_path, 54)  # ~1.125x com reflow automático

    total_frames = int(round(args.duracao * FPS))
    env = os.environ.copy()
    env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"

    proc = subprocess.Popen(
        [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
            "-i", "-",
            "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
            args.saida,
        ],
        stdin=subprocess.PIPE,
        env=env,
    )

    assert proc.stdin is not None
    for f in range(total_frames):
        t = f / FPS
        active_group = None
        for g in groups:
            if g[0]["start"] - 0.08 <= t <= g[-1]["end"] + 0.12:
                active_group = g
                break
        frame_img = render_frame(active_group, t, font_regular, font_bold)
        proc.stdin.write(frame_img.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg falhou com código {proc.returncode}")
    print(f"Overlay de legenda Geist salvo em: {args.saida}", flush=True)


if __name__ == "__main__":
    main()
