#!/usr/bin/env python3
"""Pos-producao local padronizada para entregas de video IA.

Aplica film grain sutil, LUT .cube opcional, padroniza 24fps / yuv420p / bt709
(h264_videotoolbox no macOS quando disponivel, fallback libx264), faz mux da
trilha de audio normalizada em -14 LUFS, imprime relatorio real de ffprobe +
ebur128 e opcionalmente exporta um arquivo .edl simples para o Premiere Pro.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(
            f"Binario obrigatorio nao encontrado no PATH: {name}. "
            "Instale com 'brew install ffmpeg'."
        )
    return path


def has_videotoolbox(ffmpeg_bin: str) -> bool:
    res = subprocess.run([ffmpeg_bin, "-hide_banner", "-encoders"], capture_output=True, text=True)
    return "h264_videotoolbox" in res.stdout


def probe_duration(ffprobe_bin: str, media_path: Path) -> float:
    res = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def sec_to_tc(seconds: float, fps: int = 24) -> str:
    total_frames = max(0, int(round(seconds * fps)))
    ff = total_frames % fps
    total_sec = total_frames // fps
    ss = total_sec % 60
    mm = (total_sec // 60) % 60
    hh = total_sec // 3600
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def write_simple_edl(clips: list[Path], ffprobe_bin: str, edl_path: Path, fps: int = 24) -> None:
    lines = [f"TITLE: {edl_path.stem}", "FCM: NON-DROP FRAME", ""]
    rec_cursor = 0.0
    for idx, clip in enumerate(clips, start=1):
        dur = probe_duration(ffprobe_bin, clip)
        src_in = sec_to_tc(0.0, fps)
        src_out = sec_to_tc(dur, fps)
        rec_in = sec_to_tc(rec_cursor, fps)
        rec_out = sec_to_tc(rec_cursor + dur, fps)
        rec_cursor += dur
        reel = f"AX{idx:02d}"
        lines.append(f"{idx:03d}  {reel:<8} V     C        {src_in} {src_out} {rec_in} {rec_out}")
        lines.append(f"* FROM CLIP NAME: {clip.name}")
        lines.append("")
    edl_path.write_text("\n".join(lines), encoding="utf-8")


def collect_clips(clips_dir: str | None, clips_list: list[str] | None) -> list[Path]:
    found: list[Path] = []
    if clips_dir:
        d = Path(clips_dir).expanduser().resolve()
        if not d.is_dir():
            raise FileNotFoundError(f"Diretorio --clips-dir nao encontrado: {d}")
        for ext in ("*.mp4", "*.mov", "*.mkv"):
            found.extend(sorted(d.glob(ext)))
    if clips_list:
        for item in clips_list:
            p = Path(item).expanduser().resolve()
            if not p.is_file():
                raise FileNotFoundError(f"Clipe nao encontrado: {p}")
            found.append(p)
    if not found:
        raise ValueError("Forneca --clips-dir ou --clips com pelo menos um arquivo de video.")
    return found


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Aplica film grain, LUT opcional, 24fps bt709, mux -14 LUFS e exporta EDL opcional."
    )
    parser.add_argument("--clips-dir", default=None, help="Pasta com takes em ordem alfabetica (.mp4/.mov).")
    parser.add_argument("--clips", nargs="*", default=None, help="Lista explicita de clipes de video.")
    parser.add_argument("--audio", required=True, help="Trilha de audio final (.wav ou .mp3).")
    parser.add_argument("--out", required=True, help="Arquivo MP4 final (ex.: Entregaveis/corte_bruto.mp4).")
    parser.add_argument("--grain", type=int, default=8, help="Intensidade de film grain (0 a 30, padrao: 8).")
    parser.add_argument("--lut", default=None, help="Caminho opcional de LUT .cube.")
    parser.add_argument("--fps", type=int, default=24, help="FPS de saida padronizado (padrao: 24).")
    parser.add_argument("--export-edl", action="store_true", help="Gera arquivo .edl simples ao lado do MP4 para o Premiere Pro.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        ffmpeg_bin = require_binary("ffmpeg")
        ffprobe_bin = require_binary("ffprobe")
        clips = collect_clips(args.clips_dir, args.clips)
        audio_path = Path(args.audio).expanduser().resolve()
        if not audio_path.is_file():
            raise FileNotFoundError(f"Arquivo de audio nao encontrado: {audio_path}")

        lut_path: Path | None = None
        if args.lut:
            lut_path = Path(args.lut).expanduser().resolve()
            if not lut_path.is_file():
                raise FileNotFoundError(f"Arquivo LUT nao encontrado: {lut_path}")

        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        vf_parts = [f"fps={args.fps}", "format=yuv420p"]
        if lut_path:
            escaped_lut = str(lut_path).replace("\\", "/").replace(":", "\\:")
            vf_parts.append(f"lut3d=file='{escaped_lut}'")
        if args.grain > 0:
            vf_parts.append(f"noise=alls={args.grain}:allf=t+u")
        vf_chain = ",".join(vf_parts)

        use_vt = has_videotoolbox(ffmpeg_bin)
        vcodec_args = (
            ["-c:v", "h264_videotoolbox", "-b:v", "14M"]
            if use_vt
            else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            concat_file = Path(tmpdir) / "clips.txt"
            concat_lines = [f"file '{str(c).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'" for c in clips]
            concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

            cmd = [
                ffmpeg_bin,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-i",
                str(audio_path),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-vf",
                vf_chain,
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11",
                *vcodec_args,
                "-pix_fmt",
                "yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-movflags",
                "+faststart",
                "-shortest",
                str(out_path),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"FFmpeg falhou: {res.stderr.strip()}")

        edl_out: Path | None = None
        if args.export_edl:
            edl_out = out_path.with_suffix(".edl")
            write_simple_edl(clips, ffprobe_bin, edl_out, fps=args.fps)

        probe = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-show_entries",
                "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,color_space,sample_rate,channels",
                "-of",
                "json",
                str(out_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        ebur = subprocess.run(
            [
                ffmpeg_bin,
                "-hide_banner",
                "-i",
                str(out_path),
                "-af",
                "ebur128=peak=true",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        m_i = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", ebur.stderr)
        integrated_lufs = float(m_i[-1]) if m_i else None

        report: dict[str, Any] = {
            "output_mp4": str(out_path),
            "encoder": "h264_videotoolbox" if use_vt else "libx264",
            "clips_count": len(clips),
            "grain": args.grain,
            "lut": str(lut_path) if lut_path else None,
            "edl_exported": str(edl_out) if edl_out else None,
            "integrated_lufs": integrated_lufs,
            "ffprobe": json.loads(probe.stdout),
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
