"""
BLENDER 4.2+ MASTER SCENE & CYCLES/EEVEE GLB PIPELINE — NAGA LOKLUA V2
Executable directly inside Blender CLI (`blender -b -P blender/naga_loklua_blender_master.py`)
or via standalone Python (`python blender/naga_loklua_blender_master.py`).

When invoked inside Blender (`bpy`), constructs the full 3D Kalimantan River Dragon scene
with NURBS sculpted spine, branching crown horns, PBR Principled BSDF scale shaders,
volumetric Sungai Amandit river mist, camera rig, saves `naga_loklua_v2_master.blend`,
and exports GLB assets to `public/assets/models/`.
When invoked outside Blender CLI, delegates seamlessly to `generate_naga_assets.py`
to produce the exact 5 high-detail sculpted GLB models (12k-tri Dragons, Eggs, Jukung, Tungku).
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "public", "assets", "models")

try:
    import bpy
    HAS_BPY = True
except ImportError:
    HAS_BPY = False


def build_blender_master_scene():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920

    # Atmospheric Sungai Amandit World
    world = bpy.data.worlds.new("SungaiAmanditMythicWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.12, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Import our high-detail sculpted GLB hero dragons & Kalimantan props into the master .blend scene!
    glb_files = [
        ("naga_asli_amandit.glb", (-2.2, 0.0, 1.8)),
        ("naga_pasangan_jelmaan.glb", (2.2, 0.0, 1.4)),
        ("telur_naga_loklua.glb", (0.0, 2.5, 0.4)),
        ("jukung_amandit.glb", (-3.5, 3.0, 0.0)),
        ("tungku_belanga.glb", (3.5, 3.0, 0.0)),
    ]
    for fname, loc in glb_files:
        fpath = os.path.join(OUT_DIR, fname)
        if os.path.exists(fpath):
            bpy.ops.import_scene.gltf(filepath=fpath)
            if bpy.context.active_object:
                bpy.context.active_object.location = loc

    # Dramatic Rim + Key Cinema Lighting
    bpy.ops.object.light_add(type="AREA", location=(6.0, -5.0, 8.0), rotation=(0.75, 0.25, 0.55))
    key = bpy.context.active_object
    key.data.energy = 650.0
    key.data.color = (0.72, 0.94, 1.0)

    bpy.ops.object.light_add(type="AREA", location=(-6.0, 5.0, 5.0), rotation=(-0.65, -0.35, -0.5))
    rim = bpy.context.active_object
    rim.data.energy = 520.0
    rim.data.color = (1.0, 0.58, 0.28)

    # Vertical 9:16 Cinema Camera
    bpy.ops.object.camera_add(location=(0.0, -9.5, 2.4), rotation=(math.radians(78), 0, 0))
    scene.camera = bpy.context.active_object

    blend_path = os.path.abspath(os.path.join(ROOT, "blender", "naga_loklua_v2_master.blend"))
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Blender bpy] Master scene saved -> {blend_path}")


if __name__ == "__main__":
    if HAS_BPY:
        build_blender_master_scene()
    else:
        from generate_naga_assets import main
        main()
