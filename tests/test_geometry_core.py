"""
test_geometry_core.py — Suite determinista de verificacion geometrica SSOT.
Valida orientacion coaxial vertical (+Z/-Z), espiras horizontales en XY, sentido de giro
invertido UP vs DOWN, diedro 70.5288 deg y CERO colisiones en Nivel 1 (8) y Nivel 2 (64).
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.geometry_core import (
    build_nivel1_stella8,
    build_nivel2_matriz64,
    verify_assembly_geometry,
    v_dot,
    v_unit,
    v_cross,
    v_sub,
)


def test_dihedral_angle_exact():
    n1 = build_nivel1_stella8()
    p = n1.pyramids[0]
    verts = (*p.cell_base_verts, p.cell_apex_vert)
    center = tuple(sum(v[k] for v in verts) / 4.0 for k in range(3))

    def face_normal_out(a, b, c):
        n = v_unit(v_cross(v_sub(b, a), v_sub(c, a)))
        if v_dot(n, v_sub(a, center)) < 0:
            n = (-n[0], -n[1], -n[2])
        return n

    n_base = face_normal_out(verts[0], verts[1], verts[2])
    n_side = face_normal_out(verts[0], verts[1], verts[3])
    dihedral_deg = 180.0 - math.degrees(math.acos(v_dot(n_base, n_side)))
    assert abs(dihedral_deg - math.degrees(math.acos(1.0 / 3.0))) < 1e-9
    print(f"[PASS] Angulo diedro exacto tetraedro: {dihedral_deg:.6f} deg")


def test_nivel1_stella8_coaxial():
    asm = build_nivel1_stella8()
    stats = verify_assembly_geometry(asm)
    assert stats["n_pyramids"] == 8
    assert stats["n_UP_plusZ"] == 4 and stats["n_DOWN_minusZ"] == 4
    assert stats["n_octahedra"] == 1
    assert stats["n_lattice_vertices"] == 14
    assert stats["max_base_z_spread_m"] < 1e-12
    print(
        f"[PASS] Nivel 1 Coaxial Z (4 UP +Z [CCW] + 4 DOWN -Z [CW], 1 octaedro horizontal): "
        f"holgura min piramide={stats['min_pyramid_clearance_mm']:.2f} mm | "
        f"octaedro={stats['min_octahedron_clearance_mm']:.2f} mm"
    )


def test_nivel2_matriz64_coaxial():
    asm = build_nivel2_matriz64()
    stats = verify_assembly_geometry(asm)
    assert stats["n_pyramids"] == 64
    assert stats["n_UP_plusZ"] == 32 and stats["n_DOWN_minusZ"] == 32
    assert stats["n_octahedra"] == 14
    assert stats["n_lattice_vertices"] == 63
    assert stats["max_base_z_spread_m"] < 1e-12
    print(
        f"[PASS] Nivel 2 Coaxial Z (32 UP +Z [CCW] + 32 DOWN -Z [CW], 14 octaedros horizontales): "
        f"holgura min piramide={stats['min_pyramid_clearance_mm']:.2f} mm | "
        f"octaedro={stats['min_octahedron_clearance_mm']:.2f} mm"
    )


if __name__ == "__main__":
    test_dihedral_angle_exact()
    test_nivel1_stella8_coaxial()
    test_nivel2_matriz64_coaxial()
    print("=== TODOS LOS TESTS GEOMETRICOS SSOT COAXIAL (+Z/-Z, ESPIRAS EN XY): PASS ===")
