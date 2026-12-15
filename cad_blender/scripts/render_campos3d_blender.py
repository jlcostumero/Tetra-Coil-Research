# -*- coding: utf-8 -*-
"""
cad_blender/scripts/render_campos3d_blender.py — Bloque 2 (Parte A):
Superpone las líneas de campo magnético 3D EXACTAS (Biot-Savart de `em_core.py`,
exportadas en `simulacion/salidas/campo3d_streamlines.json`) sobre las bobinas
SSOT de `core/geometry_core.py` y renderiza con Cycles CPU + OIDN:
  1. `fig_bloque2_campo3d_modo_oscuro.png`: Modo Oscuro O-0 (4 UP + 4 DOWN),
     mostrando la cúspide confinada dentro de la cavidad central y mínima fuga.
  2. `fig_bloque2_campo3d_acoplo_O2.png`: Acoplamiento AC `N1_DN4` (activa) ->
     `N1_O2_UP4` (pasiva O-2, k = 0.0959), destacando las líneas de flujo que
     enlazan ambas escalas fractales (a <-> a/2).

Salidas:
  - cad_blender/assets/nivel1_campos3d.blend
  - cad_blender/renders/fig_bloque2_campo3d_modo_oscuro.png
  - cad_blender/renders/fig_bloque2_campo3d_acoplo_O2.png
  (+ copia en simulacion/salidas/ y publication/figures/)
"""

import json
import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.dirname(SCRIPT_DIR)
PROJ_ROOT = os.path.dirname(CAD_DIR)
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from core.geometry_core import build_nivel1_stella8

