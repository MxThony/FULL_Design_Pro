#!/usr/bin/env python3
"""
Trata em lote vídeos baixados do Kling (sem marca d'água) para 1080x1920 (24 fps CFR)
com Color Grading 35mm Boutique unificado + cadeia de voz anti-IA (-14 LUFS) + WAV 48 kHz separado.

Uso:
  python3 tratar_lote_kling_1080p.py --origem /caminho/DOWLOAD_KLING --destino /caminho/POS_KLING_EDICAO
"""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

VIDEO_EXTENSIONS = {".mov", ".mp4", ".mkv"}

# Color grading 35mm limpo, claro e neutro (sem vinheta escura, reduz excesso de amarelo) + upscale 1080x1920 zero crop
VF_BOUTIQUE_35MM = (
    "scale=1080:1920:flags=lanczos,"
    "unsharp=5:5:0.35:3:3:0.0,"
    "eq=brightness=0.025:contrast=1.01:gamma=1.06:saturation=0.92,"
    "colorbalance=rm=-0.035:gm=-0.01:bm=0.045:rh=-0.025:gh=0.0:bh=0.035,"
    "noise=c0s=1.8:c0f=t+u"
)

# Cadeia de voz anti-IA (remove aspereza sintética + calor vocal + micro-ambiência + -14 LUFS)
AF_VOZ_ANTI_IA = (
    "highpass=f=85,"
    "equalizer=f=180:t=q:w=1.2:g=2.5,"
    "equalizer=f=3400:t=q:w=1.8:g=-2.5,"
    "equalizer=f=6000:t=q:w=1.5:g=-3.5,"
    "lowpass=f=10800,"
    "aecho=0.8:0.88:18:0.08,"
    "loudnorm=I=-14:TP=-1.5:LRA=9"
)


def run_cmd(cmd: list[str]) -> None:
    env = os.environ.copy()
    env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"
    subprocess.run(cmd, check=True, env=env)


def has_audio_stream(video_path: Path) -> bool:
    env = os.environ.copy()
    env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        env=env,
    )
    return "audio" in res.stdout


def is_broll(filename: str) -> bool:
    lower = filename.lower()
    return any(k in lower for k in ["broll", "cafe", "café", "cidade", "escritorio", "escritório"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Tratamento 1080p Boutique + Voz Anti-IA para lote Kling.")
    parser.add_argument("--origem", required=True, help="Pasta com os brutos baixados do Kling (sem watermark).")
    parser.add_argument("--destino", required=True, help="Pasta raiz POS_KLING_EDICAO.")
    parser.add_argument("--forcar-broll-mudo", action="store_true", default=True, help="Exporta B-rolls sem áudio.")
    args = parser.parse_args()

    origem = Path(args.origem)
    destino = Path(args.destino)
    dir_brutos = destino / "01_BRUTOS_KLING"
    dir_tratados = destino / "02_TRATADOS_1080P"
    dir_audio = destino / "03_AUDIO_SEPARADO"
    dir_export = destino / "04_EXPORT_FINAL"

    for d in [dir_brutos, dir_tratados, dir_audio, dir_export]:
        d.mkdir(parents=True, exist_ok=True)

    arquivos = sorted(
        p for p in origem.iterdir()
        if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS and not p.name.startswith(".")
    )

    if not arquivos:
        print(f"Nenhum vídeo encontrado em {origem}")
        return

    for idx, src in enumerate(arquivos, start=1):
        stem = src.stem.replace(" ", "_")
        bruto_copy = dir_brutos / f"{idx:02d}_{stem}_bruto{src.suffix.lower()}"
        out_mp4 = dir_tratados / f"{idx:02d}_{stem}_1080p_boutique.mp4"
        out_wav = dir_audio / f"{idx:02d}_{stem}_voz_tratada.wav"

        if not bruto_copy.exists():
            shutil.copy2(src, bruto_copy)

        broll = args.forcar_broll_mudo and is_broll(src.name)
        com_audio = has_audio_stream(src) and not broll

        print(f"[{idx}/{len(arquivos)}] Tratando {src.name} ({'B-roll mudo' if broll else 'Fala + Voz Anti-IA'})...", flush=True)

        cmd_vid = [
            "ffmpeg", "-y", "-i", str(src),
            "-vf", VF_BOUTIQUE_35MM,
            "-r", "24",
            "-c:v", "libx264", "-crf", "17", "-preset", "slow",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        ]

        if com_audio:
            cmd_vid += ["-af", AF_VOZ_ANTI_IA, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2"]
        else:
            cmd_vid += ["-an"]

        cmd_vid.append(str(out_mp4))
        run_cmd(cmd_vid)

        if com_audio:
            cmd_wav = [
                "ffmpeg", "-y", "-i", str(src),
                "-vn", "-af", AF_VOZ_ANTI_IA,
                "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
                str(out_wav),
            ]
            run_cmd(cmd_wav)

    print("Lote concluído com sucesso em:", destino, flush=True)


if __name__ == "__main__":
    main()
