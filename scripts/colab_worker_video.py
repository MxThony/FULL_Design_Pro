#!/usr/bin/env python3
"""Worker assincrono para execucao headless de jobs de video IA no Colab Pro.

Contrato:
- Le Work/job.json no Google Drive.
- Persiste retomada por tarefa em Work/status.json (pula tarefas 'done' se skip_done_tasks=true).
- Trabalha em /content/work na VM do Colab Pro e copia imediatamente para o Drive apos validar.
- Suporta tipos modulares: v2v_comfy_api, i2v_preview_comfy_api, lora_train,
  lipsync_batch e voice_finetune (Qwen3-TTS-1.7B-Base / Seed-VC).
- Executa runtime.unassign() no bloco finally quando auto_unassign_on_exit=true no Colab.
- Inclui --dry-run para validacao local segura no Mac sem GPU.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


SUPPORTED_TASK_TYPES = {
    "v2v_comfy_api",
    "i2v_preview_comfy_api",
    "lora_train",
    "lipsync_batch",
    "voice_finetune",
}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def detect_gpu() -> dict[str, Any]:
    nvsmi = shutil.which("nvidia-smi")
    if not nvsmi:
        return {"available": False, "detail": "nvidia-smi nao encontrado (ambiente sem GPU NVIDIA)"}
    res = subprocess.run(
        [nvsmi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return {"available": False, "detail": res.stderr.strip()}
    return {"available": True, "detail": res.stdout.strip()}


def read_secret(secret_name: str) -> str | None:
    if secret_name in os.environ and os.environ[secret_name]:
        return os.environ[secret_name]
    try:
        from google.colab import userdata  # type: ignore
        return userdata.get(secret_name)
    except Exception:
        return None


def validate_artifact(path: Path, expect_media: bool) -> tuple[bool, str]:
    if not path.exists():
        return False, f"Artefato nao encontrado: {path}"
    if path.is_file() and path.stat().st_size == 0:
        return False, f"Arquivo vazio: {path}"
    if expect_media and path.is_file():
        ffprobe_bin = shutil.which("ffprobe")
        if not ffprobe_bin:
            return False, "ffprobe ausente para validar midia"
        res = subprocess.run(
            [ffprobe_bin, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            return False, f"ffprobe falhou: {res.stderr.strip()}"
        data = json.loads(res.stdout)
        dur = float(data.get("format", {}).get("duration", 0.0))
        if dur <= 0.0:
            return False, "Duracao de midia invalida (<= 0s)"
        return True, f"midia valida ({dur:.2f}s)"
    return True, "artefato presente"


def load_or_init_status(status_path: Path, job: dict[str, Any]) -> dict[str, Any]:
    if status_path.is_file():
        return json.loads(status_path.read_text(encoding="utf-8"))
    tasks_state: dict[str, Any] = {}
    for task in job.get("tasks", []):
        tid = str(task["id"])
        tasks_state[tid] = {
            "status": "pending",
            "attempts": 0,
            "updated_at": utc_now(),
            "output_drive_path": None,
            "last_error": None,
        }
    return {
        "job_id": job.get("job_id", "unknown"),
        "updated_at": utc_now(),
        "tasks": tasks_state,
    }


def save_status(status_path: Path, status: dict[str, Any]) -> None:
    status["updated_at"] = utc_now()
    tmp_path = status_path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp_path.replace(status_path)


def execute_task_handler(
    task: dict[str, Any],
    local_workdir: Path,
    timeout_sec: int,
) -> tuple[Path, bool]:
    """Despacha a tarefa conforme seu tipo modular.

    Retorna (caminho_local_do_artefato, eh_midia_video_audio).
    """
    task_type = str(task.get("type", ""))
    if task_type not in SUPPORTED_TASK_TYPES:
        raise ValueError(f"Tipo de tarefa nao suportado: {task_type}")

    cmd = task.get("command")
    out_rel = task.get("local_output")
    if not cmd or not out_rel:
        raise RuntimeError(
            f"Tarefa '{task['id']}' ({task_type}) requer 'command' e 'local_output' "
            "preenchidos para execucao real no Colab Pro."
        )

    out_local = (local_workdir / out_rel).resolve()
    out_local.parent.mkdir(parents=True, exist_ok=True)

    run_cmd = cmd if isinstance(cmd, list) else ["bash", "-lc", str(cmd)]
    res = subprocess.run(
        run_cmd,
        cwd=str(local_workdir),
        capture_output=True,
        text=True,
        timeout=timeout_sec,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Comando falhou (exit {res.returncode}): {res.stderr.strip()[:500]}")

    expect_media = task_type in {"v2v_comfy_api", "i2v_preview_comfy_api", "lipsync_batch"}
    return out_local, expect_media


def safe_colab_unassign() -> None:
    try:
        from google.colab import runtime  # type: ignore
        print("[colab] Executando runtime.unassign() no bloco finally.")
        runtime.unassign()
    except ImportError:
        pass
    except Exception as exc:
        print(f"[aviso] Falha ao chamar runtime.unassign(): {exc}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Worker headless assincrono para jobs de video IA e treino no Colab Pro."
    )
    parser.add_argument("--job", required=True, help="Caminho para Work/job.json no Drive.")
    parser.add_argument("--dry-run", action="store_true", help="Valida contrato, tarefas, segredos e status sem rodar GPU.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    job_path = Path(args.job).expanduser().resolve()
    if not job_path.is_file():
        print(f"Erro: job.json nao encontrado: {job_path}", file=sys.stderr)
        return 1

    job = json.loads(job_path.read_text(encoding="utf-8"))
    work_dir_drive = job_path.parent
    status_path = work_dir_drive / "status.json"
    status = load_or_init_status(status_path, job)

    auto_unassign = bool(job.get("auto_unassign_on_exit", True))
    skip_done = bool(job.get("skip_done_tasks", True))
    max_retries = max(1, min(3, int(job.get("max_retries_per_task", 3))))
    timeout_sec = int(job.get("timeout_minutes", 45)) * 60
    local_workdir = Path(job.get("colab_workdir", "/content/work"))

    gpu_info = detect_gpu()
    secrets_required = list(job.get("secrets_required", []))
    secrets_status = {name: (read_secret(name) is not None) for name in secrets_required}

    tasks = list(job.get("tasks", []))
    invalid_types = [t.get("type") for t in tasks if t.get("type") not in SUPPORTED_TASK_TYPES]
    if invalid_types:
        print(f"Erro: tipo(s) de tarefa invalido(s): {invalid_types}", file=sys.stderr)
        return 2

    if args.dry_run:
        summary = {
            "dry_run": True,
            "job_id": job.get("job_id"),
            "job_path": str(job_path),
            "status_path": str(status_path),
            "status_exists": status_path.is_file(),
            "mode": job.get("mode", "headless_async"),
            "use_remote_agy": bool(job.get("use_remote_agy", False)),
            "colab_workdir": str(local_workdir),
            "max_retries_per_task": max_retries,
            "timeout_minutes": job.get("timeout_minutes", 45),
            "auto_unassign_on_exit": auto_unassign,
            "skip_done_tasks": skip_done,
            "gpu": gpu_info,
            "secrets_detected": secrets_status,
            "tasks_plan": [
                {
                    "id": t["id"],
                    "type": t["type"],
                    "current_status": status.get("tasks", {}).get(t["id"], {}).get("status", "pending"),
                    "will_skip": skip_done and status.get("tasks", {}).get(t["id"], {}).get("status") == "done",
                    "drive_output": t.get("drive_output"),
                }
                for t in tasks
            ],
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    try:
        missing_secrets = [k for k, ok in secrets_status.items() if not ok]
        if missing_secrets:
            raise RuntimeError(
                f"Segredos obrigatorios ausentes (configure em Colab Secrets): {', '.join(missing_secrets)}"
            )
        if not gpu_info["available"]:
            raise RuntimeError(f"GPU NVIDIA obrigatoria indisponivel: {gpu_info['detail']}")

        local_workdir.mkdir(parents=True, exist_ok=True)
        save_status(status_path, status)

        for task in tasks:
            tid = str(task["id"])
            tstate = status["tasks"].setdefault(
                tid, {"status": "pending", "attempts": 0, "updated_at": utc_now(), "output_drive_path": None, "last_error": None}
            )
            if skip_done and tstate.get("status") == "done":
                print(f"[skip] Tarefa ja concluida: {tid}")
                continue

            drive_out_rel = task.get("drive_output", f"03_colab_out/{tid}")
            drive_out_path = (work_dir_drive / drive_out_rel).resolve()

            for attempt in range(1, max_retries + 1):
                tstate["status"] = "running"
                tstate["attempts"] = attempt
                tstate["updated_at"] = utc_now()
                save_status(status_path, status)
                try:
                    local_artifact, expect_media = execute_task_handler(task, local_workdir, timeout_sec)
                    ok, detail = validate_artifact(local_artifact, expect_media)
                    if not ok:
                        raise RuntimeError(f"Validacao falhou: {detail}")

                    drive_out_path.parent.mkdir(parents=True, exist_ok=True)
                    if local_artifact.is_dir():
                        if drive_out_path.exists():
                            shutil.rmtree(drive_out_path)
                        shutil.copytree(local_artifact, drive_out_path)
                    else:
                        shutil.copy2(local_artifact, drive_out_path)

                    tstate["status"] = "done"
                    tstate["output_drive_path"] = str(drive_out_path)
                    tstate["last_error"] = None
                    tstate["validation"] = detail
                    tstate["updated_at"] = utc_now()
                    save_status(status_path, status)
                    print(f"[ok] {tid} -> {drive_out_path} ({detail})")
                    break
                except Exception as exc:
                    tstate["last_error"] = str(exc)
                    tstate["status"] = "failed" if attempt == max_retries else "retrying"
                    tstate["updated_at"] = utc_now()
                    save_status(status_path, status)
                    print(f"[erro] {tid} tentativa {attempt}/{max_retries}: {exc}", file=sys.stderr)
                    if attempt < max_retries:
                        time.sleep(5)
        return 0
    except Exception as exc:
        print(f"Erro fatal no worker: {exc}", file=sys.stderr)
        return 1
    finally:
        if auto_unassign and not args.dry_run:
            safe_colab_unassign()


if __name__ == "__main__":
    raise SystemExit(main())