SALIDAS_DIR = os.path.join(PROJ_ROOT, "simulacion", "salidas")
PUB_FIG = os.path.join(PROJ_ROOT, "publication", "figures")
ASSETS_DIR = os.path.join(CAD_DIR, "assets")
RENDERS_DIR = os.path.join(CAD_DIR, "renders")
for d in (SALIDAS_DIR, PUB_FIG, ASSETS_DIR, RENDERS_DIR):
    os.makedirs(d, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    return scene


def get_col(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def set_col_visible(col, visible):
    col.hide_viewport = not visible
    col.hide_render = not visible


def make_pbr_mat(name, color, metallic=0.85, roughness=0.22, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_emissive_mat(name, color, strength=4.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_curve_obj(name, pts, radius, mat, col, bevel_res=3):
    cd = bpy.data.curves.new(name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = radius
    cd.bevel_resolution = bevel_res
    cd.use_fill_caps = True
    sp = cd.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for idx, p in enumerate(pts):
        sp.points[idx].co = (p[0], p[1], p[2], 1.0)
    cd.materials.append(mat)
    obj = bpy.data.objects.new(name, cd)
    col.objects.link(obj)
    return obj


def setup_studio(scene):
    col = get_col("00_Estudio")

    # Fondo estudio oscuro elegante para resaltar emisión de líneas de campo 3D
    world = bpy.data.worlds.new("World_DarkStudio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.025, 0.032, 0.048, 1.0)
    bg.inputs["Strength"].default_value = 0.75

    # Iluminación de estudio de 3 puntos
    for lname, loc, energy, size, col_rgb in [
        ("Key_Light",  (0.35, -0.35, 0.42), 28.0, 0.28, (1.0, 0.96, 0.92)),
        ("Fill_Light", (-0.38, -0.25, 0.20), 12.0, 0.35, (0.78, 0.88, 1.0)),
        ("Rim_Light",  (0.05,  0.42, 0.30), 18.0, 0.25, (0.92, 0.95, 1.0)),
    ]:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col_rgb
        lo = bpy.data.objects.new(lname, ld)
        lo.location = loc
        direction = Vector((0.0, 0.0, 0.0)) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col.objects.link(lo)

    # Cámara
    cd = bpy.data.cameras.new("Cam_Main")
    cd.lens = 58.0
    cam = bpy.data.objects.new("Cam_Main", cd)
    col.objects.link(cam)
    scene.camera = cam

    # Cycles CPU + OIDN (evita contención VRAM con basalt)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "denoiser"):
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    return cam


def aim_camera(cam, loc, target):
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_streamline_collection(name, lines_data, col, radius=0.00055):
    # Paleta física saturada (calibrada para AgX sin blanquear): cian -> esmeralda -> ámbar dorado
    m_low = make_emissive_mat(f"{name}_B_low",  (0.02, 0.58, 1.00), strength=1.5)
    m_mid = make_emissive_mat(f"{name}_B_mid",  (0.04, 0.92, 0.52), strength=2.2)
    m_hi  = make_emissive_mat(f"{name}_B_high", (1.00, 0.55, 0.04), strength=3.0)

    all_b = [max(ln["B_uT"]) for ln in lines_data if ln["B_uT"]]
    if not all_b:
        return
    p33 = sorted(all_b)[len(all_b) // 3]
    p66 = sorted(all_b)[(2 * len(all_b)) // 3]

    for idx, ln in enumerate(lines_data):
        bmax = max(ln["B_uT"])
        mat = m_hi if bmax >= p66 else (m_mid if bmax >= p33 else m_low)
        make_curve_obj(f"{name}_L{idx:02d}", ln["pts_m"], radius, mat, col, bevel_res=3)


def main():
    json_path = os.path.join(SALIDAS_DIR, "campo3d_streamlines.json")
    with open(json_path, encoding="utf-8") as fh:
        sl = json.load(fh)

    scene = reset_scene()
    cam = setup_studio(scene)
    asm = build_nivel1_stella8()

    # Materiales PBR
    m_up = make_pbr_mat("Mat_UP_Copper", (0.48, 0.15, 0.04), metallic=0.95, roughness=0.20)
    m_dn = make_pbr_mat("Mat_DN_SteelBlue", (0.07, 0.22, 0.48), metallic=0.92, roughness=0.22)
    m_ghost = make_pbr_mat("Mat_Ghost_Context", (0.10, 0.12, 0.16), metallic=0.20, roughness=0.60, alpha=0.22)
    m_active = make_emissive_mat("Mat_Active_Coil_Glow", (1.00, 0.28, 0.03), strength=2.2)
    m_passive = make_emissive_mat("Mat_Passive_O2_Glow", (0.04, 0.95, 0.42), strength=2.6)
    m_oct = make_pbr_mat("Mat_Oct_Frame", (0.22, 0.24, 0.28), metallic=0.65, roughness=0.35)

    # Colección 1: Escena Modo Oscuro (8 bobinas O-0 + aristas octaedro + líneas 3D)
    col_s1_coils = get_col("01_Escena1_O0_Bobinas")
    col_s1_lines = get_col("01_Escena1_O0_LineasCampo3D")
    for p in asm.pyramids:
        mat = m_up if p.subred == "A" else m_dn
        make_curve_obj(f"S1_{p.coil_id}", p.winding_pts, p.wire_radius * 0.95, mat, col_s1_coils, bevel_res=3)
    # Aristas del octaedro central
    oct_verts = asm.octahedra[0].vertices
    a_edge = asm.octahedra[0].lattice_edge_a
    for i in range(len(oct_verts)):
        for j in range(i + 1, len(oct_verts)):
            d = (Vector(oct_verts[i]) - Vector(oct_verts[j])).length
            if abs(d - a_edge) < 1e-5:
                make_curve_obj(f"S1_OctEdge_{i}_{j}", [oct_verts[i], oct_verts[j]], 0.00055, m_oct, col_s1_coils, bevel_res=2)
    build_streamline_collection("S1_Dark", sl["modo_oscuro"]["lines"], col_s1_lines, radius=0.00056)

    # Colección 2: Escena Acoplamiento AC N1_DN4 (activa) <-> N1_O2_UP4 (pasiva)
    col_s2_coils = get_col("02_Escena2_AcoploO2_Bobinas")
    col_s2_lines = get_col("02_Escena2_AcoploO2_LineasCampo3D")
    act_id = sl["acoplo_o2"]["active_ext_id"]
    pas_id = sl["acoplo_o2"]["passive_o2_id"]

    for p in asm.pyramids:
        if p.coil_id == act_id:
            make_curve_obj(f"S2_ACT_{p.coil_id}", p.winding_pts, p.wire_radius * 1.05, m_active, col_s2_coils, bevel_res=4)
        else:
            make_curve_obj(f"S2_CTX_{p.coil_id}", p.winding_pts, p.wire_radius * 0.32, m_ghost, col_s2_coils, bevel_res=2)
    for sp in asm.o2_inner_subtets:
        if sp.coil_id == pas_id:
            make_curve_obj(f"S2_PAS_{sp.coil_id}", sp.winding_pts, sp.wire_radius * 1.25, m_passive, col_s2_coils, bevel_res=4)
        else:
            make_curve_obj(f"S2_O2CTX_{sp.coil_id}", sp.winding_pts, sp.wire_radius * 0.30, m_ghost, col_s2_coils, bevel_res=2)
    build_streamline_collection("S2_Coup", sl["acoplo_o2"]["lines"], col_s2_lines, radius=0.00050)

    # Guardar archivo .blend maestro con ambas escenas organizadas
    blend_path = os.path.join(ASSETS_DIR, "nivel1_campos3d.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Render 1: Modo Oscuro (O-0) — encuadre completo con aire alrededor
    set_col_visible(col_s1_coils, True)
    set_col_visible(col_s1_lines, True)
    set_col_visible(col_s2_coils, False)
    set_col_visible(col_s2_lines, False)
    aim_camera(cam, (0.42, -0.46, 0.21), (0.0, 0.0, 0.0))
    r1 = os.path.join(RENDERS_DIR, "fig_bloque2_campo3d_modo_oscuro.png")
    scene.render.filepath = r1
    bpy.ops.render.render(write_still=True)
    shutil.copy2(r1, os.path.join(SALIDAS_DIR, os.path.basename(r1)))
    shutil.copy2(r1, os.path.join(PUB_FIG, os.path.basename(r1)))

    # Render 2: Acoplamiento AC ext <-> O-2 (encuadre limpio mostrando N1_DN4 + N1_O2_UP4 + flujo completo)
    set_col_visible(col_s1_coils, False)
    set_col_visible(col_s1_lines, False)
    set_col_visible(col_s2_coils, True)
    set_col_visible(col_s2_lines, True)
    aim_camera(cam, (0.34, -0.37, 0.02), (0.0, 0.0, -0.042))
    r2 = os.path.join(RENDERS_DIR, "fig_bloque2_campo3d_acoplo_O2.png")
    scene.render.filepath = r2
    bpy.ops.render.render(write_still=True)
    shutil.copy2(r2, os.path.join(SALIDAS_DIR, os.path.basename(r2)))
    shutil.copy2(r2, os.path.join(PUB_FIG, os.path.basename(r2)))

    print(f"[OK] Renders Blender 3D Biot-Savart guardados en:\n  - {r1}\n  - {r2}")


if __name__ == "__main__":
    main()
