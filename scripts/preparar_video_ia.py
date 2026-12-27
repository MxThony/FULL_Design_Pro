#!/usr/bin/env python3
"""Prepara um video base para producao de video com IA (Fluxo 1 / Fluxo 4).

Executa localmente com FFmpeg (e faster-whisper opcional):
1. Fatia o video em takes de 5 a 8 segundos em Work/00_cortes/.
2. Extrai o Frame 0 nitido de cada take em Work/01_frames_base/.
3. Separa e normaliza a trilha de audio para 48 kHz estereo -14 LUFS em
   Work/00_audio/audio_base_14lufs.wav.
4. Gera resumo JSON dos cortes com timestamps reais em
   Work/00_cortes/cortes_resumo.json e atualiza Work/shotlist.json quando pedido.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(
            f"Binario obrigatorio nao encontrado no PATH: {name}. "
            "Instale com 'brew install ffmpeg' no macOS."
        )
    return path


def run_cmd(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        err = (result.stderr or "").strip()
        raise RuntimeError(f"Falha ao executar {' '.join(cmd[:4])}: {err}")
    return result


def probe_video(ffprobe_bin: str, video_path: Path) -> dict[str, Any]:
    res = run_cmd(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of",
            "json",
            str(video_path),
        ]
    )
    data = json.loads(res.stdout)
    duration = float(data.get("format", {}).get("duration", 0.0))
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    return {
        "duration": duration,
        "width": int(v_stream.get("width", 0) or 0),
        "height": int(v_stream.get("height", 0) or 0),
        "fps": v_stream.get("r_frame_rate", "24/1"),
        "has_audio": a_stream is not None,
    }


def detect_silence_points(
    ffmpeg_bin: str, video_path: Path, noise_db: float, min_silence: float
) -> list[float]:
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-i",
        str(video_path),
        "-af",
        f"silencedetect=noise={noise_db}dB:d={min_silence}",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    points: list[float] = []
    start_val: float | None = None
    for line in res.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m_start:
            start_val = float(m_start.group(1))
            continue
        m_end = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m_end:
            end_val = float(m_end.group(1))
            mid = (start_val + end_val) / 2.0 if start_val is not None else end_val
            points.append(round(mid, 3))
            start_val = None
    return sorted(set(points))


def detect_whisper_boundaries(video_path: Path, model_size: str) -> list[float]:
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        return []
    try:
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(video_path), language="pt", vad_filter=True)
        return sorted({round(float(seg.end), 3) for seg in segments if seg.end > 0})
    except Exception as exc:
        print(f"[aviso] faster-whisper indisponivel ou falhou ({exc}); usando fallback FFmpeg.", file=sys.stderr)
        return []


def compute_segments(
    duration: float,
    min_seg: float,
    max_seg: float,
    candidate_cuts: list[float],
) -> list[tuple[float, float]]:
    if duration <= 0:
        raise ValueError("Duracao do video invalida (<= 0s).")
    if duration <= max_seg:
        return [(0.0, round(duration, 3))]

    segments: list[tuple[float, float]] = []
    cursor = 0.0
    target = (min_seg + max_seg) / 2.0

    while duration - cursor > max_seg:
        low = cursor + min_seg
        high = min(cursor + max_seg, duration - min_seg / 2.0)
        valid = [c for c in candidate_cuts if low <= c <= high]
        if valid:
            cut = min(valid, key=lambda x: abs(x - (cursor + target)))
        else:
            remaining = duration - cursor
            chunks = max(2, math.ceil(remaining / max_seg))
            cut = cursor + (remaining / chunks)
        cut = round(cut, 3)
        segments.append((round(cursor, 3), cut))
        cursor = cut

    if duration - cursor > 0.2:
        segments.append((round(cursor, 3), round(duration, 3)))
    return segments


def extract_takes_and_frames(
    ffmpeg_bin: str,
    video_path: Path,
    segments: list[tuple[float, float]],
    cortes_dir: Path,
    frames_dir: Path,
) -> list[dict[str, Any]]:
    takes: list[dict[str, Any]] = []
    for idx, (start_s, end_s) in enumerate(segments, start=1):
        dur_s = round(end_s - start_s, 3)
        take_id = f"take_{idx:02d}"
        clip_path = cortes_dir / f"{take_id}.mp4"
        frame_path = frames_dir / f"{take_id}_frame0.png"

        run_cmd(
            [
                ffmpeg_bin,
                "-y",
                "-ss",
                f"{start_s:.3f}",
                "-i",
                str(video_path),
                "-t",
                f"{dur_s:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(clip_path),
            ]
        )

        # Extrai o Frame 0 nitido do take recortado
        run_cmd(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(clip_path),
                "-frames:v",
                "1",
                "-q:v",
                "1",
                str(frame_path),
            ]
        )

        takes.append(
            {
                "take_id": take_id,
                "start_sec": start_s,
                "end_sec": end_s,
                "duration_sec": dur_s,
                "clip_path": str(clip_path),
                "frame0_path": str(frame_path),
            }
        )
    return takes


def extract_normalized_audio(ffmpeg_bin: str, video_path: Path, out_wav: Path) -> None:
    run_cmd(
        [
            ffmpeg_bin,
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
    )


def update_shotlist_if_requested(
    shotlist_path: Path, video_path: Path, takes: list[dict[str, Any]], audio_wav: Path | None
) -> None:
    if shotlist_path.exists():
        data = json.loads(shotlist_path.read_text(encoding="utf-8"))
    else:
        data = {
            "project": shotlist_path.parent.parent.name,
            "aspect_ratio": "9:16",
            "resolution": "1080x1920",
            "fps": 24,
            "checkpoints": {
                "cp1_corte_e_luz": False,
                "cp2_camera_ou_frame0": False,
                "cp3_audio_clone": False,
                "cp4_realismo_final": False,
            },
            "shots": [],
        }

    data["source_video"] = str(video_path)
    if audio_wav:
        data["audio_master"] = {
            "path": str(audio_wav),
            "target_lufs": -14,
            "sample_rate_hz": 48000,
            "channels": 2,
        }
    data["detected_cuts"] = takes
    shotlist_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fatia video em takes de 5 a 8s, extrai Frame 0 e normaliza audio -14 LUFS."
    )
    parser.add_argument("--input", required=True, help="Caminho do video base (.mp4/.mov).")
    parser.add_argument("--workdir", required=True, help="Pasta Work do projeto (ex.: 2027/Projeto/Work).")
    parser.add_argument("--min-seg", type=float, default=5.0, help="Duracao minima de cada take em segundos (padrao: 5.0).")
    parser.add_argument("--max-seg", type=float, default=8.0, help="Duracao maxima de cada take em segundos (padrao: 8.0).")
    parser.add_argument("--silence-db", type=float, default=-32.0, help="Limiar de silencio em dB para FFmpeg silencedetect (padrao: -32).")
    parser.add_argument("--silence-dur", type=float, default=0.35, help="Duracao minima de silencio em segundos (padrao: 0.35).")
    parser.add_argument("--use-whisper", action="store_true", help="Usa faster-whisper (se instalado) para sugerir pausas de fala.")
    parser.add_argument("--whisper-model", default="base", help="Modelo faster-whisper opcional (padrao: base).")
    parser.add_argument("--update-shotlist", action="store_true", help="Atualiza Work/shotlist.json com os cortes detectados.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.min_seg <= 0 or args.max_seg < args.min_seg:
        print("Erro: --min-seg deve ser > 0 e --max-seg >= --min-seg.", file=sys.stderr)
        return 2

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.is_file():
        print(f"Erro: video de entrada nao encontrado: {input_path}", file=sys.stderr)
        return 1

    workdir = Path(args.workdir).expanduser().resolve()
    cortes_dir = workdir / "00_cortes"
    audio_dir = workdir / "00_audio"
    frames_dir = workdir / "01_frames_base"
    for d in (cortes_dir, audio_dir, frames_dir):
        d.mkdir(parents=True, exist_ok=True)

    try:
        ffmpeg_bin = require_binary("ffmpeg")
        ffprobe_bin = require_binary("ffprobe")
        meta = probe_video(ffprobe_bin, input_path)

        candidates = detect_silence_points(ffmpeg_bin, input_path, args.silence_db, args.silence_dur)
        cut_method = "ffmpeg_silencedetect"
        if args.use_whisper:
            whisper_cuts = detect_whisper_boundaries(input_path, args.whisper_model)
            if whisper_cuts:
                candidates = sorted(set(candidates + whisper_cuts))
                cut_method = "faster_whisper+ffmpeg_silencedetect"
        if not candidates:
            cut_method = "uniform_fallback"

        segments = compute_segments(meta["duration"], args.min_seg, args.max_seg, candidates)
        takes = extract_takes_and_frames(ffmpeg_bin, input_path, segments, cortes_dir, frames_dir)

        audio_out: Path | None = None
        if meta["has_audio"]:
            audio_out = audio_dir / "audio_base_14lufs.wav"
            extract_normalized_audio(ffmpeg_bin, input_path, audio_out)
        else:
            print("[aviso] Video de entrada nao possui faixa de audio; pulando extracao de audio.")

        summary = {
            "source_video": str(input_path),
            "duration_sec": round(meta["duration"], 3),
            "resolution": f"{meta['width']}x{meta['height']}",
            "fps": meta["fps"],
            "cut_method": cut_method,
            "min_seg": args.min_seg,
            "max_seg": args.max_seg,
            "audio_base_14lufs": str(audio_out) if audio_out else None,
            "takes": takes,
        }
        summary_path = cortes_dir / "cortes_resumo.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        if args.update_shotlist:
            update_shotlist_if_requested(workdir / "shotlist.json", input_path, takes, audio_out)

        print(f"OK: {len(takes)} takes gerados em {cortes_dir}")
        print(f"OK: Frames 0 extraidos em {frames_dir}")
        if audio_out:
            print(f"OK: Audio normalizado (-14 LUFS, 48 kHz estereo) em {audio_out}")
        print(f"OK: Resumo JSON salvo em {summary_path}")
        return 0
    except Exception as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
