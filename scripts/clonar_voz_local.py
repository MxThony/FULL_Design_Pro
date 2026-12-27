#!/usr/bin/env python3
"""Clonagem de voz PT-BR local no Mac M3 Max (irmao do narrar_elevenlabs.py).

Suporta:
- --mode tts: Qwen3-TTS-12Hz-1.7B-Base (Apache 2.0) ou Chatterbox Multilingual V3 PT-BR (MIT)
- --mode sts: Seed-VC (v1/v2) transferindo timbre do clone sobre atuacao guia humana

Apos a sintese/conversao, padroniza automaticamente via FFmpeg:
- 48 kHz estereo PCM 16-bit
- loudnorm para -14 LUFS
- remocao opcional de silencios mortos longos
- mistura sutil de room tone (arquivo WAV ou ruido ambiente em dB, ex.: -48)
- relatorio final com ffprobe + medicao ebur128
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


ENGINE_LICENSES: dict[str, dict[str, Any]] = {
    "qwen3-tts": {
        "name": "Qwen3-TTS-12Hz-1.7B-Base",
        "modes": ["tts"],
        "license": "Apache 2.0",
        "commercial_ok": True,
        "warning": None,
    },
    "chatterbox-ptbr": {
        "name": "Chatterbox Multilingual V3 PT-BR",
        "modes": ["tts"],
        "license": "MIT",
        "commercial_ok": True,
        "warning": (
            "Aviso de governanca (Chatterbox): inclui marca d'agua inaudivel Perth "
            "e teve manutencao encerrada em ago/2026."
        ),
    },
    "seed-vc": {
        "name": "Seed-VC (v1/v2)",
        "modes": ["sts"],
        "license": "Verificar licenca do checkpoint escolhido",
        "commercial_ok": True,
        "warning": (
            "Aviso de licenca (Seed-VC): confirme a licenca do checkpoint especifico "
            "antes de veiculacao comercial."
        ),
    },
    "fish-s2-pro": {
        "name": "Fish Audio Drama 3 / S2-Pro",
        "modes": ["tts"],
        "license": "Community/Research License (restrita)",
        "commercial_ok": False,
        "warning": (
            "ALERTA DE LICENCA RESTRITA: Fish Audio Drama 3 / S2-Pro exige licenca "
            "paga para uso comercial."
        ),
    },
    "f5-tts": {
        "name": "F5-TTS",
        "modes": ["tts"],
        "license": "CC BY-NC 4.0 (NAO COMERCIAL)",
        "commercial_ok": False,
        "warning": (
            "ALERTA NAO COMERCIAL: F5-TTS (CC BY-NC 4.0) e permitido apenas para "
            "laboratorio e testes internos."
        ),
    },
    "xtts-v2": {
        "name": "XTTS-v2",
        "modes": ["tts"],
        "license": "CPML (NAO COMERCIAL sem licenca Coqui)",
        "commercial_ok": False,
        "warning": (
            "ALERTA NAO COMERCIAL: XTTS-v2 (CPML) e permitido apenas para "
            "laboratorio e testes internos."
        ),
    },
}


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(
            f"Binario obrigatorio nao encontrado no PATH: {name}. "
            "Instale com 'brew install ffmpeg'."
        )
    return path


def resolve_text_input(text_arg: str) -> str:
    candidate = Path(text_arg).expanduser()
    if candidate.is_file():
        content = candidate.read_text(encoding="utf-8").strip()
        if not content:
            raise ValueError(f"Arquivo de roteiro vazio: {candidate}")
        return content
    content = text_arg.strip()
    if not content:
        raise ValueError("Texto para sintese esta vazio.")
    return content


def check_engine_availability(engine: str) -> tuple[bool, str]:
    import importlib.util

    if engine == "qwen3-tts":
        if importlib.util.find_spec("mlx_audio") or importlib.util.find_spec("qwen_tts"):
            return True, "mlx_audio/qwen_tts detectado"
        return False, "Instale 'mlx-audio' (recomendado no M3 Max) ou 'qwen-tts' em um venv dedicado."
    if engine == "chatterbox-ptbr":
        if importlib.util.find_spec("chatterbox"):
            return True, "chatterbox detectado"
        return False, "Instale o pacote chatterbox-tts em um venv dedicado."
    if engine == "seed-vc":
        if importlib.util.find_spec("seed_vc") or shutil.which("seed-vc"):
            return True, "seed-vc detectado"
        return False, "Instale/clone Seed-VC (v1/v2) e exponha 'seed-vc' no PATH ou no venv."
    return False, f"Motor '{engine}' requer ambiente de laboratorio dedicado."


def run_tts_or_sts(
    mode: str,
    engine: str,
    ref_wav: Path,
    ref_text: str | None,
    text_content: str | None,
    guia_wav: Path | None,
    raw_out: Path,
) -> None:
    ok, detail = check_engine_availability(engine)
    if not ok:
        raise RuntimeError(f"Dependencia ausente para motor '{engine}': {detail}")

    if mode == "tts" and engine == "qwen3-tts":
        try:
            import mlx_audio  # type: ignore  # noqa: F401
            cmd = [
                sys.executable,
                "-m",
                "mlx_audio.tts.generate",
                "--model",
                "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                "--text",
                text_content or "",
                "--ref_audio",
                str(ref_wav),
                "--ref_text",
                ref_text or "",
                "--file_prefix",
                str(raw_out.with_suffix("")),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"Falha no mlx-audio: {res.stderr.strip()}")
            return
        except ImportError:
            pass

        raise RuntimeError(
            "qwen-tts detectado, mas o runner automatico aguarda mlx-audio no M3 Max. "
            "Instale 'mlx-audio' ou execute a inferencia via Colab Pro."
        )

    if mode == "sts" and engine == "seed-vc":
        seed_bin = shutil.which("seed-vc")
        if not seed_bin:
            raise RuntimeError(
                "CLI 'seed-vc' nao encontrada no PATH. Instale Seed-VC e tente novamente."
            )
        cmd = [
            seed_bin,
            "--source",
            str(guia_wav),
            "--target",
            str(ref_wav),
            "--output",
            str(raw_out),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Falha no Seed-VC: {res.stderr.strip()}")
        return

    raise RuntimeError(
        f"Execucao direta do motor '{engine}' ({mode}) nao configurada neste Python. "
        "Verifique o venv de audio local ou use --dry-run para validar o plano."
    )


def postprocess_audio(
    ffmpeg_bin: str,
    ffprobe_bin: str,
    in_wav: Path,
    out_wav: Path,
    trim_silence: bool,
    room_tone: str | None,
) -> dict[str, Any]:
    filters: list[str] = []
    if trim_silence:
        filters.append("silenceremove=stop_periods=-1:stop_duration=0.8:stop_threshold=-45dB")
    filters.append("loudnorm=I=-14:TP=-1.5:LRA=11")
    chain = ",".join(filters)

    with tempfile.TemporaryDirectory() as tmpdir:
        norm_wav = Path(tmpdir) / "norm.wav"
        res = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(in_wav),
                "-ac",
                "2",
                "-ar",
                "48000",
                "-af",
                chain,
                "-c:a",
                "pcm_s16le",
                str(norm_wav),
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Falha ao normalizar audio: {res.stderr.strip()}")

        if room_tone:
            rt_path = Path(room_tone).expanduser()
            if rt_path.is_file():
                cmd = [
                    ffmpeg_bin,
                    "-y",
                    "-i",
                    str(norm_wav),
                    "-stream_loop",
                    "-1",
                    "-i",
                    str(rt_path),
                    "-filter_complex",
                    "[1:a]volume=-32dB[rt];[0:a][rt]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
                    "-map",
                    "[out]",
                    "-ac",
                    "2",
                    "-ar",
                    "48000",
                    "-c:a",
                    "pcm_s16le",
                    str(out_wav),
                ]
            else:
                try:
                    db_level = float(room_tone)
                except ValueError as exc:
                    raise ValueError(
                        f"--room-tone deve ser um arquivo WAV existente ou nivel em dB (ex.: -48): {room_tone}"
                    ) from exc
                cmd = [
                    ffmpeg_bin,
                    "-y",
                    "-i",
                    str(norm_wav),
                    "-f",
                    "lavfi",
                    "-i",
                    "anoisesrc=color=pink:r=48000:a=0.05",
                    "-filter_complex",
                    f"[1:a]volume={db_level}dB,aformat=channel_layouts=stereo[rt];[0:a][rt]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
                    "-map",
                    "[out]",
                    "-ac",
                    "2",
                    "-ar",
                    "48000",
                    "-c:a",
                    "pcm_s16le",
                    str(out_wav),
                ]
            mix_res = subprocess.run(cmd, capture_output=True, text=True)
            if mix_res.returncode != 0:
                raise RuntimeError(f"Falha ao misturar room tone: {mix_res.stderr.strip()}")
        else:
            shutil.copy2(norm_wav, out_wav)

    # Relatorio ffprobe + ebur128
    probe = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_name,sample_rate,channels",
            "-of",
            "json",
            str(out_wav),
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
            str(out_wav),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    integrated = None
    m_i = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", ebur.stderr)
    if m_i:
        integrated = float(m_i[-1])

    return {
        "output": str(out_wav),
        "ffprobe": json.loads(probe.stdout),
        "integrated_lufs": integrated,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Clonagem de voz PT-BR local no Mac M3 Max (TTS zero-shot ou STS) com normalizacao -14 LUFS."
    )
    parser.add_argument("--mode", choices=["tts", "sts"], required=True, help="Modo de operacao: tts ou sts.")
    parser.add_argument(
        "--engine",
        choices=list(ENGINE_LICENSES.keys()),
        default=None,
        help="Motor vocal (padrao: qwen3-tts para tts; seed-vc para sts).",
    )
    parser.add_argument("--ref", required=True, help="Amostra limpa de voz de referencia (15 a 30s, WAV).")
    parser.add_argument("--ref-text", default=None, help="Arquivo .txt ou texto exato da amostra de referencia (TTS).")
    parser.add_argument("--text", default=None, help="Arquivo roteiro.txt ou texto direto (obrigatorio em --mode tts).")
    parser.add_argument("--guia", default=None, help="Audio de atuacao guia humana WAV (obrigatorio em --mode sts).")
    parser.add_argument("--out", required=True, help="Caminho de saida WAV (ex.: Work/00_audio/audio_clone_14lufs.wav).")
    parser.add_argument("--room-tone", default=None, help="Arquivo WAV ambiente opcional ou nivel dB sutil (ex.: -48).")
    parser.add_argument("--trim-silence", action="store_true", help="Remove silencios mortos longos (>0.8s abaixo de -45 dB).")
    parser.add_argument("--dry-run", action="store_true", help="Valida entradas, licenca e FFmpeg sem baixar modelos nem gerar audio.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    engine = args.engine or ("qwen3-tts" if args.mode == "tts" else "seed-vc")
    meta = ENGINE_LICENSES[engine]

    if args.mode not in meta["modes"]:
        print(
            f"Erro: motor '{engine}' nao suporta --mode {args.mode} "
            f"(modos suportados: {', '.join(meta['modes'])}).",
            file=sys.stderr,
        )
        return 2

    if meta["warning"]:
        print(f"[LICENCA] {meta['warning']}", file=sys.stderr)

    try:
        ffmpeg_bin = require_binary("ffmpeg")
        ffprobe_bin = require_binary("ffprobe")
    except RuntimeError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    ref_path = Path(args.ref).expanduser()
    out_path = Path(args.out).expanduser()
    guia_path = Path(args.guia).expanduser() if args.guia else None

    errors: list[str] = []
    if args.mode == "tts":
        if not args.text:
            errors.append("--text e obrigatorio no modo tts.")
        if not args.ref_text and engine == "qwen3-tts":
            errors.append("--ref-text e recomendado/obrigatorio para zero-shot fiel no qwen3-tts.")
    if args.mode == "sts" and not guia_path:
        errors.append("--guia e obrigatorio no modo sts.")

    if not args.dry_run:
        if not ref_path.is_file():
            errors.append(f"Arquivo --ref nao encontrado: {ref_path}")
        if args.mode == "sts" and guia_path and not guia_path.is_file():
            errors.append(f"Arquivo --guia nao encontrado: {guia_path}")

    if errors:
        for e in errors:
            print(f"Erro: {e}", file=sys.stderr)
        return 2

    engine_ok, engine_status = check_engine_availability(engine)

    plan = {
        "dry_run": args.dry_run,
        "mode": args.mode,
        "engine": engine,
        "engine_name": meta["name"],
        "license": meta["license"],
        "commercial_ok": meta["commercial_ok"],
        "engine_local_ready": engine_ok,
        "engine_status": engine_status,
        "ffmpeg": ffmpeg_bin,
        "ffprobe": ffprobe_bin,
        "ref_wav": str(ref_path),
        "ref_exists": ref_path.is_file(),
        "ref_text": args.ref_text,
        "text_source": args.text,
        "guia_wav": str(guia_path) if guia_path else None,
        "out_wav": str(out_path),
        "postprocess": {
            "sample_rate_hz": 48000,
            "channels": 2,
            "target_lufs": -14,
            "trim_silence": args.trim_silence,
            "room_tone": args.room_tone,
        },
        "checkpoint_reminder": "Checkpoint de Audio obrigatorio antes de rodar lip-sync.",
    }

    if args.dry_run:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0

    try:
        text_content = resolve_text_input(args.text) if args.mode == "tts" and args.text else None
        ref_text_content = resolve_text_input(args.ref_text) if args.ref_text else None
        out_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            raw_wav = Path(tmpdir) / "raw_clone.wav"
            run_tts_or_sts(
                mode=args.mode,
                engine=engine,
                ref_wav=ref_path.resolve(),
                ref_text=ref_text_content,
                text_content=text_content,
                guia_wav=guia_path.resolve() if guia_path else None,
                raw_out=raw_wav,
            )
            report = postprocess_audio(
                ffmpeg_bin=ffmpeg_bin,
                ffprobe_bin=ffprobe_bin,
                in_wav=raw_wav,
                out_wav=out_path.resolve(),
                trim_silence=args.trim_silence,
                room_tone=args.room_tone,
            )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
