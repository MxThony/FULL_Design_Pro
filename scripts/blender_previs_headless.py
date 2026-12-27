#!/usr/bin/env python3
"""Previsao 3D greybox, passe Depth/Mist e folha de contato via Blender headless (bpy).

Uso recomendado no macOS:
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    scripts/blender_previs_headless.py -- \
    --shotlist 2027/Projeto/Work/shotlist.json \
    --outdir 2027/Projeto/Work/01_blender
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def parse_cli_args(argv: list[str]) -> argparse.Namespace:
    if "--" in argv:
        script_args = argv[argv.index("--") + 1 :]
    else:
        script_args = argv[1:]

    parser = argparse.ArgumentParser(
        description=(
            "Gera previsao 3D greybox, passe Depth/Mist e folha de contato (inicio/meio/fim) "
            "para shots com camera.source == 'blender_bpy_headless'."
        )
    )
    parser.add_argument("--shotlist", required=True, help="Caminho do Work/shotlist.json.")
    parser.add_argument("--outdir", required=True, help="Diretorio de saida (ex.: Work/01_blender).")
    parser.add_argument("--width", type=int, default=540, help="Largura do preview leve (padrao: 540).")
    parser.add_argument("--height", type=int, default=960, help="Altura do preview leve (padrao: 960).")
    parser.add_argument("--fps", type=int, default=24, help="FPS da previsao (padrao: 24).")
    return parser.parse_args(script_args)


def kelvin_to_rgb(kelvin: float) -> tuple[float, float, float]:
    temp = max(1000.0, min(40000.0, kelvin)) / 100.0
    if temp <= 66.0:
        r = 255.0
        g = 99.4708025861 * math.log(temp) - 161.1195681661
        b = 0.0 if temp <= 19.0 else 138.5177312231 * math.log(temp - 10.0) - 305.0447927307
    else:
        r = 329.698727446 * ((temp - 60.0) ** -0.1332047592)
        g = 288.1221695283 * ((temp - 60.0) ** -0.0755148492)
        b = 255.0
    return (
        max(0.0, min(1.0, r / 255.0)),
        max(0.0, min(1.0, g / 255.0)),
        max(0.0, min(1.0, b / 255.0)),
    )


def build_contact_sheet(frame_paths: list[Path], out_path: Path) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("[aviso] Pillow nao disponivel no Python do Blender; pulando folha de contato.", file=sys.stderr)
        return

    existing = [p for p in frame_paths if p.is_file()]
    if not existing:
        return

    imgs = [Image.open(p).convert("RGB") for p in existing]
    w, h = imgs[0].size
    pad = 16
    label_h = 36
    sheet = Image.new("RGB", (w * len(imgs) + pad * (len(imgs) + 1), h + label_h + pad * 2), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)

    labels = ["INICIO", "MEIO", "FIM"]
    for idx, img in enumerate(imgs):
        x = pad + idx * (w + pad)
        y = pad + label_h
        sheet.paste(img, (x, y))
        tag = labels[idx] if idx < len(labels) else f"F{idx + 1}"
        draw.text((x + 8, pad + 8), f"{tag} ({existing[idx].name})", fill=(235, 235, 240))

    sheet.save(out_path, quality=92)


def setup_greybox_scene(bpy: Any, shot: dict[str, Any], width: int, height: int, fps: int) -> tuple[Any, Any, int]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps

    # Engine leve para previsao rapida
    for engine in ("BLENDER_WORKBENCH", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            continue

    dur_sec = float(shot.get("end_sec", 5.0)) - float(shot.get("start_sec", 0.0))
    total_frames = max(12, int(round(max(1.0, dur_sec) * fps)))
    scene.frame_start = 1
    scene.frame_end = total_frames

    # Piso e parede de fundo greybox
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    bpy.context.active_object.name = "Greybox_Floor"

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.2, 2.0))
    wall = bpy.context.active_object
    wall.name = "Greybox_BackWall"
    wall.scale = (8.0, 0.2, 4.0)

    # Manequim simples na altura subject.height_m
    subject = shot.get("subject", {})
    height_m = float(subject.get("height_m", 1.75))
    torso_h = height_m * 0.45
    legs_h = height_m * 0.42
    head_r = height_m * 0.065

    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=legs_h, location=(0.0, 0.0, legs_h / 2.0))
    bpy.context.active_object.name = "Mannequin_Legs"

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, legs_h + torso_h / 2.0))
    torso = bpy.context.active_object
    torso.name = "Mannequin_Torso"
    torso.scale = (0.42, 0.24, torso_h)

    head_z = legs_h + torso_h + head_r * 1.15
    bpy.ops.mesh.primitive_uv_sphere_add(radius=head_r, location=(0.0, 0.0, head_z))
    bpy.context.active_object.name = "Mannequin_Head"

    # Alvo de foco no rosto/peito
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 0.0, height_m * 0.78))
    target = bpy.context.active_object
    target.name = "Camera_Target"

    # Luz principal na temperatura e angulo especificados
    lighting = shot.get("lighting", {})
    kelvin = float(lighting.get("temperature_k", 5200))
    angle_deg = float(lighting.get("key_angle_deg", 45.0))
    rad = math.radians(angle_deg)
    light_data = bpy.data.lights.new(name="Key_Light", type="AREA")
    light_data.energy = float(lighting.get("energy", 350.0))
    light_data.color = kelvin_to_rgb(kelvin)
    light_data.size = 1.5
    light_obj = bpy.data.objects.new(name="Key_Light", object_data=light_data)
    scene.collection.objects.link(light_obj)
    light_obj.location = (math.sin(rad) * 3.0, -math.cos(rad) * 3.0, 2.6)
    track_l = light_obj.constraints.new(type="TRACK_TO")
    track_l.target = target
    track_l.track_axis = "TRACK_NEGATIVE_Z"
    track_l.up_axis = "UP_Y"

    # Camera com lente em mm e movimento
    cam_cfg = shot.get("camera", {})
    lens_mm = float(cam_cfg.get("lens_mm", 35.0))
    move = str(cam_cfg.get("movement", "dolly_in")).lower()
    cam_data = bpy.data.cameras.new(name="Main_Camera")
    cam_data.lens = lens_mm
    cam_obj = bpy.data.objects.new(name="Main_Camera", object_data=cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    track_c = cam_obj.constraints.new(type="TRACK_TO")
    track_c.target = target
    track_c.track_axis = "TRACK_NEGATIVE_Z"
    track_c.up_axis = "UP_Y"

    eye_z = height_m * 0.82
    animate_camera(cam_obj, move, eye_z, total_frames)
    return scene, cam_obj, total_frames


def animate_camera(cam_obj: Any, move: str, eye_z: float, total_frames: int) -> None:
    mid = max(2, total_frames // 2)
    if move == "dolly_in":
        keys = [(1, (0.0, -3.4, eye_z)), (total_frames, (0.0, -1.8, eye_z))]
    elif move == "orbit":
        keys = [
            (1, (-2.2, -2.2, eye_z)),
            (mid, (0.0, -2.8, eye_z)),
            (total_frames, (2.2, -2.2, eye_z)),
        ]
    elif move == "crane":
        keys = [(1, (0.0, -2.8, 0.9)), (total_frames, (0.0, -2.6, eye_z + 1.2))]
    elif move == "handheld":
        keys = [
            (1, (-0.08, -2.4, eye_z - 0.04)),
            (mid, (0.06, -2.35, eye_z + 0.05)),
            (total_frames, (-0.04, -2.3, eye_z - 0.02)),
        ]
    else:  # static
        keys = [(1, (0.0, -2.5, eye_z)), (total_frames, (0.0, -2.5, eye_z))]

    for frame, loc in keys:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=frame)


def render_shot(bpy: Any, shot: dict[str, Any], outdir: Path, width: int, height: int, fps: int) -> dict[str, Any]:
    shot_id = str(shot.get("id", "shot_blender"))
    shot_dir = outdir / shot_id
    depth_dir = shot_dir / "depth_mist"
    key_dir = shot_dir / "keyframes"
    for d in (shot_dir, depth_dir, key_dir):
        d.mkdir(parents=True, exist_ok=True)

    scene, _, total_frames = setup_greybox_scene(bpy, shot, width, height, fps)

    # 1. Preview leve (MP4 via FFmpeg integrado ao Blender)
    preview_mp4 = shot_dir / f"{shot_id}_preview.mp4"
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = str(preview_mp4)
    bpy.ops.render.render(animation=True)

    # 2. Frames chave (inicio, meio e fim) para folha de contato
    scene.render.image_settings.file_format = "PNG"
    sample_frames = [1, max(1, total_frames // 2), total_frames]
    rendered_keys: list[Path] = []
    for fnum in sample_frames:
        scene.frame_set(fnum)
        fpath = key_dir / f"frame_{fnum:04d}.png"
        scene.render.filepath = str(fpath)
        bpy.ops.render.render(write_still=True)
        rendered_keys.append(fpath)

    contact_sheet = shot_dir / f"{shot_id}_contact_sheet.jpg"
    build_contact_sheet(rendered_keys, contact_sheet)

    # 3. Passe Depth/Mist normalizado em escala de cinza (frames chave)
    view_layer = scene.view_layers[0]
    view_layer.use_pass_mist = True
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Greybox_World")
    scene.world.mist_settings.start = 0.5
    scene.world.mist_settings.depth = 6.0
    scene.world.mist_settings.falloff = "LINEAR"

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new(type="CompositorNodeRLayers")
    norm = tree.nodes.new(type="CompositorNodeNormalize")
    comp = tree.nodes.new(type="CompositorNodeComposite")
    tree.links.new(rl.outputs["Mist"], norm.inputs["Value"])
    tree.links.new(norm.outputs["Value"], comp.inputs["Image"])

    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            continue

    depth_outputs: list[str] = []
    for fnum in sample_frames:
        scene.frame_set(fnum)
        dpath = depth_dir / f"mist_{fnum:04d}.png"
        scene.render.filepath = str(dpath)
        bpy.ops.render.render(write_still=True)
        depth_outputs.append(str(dpath))

    return {
        "shot_id": shot_id,
        "preview_mp4": str(preview_mp4),
        "contact_sheet": str(contact_sheet),
        "depth_mist_frames": depth_outputs,
        "total_frames": total_frames,
    }


def main() -> int:
    args = parse_cli_args(sys.argv)

    try:
        import bpy  # type: ignore
    except ImportError:
        print(
            "Erro: modulo 'bpy' indisponivel fora do Blender.\n"
            "Execute via Blender headless no macOS:\n"
            "  /Applications/Blender.app/Contents/MacOS/Blender -b --python "
            "scripts/blender_previs_headless.py -- --shotlist <Work/shotlist.json> --outdir <Work/01_blender>",
            file=sys.stderr,
        )
        return 2

    shotlist_path = Path(args.shotlist).expanduser().resolve()
    if not shotlist_path.is_file():
        print(f"Erro: shotlist nao encontrado: {shotlist_path}", file=sys.stderr)
        return 1

    outdir = Path(args.outdir).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    data = json.loads(shotlist_path.read_text(encoding="utf-8"))
    shots = [
        s
        for s in data.get("shots", [])
        if str(s.get("camera", {}).get("source", "")).strip() == "blender_bpy_headless"
    ]
    if not shots:
        print("Nenhum shot com camera.source == 'blender_bpy_headless' encontrado no shotlist.")
        return 0

    results = [render_shot(bpy, shot, outdir, args.width, args.height, args.fps) for shot in shots]
    manifest = outdir / "blender_previs_manifest.json"
    manifest.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK: {len(results)} shot(s) renderizados em {outdir}")
    print(f"OK: Manifesto salvo em {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
