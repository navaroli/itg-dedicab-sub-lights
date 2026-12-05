#!/usr/bin/env python3
"""
Parametric binary STL + Bambu Studio 3MF generator for the ITG2 Dedicab Bass LED Ring (v4 — 290 mm OD Compact)
— Slim 4.5 mm wall + inward-only dovetail bosses + outward back-edge C-hook tabs (6x identical 60° arcs).

Sized so ALL 6 ARCS (1 complete speaker ring) fit on ONE Bambu Lab A1 Mini (180x180 mm) plate!

Geometry highlights:
- Assembled outer diameter: 290 mm (R_OUT = 145.0 mm -> +6.5 mm MORE clearance on BOTH left & right walls
  compared to the 303 mm model!).
  * Outer circumference = ~911 mm -> fits 12 cut segments of 24V WS2814 COB (12 * 71 mm = 852 mm)
    with a clean ~59 mm wire-exit gap at 12 o'clock.
- Slim 4.5 mm main ring wall (R_IN = 140.5 mm, 281 mm ID) + tapered inward-only dovetail bosses
  (R_BOSS = 137.0 mm -> 8.0 mm thick at joints, 274 mm ID; sits forward of the woofer on the neon hooks).
- Proven puzzle-piece sliding dovetail joints (full Z = 0..16.5 mm, 0.20 mm/side clearance, zero supports).
- Outward back-edge C-hook mounting tabs (Z = 0..5.0 mm, R = 145.0 -> 155.5 mm = 311 mm tip-to-tip):
  * Outer 4 x 5 mm solid bar lands directly inside the 3 stock ~310 mm clear C-shaped neon hooks
    at 2, 6, and 10 o'clock (zero sliding on the stem!).
  * Two 4.8 x 2.8 mm zip-tie holes right behind the outer bar cinch directly around each C-hook.
  * 12 o'clock tab acts as a built-in wire strain relief right below the black cable cutout.
  * None of the 6 tabs sit at 3 or 9 o'clock, so they never crowd the left/right mirrored walls.
- Continuous 0.8 mm alignment shelf on Z = 0..5.0 mm + smooth 11.5 mm tall vertical LED lane on Z = 5.0..16.5 mm
  so the 10 mm COB LED strip wraps 100% unobstructed in front of the tabs and zip ties.
"""

import math
import os
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict


# ---------------- Parameters (all in mm / degrees) ----------------
R_OUT = 145.0          # Outer LED-mounting wall radius (290 mm OD; +6.5 mm wall clearance/side!)
R_IN = 140.5           # Slim main inner wall radius (281 mm ID -> 4.5 mm wall)
R_BOSS = 137.0         # Inward-only dovetail boss inner radius (8.0 mm thick at joints; 274 mm ID)
R_MID_JOINT = 0.5 * (R_BOSS + R_OUT)  # 141.0 mm (dovetail centerline)

R_LIP = 145.8          # Continuous 0.8 mm outer alignment shelf radius (Z = 0..TAB_H)
TAB_H = 5.0            # Height of back outward C-hook tabs & alignment shelf (Z = 0..5.0 mm)
HEIGHT = 16.5          # Total height -> leaves 11.5 mm smooth lane (Z = 5.0..16.5) for 10 mm COB strip

# Inward joint boss angular extents (smooth taper back to slim 4.5 mm inner wall)
BOSS_L_FLAT_DEG = 1.3  # Flat boss length behind left male butt face (~3.2 mm)
BOSS_R_FLAT_DEG = 3.4  # Flat boss length enclosing right female socket (~8.2 mm > 5.75 mm depth)
BOSS_TAPER_DEG = 1.6   # Smooth linear radial taper back to R_IN (~4 mm)

# Dovetail puzzle joint parameters (proven 0.20 mm/side clearance from v3 test print)
BUTT_GAP_DEG = 0.06    # Butt face gap (~0.15 mm at R=145)
DT_LEN_MALE = 5.50     # Male dovetail protrusion length (mm)
DT_NECK_MALE = 2.40    # Male dovetail neck width (mm)
DT_HEAD_MALE = 4.00    # Male dovetail flared head width (mm)

DT_LEN_FEM = 5.75      # Female socket depth (mm)
DT_NECK_FEM = 2.80     # Female socket neck width (mm) -> 0.20 mm/side clearance
DT_HEAD_FEM = 4.40     # Female socket inner head width (mm) -> 0.20 mm/side clearance

# Outward back-edge C-hook mounting tab centered at theta = 30° (Z = 0..5.0 mm)
TAB_R_OUT = 155.5      # 311 mm tip-to-tip diameter -> seats directly inside ~310 mm clear C-hooks!
TAB_HALF_DEG = 4.3     # Half-width of tab (~22 mm arc width at R=150)
HOLE_R0 = 148.2        # Inner radius of zip-tie holes (3.2 mm outside R_OUT)
HOLE_R1 = 151.0        # Outer radius of zip-tie holes (2.8 mm radial slot; leaves 4.5 mm solid C-hook bar!)
HOLE_TANG_W = 4.8      # Tangential width of each zip-tie hole (mm)
HOLE_OFFSET_DEG = 2.0  # Angular offset of left/right zip-tie holes from tab center


def polar2(r, deg):
    rad = math.radians(deg)
    return (r * math.cos(rad), r * math.sin(rad))


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(v):
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if l < 1e-12:
        return (0.0, 0.0, 0.0)
    return (v[0] / l, v[1] / l, v[2] / l)


def polygon_area_2d(pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def earclip_triangulate_2d(pts):
    """Exact ear-clipping triangulation for a simple CCW 2D polygon."""
    idx = list(range(len(pts)))
    if polygon_area_2d(pts) < 0:
        idx.reverse()

    def point_in_tri(p, a, b, c):
        def sign(p1, p2, p3):
            return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
        d1 = sign(p, a, b)
        d2 = sign(p, b, c)
        d3 = sign(p, c, a)
        has_neg = (d1 < -1e-9) or (d2 < -1e-9) or (d3 < -1e-9)
        has_pos = (d1 > 1e-9) or (d2 > 1e-9) or (d3 > 1e-9)
        return not (has_neg and has_pos)

    tris = []
    guard = 0
    while len(idx) > 3 and guard < 30000:
        guard += 1
        ear_found = False
        m = len(idx)
        for i in range(m):
            i0 = idx[(i - 1) % m]
            i1 = idx[i]
            i2 = idx[(i + 1) % m]
            a, b, c = pts[i0], pts[i1], pts[i2]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-9:
                continue
            inside = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                if point_in_tri(pts[j], a, b, c):
                    inside = True
                    break
            if not inside:
                tris.append((i0, i1, i2))
                idx.pop(i)
                ear_found = True
                break
        if not ear_found:
            raise RuntimeError(f"Ear clipping failed with {len(idx)} vertices left")
    if len(idx) == 3:
        tris.append((idx[0], idx[1], idx[2]))
    return tris


class ManifoldMesh:
    """Watertight indexed triangle mesh with exact shared vertex deduplication."""

    def __init__(self, precision=5):
        self.prec = precision
        self.vmap = {}
        self.verts = []
        self.tris = []

    def add_v(self, p):
        key = (round(p[0], self.prec), round(p[1], self.prec), round(p[2], self.prec))
        idx = self.vmap.get(key)
        if idx is None:
            idx = len(self.verts)
            self.vmap[key] = idx
            self.verts.append(key)
        return idx

    def add_tri(self, a, b, c):
        ia, ib, ic = self.add_v(a), self.add_v(b), self.add_v(c)
        if ia == ib or ib == ic or ic == ia:
            return
        self.tris.append((ia, ib, ic))

    def add_quad(self, a, b, c, d):
        self.add_tri(a, b, c)
        self.add_tri(a, c, d)

    def verify(self):
        edges = defaultdict(int)
        for a, b, c in self.tris:
            edges[(a, b)] += 1
            edges[(b, c)] += 1
            edges[(c, a)] += 1
        open_edges = 0
        non_manifold = 0
        for (u, v), cnt in edges.items():
            if cnt != 1:
                non_manifold += 1
            if edges.get((v, u), 0) != 1:
                open_edges += 1
        vol = 0.0
        for a, b, c in self.tris:
            va, vb, vc = self.verts[a], self.verts[b], self.verts[c]
            vol += dot(va, cross(vb, vc)) / 6.0
        xs = [v[0] for v in self.verts]
        ys = [v[1] for v in self.verts]
        zs = [v[2] for v in self.verts]
        bbox = ((min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs)))
        return {
            "vertices": len(self.verts),
            "triangles": len(self.tris),
            "open_edges": open_edges,
            "non_manifold_edges": non_manifold,
            "volume_mm3": vol,
            "bbox": bbox,
            "size_mm": (bbox[0][1] - bbox[0][0], bbox[1][1] - bbox[1][0], bbox[2][1] - bbox[2][0]),
        }

    def transform(self, fn):
        new_mesh = ManifoldMesh(self.prec)
        for a, b, c in self.tris:
            new_mesh.add_tri(fn(self.verts[a]), fn(self.verts[b]), fn(self.verts[c]))
        return new_mesh

    def write_binary_stl(self, path, header_text="ITG2 Bass LED Ring 290mm Outward-Tab Dovetail"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        hdr = header_text.encode("ascii")[:80].ljust(80, b"\x00")
        with open(path, "wb") as f:
            f.write(hdr)
            f.write(struct.pack("<I", len(self.tris)))
            for a, b, c in self.tris:
                va, vb, vc = self.verts[a], self.verts[b], self.verts[c]
                n = norm(cross(sub(vb, va), sub(vc, va)))
                f.write(struct.pack("<3f3f3f3fH", *n, *va, *vb, *vc, 0))


def build_arc_mesh(center_for_bed=True, include_tab=True):
    """
    Build a 100% single-shell watertight 60° arc (290 mm OD) with:
      - Slim 4.5 mm main wall (R_IN=140.5 -> R_OUT=145.0)
      - Tapered inward-only dovetail bosses (R_BOSS=137.0 -> 8.0 mm thick at joints)
      - Male sliding dovetail on Left end, Female sliding dovetail socket on Right end
      - Continuous 0.8 mm outer alignment lip (Z = 0..5.0 mm)
      - Optional outward C-hook mounting tab (Z = 0..5.0 mm, R = 145.0 -> 155.5 mm)
        with 2 zip-tie through-holes when include_tab=True
      - Completely smooth 11.5 mm vertical outer LED lane on Z = 5.0..16.5 mm
    """
    t0 = 0.0
    t1 = 60.0 - BUTT_GAP_DEG

    # Inner boss transition angles
    t_bl_flat = t0 + BOSS_L_FLAT_DEG
    t_bl_end = t_bl_flat + BOSS_TAPER_DEG
    t_br_flat = t1 - BOSS_R_FLAT_DEG
    t_br_start = t_br_flat - BOSS_TAPER_DEG

    def inner_radius_at(th):
        if th <= t_bl_flat:
            return R_BOSS
        if th < t_bl_end:
            u = (th - t_bl_flat) / (t_bl_end - t_bl_flat)
            return R_BOSS + u * (R_IN - R_BOSS)
        if th <= t_br_start:
            return R_IN
        if th < t_br_flat:
            u = (th - t_br_start) / (t_br_flat - t_br_start)
            return R_IN + u * (R_BOSS - R_IN)
        return R_BOSS

    # Outward tab angular coordinates (centered at 30°)
    t_tab_c = 0.5 * (t0 + t1)
    t_tab_l = t_tab_c - TAB_HALF_DEG
    t_tab_r = t_tab_c + TAB_HALF_DEG

    deg_per_mm_hole = 180.0 / (math.pi * 0.5 * (HOLE_R0 + HOLE_R1))
    h_half_deg = 0.5 * HOLE_TANG_W * deg_per_mm_hole
    h1_l = t_tab_c - HOLE_OFFSET_DEG - h_half_deg
    h1_r = t_tab_c - HOLE_OFFSET_DEG + h_half_deg
    h2_l = t_tab_c + HOLE_OFFSET_DEG - h_half_deg
    h2_r = t_tab_c + HOLE_OFFSET_DEG + h_half_deg

    def linspace(a, b, n):
        return [a + (b - a) * i / n for i in range(n + 1)]

    # Exact outer theta samples (contains all tab & hole boundaries so zero T-junctions!)
    thetas_tab = sorted(set([round(x, 6) for x in (
        linspace(t_tab_l, h1_l, 2)
        + linspace(h1_l, h1_r, 3)
        + linspace(h1_r, h2_l, 2)
        + linspace(h2_l, h2_r, 3)
        + linspace(h2_r, t_tab_r, 2)
    )]))
    thetas_outer = sorted(set(
        [round(x, 6) for x in linspace(t0, t_tab_l, 24)]
        + thetas_tab
        + [round(x, 6) for x in linspace(t_tab_r, t1, 24)]
    ))
    thetas_inner = sorted(set(
        [round(x, 6) for x in linspace(t0, t_bl_flat, 3)]
        + [round(x, 6) for x in linspace(t_bl_flat, t_bl_end, 4)]
        + [round(x, 6) for x in linspace(t_bl_end, t_br_start, 40)]
        + [round(x, 6) for x in linspace(t_br_start, t_br_flat, 4)]
        + [round(x, 6) for x in linspace(t_br_flat, t1, 5)]
    ))

    def local_pt(theta_deg, dr, dt):
        rad = math.radians(theta_deg)
        er_x, er_y = math.cos(rad), math.sin(rad)
        et_x, et_y = -math.sin(rad), math.cos(rad)
        ox, oy = R_MID_JOINT * er_x, R_MID_JOINT * er_y
        return (ox + dr * er_x + dt * et_x, oy + dr * er_y + dt * et_y)

    right_end_pts = [
        polar2(R_OUT, t1),
        local_pt(t1, +0.5 * DT_NECK_FEM, 0.0),
        local_pt(t1, +0.5 * DT_HEAD_FEM, -DT_LEN_FEM),
        local_pt(t1, -0.5 * DT_HEAD_FEM, -DT_LEN_FEM),
        local_pt(t1, -0.5 * DT_NECK_FEM, 0.0),
        polar2(R_BOSS, t1),
    ]
    left_end_pts = [
        polar2(R_BOSS, t0),
        local_pt(t0, -0.5 * DT_NECK_MALE, 0.0),
        local_pt(t0, -0.5 * DT_HEAD_MALE, -DT_LEN_MALE),
        local_pt(t0, +0.5 * DT_HEAD_MALE, -DT_LEN_MALE),
        local_pt(t0, +0.5 * DT_NECK_MALE, 0.0),
        polar2(R_OUT, t0),
    ]

    outer_pts = [polar2(R_OUT, th) for th in thetas_outer]
    inner_pts = [polar2(inner_radius_at(th), th) for th in thetas_inner]
    inner_pts_rev = list(reversed(inner_pts))

    p_body = (
        outer_pts
        + right_end_pts[1:-1]
        + inner_pts_rev
        + left_end_pts[1:-1]
    )
    assert polygon_area_2d(p_body) > 0, "P_body must be CCW"

    mesh = ManifoldMesh(precision=5)
    z_bands = [(0.0, TAB_H), (TAB_H, HEIGHT)]

    # 1. Top & bottom caps of P_body
    body_tris = earclip_triangulate_2d(p_body)
    for i0, i1, i2 in body_tris:
        a, b, c = p_body[i0], p_body[i1], p_body[i2]
        mesh.add_tri((a[0], a[1], HEIGHT), (b[0], b[1], HEIGHT), (c[0], c[1], HEIGHT))
        mesh.add_tri((a[0], a[1], 0.0), (c[0], c[1], 0.0), (b[0], b[1], 0.0))

    # 2. Inner wall (split cleanly at TAB_H)
    for i in range(len(thetas_inner) - 1):
        pa, pb = inner_pts[i], inner_pts[i + 1]
        for za, zb in z_bands:
            mesh.add_quad((pb[0], pb[1], za), (pa[0], pa[1], za), (pa[0], pa[1], zb), (pb[0], pb[1], zb))

    # 3. Left & right dovetail vertical walls (split cleanly at TAB_H)
    for pts_end in (right_end_pts, left_end_pts):
        for i in range(len(pts_end) - 1):
            a, b = pts_end[i], pts_end[i + 1]
            for za, zb in z_bands:
                mesh.add_quad((a[0], a[1], za), (b[0], b[1], za), (b[0], b[1], zb), (a[0], a[1], zb))

    # 4. Upper outer wall (Z = TAB_H..HEIGHT -> completely smooth 11.5 mm cylinder for 10 mm COB strip!)
    for i in range(len(thetas_outer) - 1):
        o0, o1 = outer_pts[i], outer_pts[i + 1]
        mesh.add_quad((o0[0], o0[1], TAB_H), (o1[0], o1[1], TAB_H), (o1[0], o1[1], HEIGHT), (o0[0], o0[1], HEIGHT))

    # 5. Lower outer flange (Z = 0..TAB_H): unified polar grid over thetas_outer x [R_OUT, R_LIP, HOLE_R0, HOLE_R1, TAB_R_OUT]!
    #    - Everywhere along thetas_outer: R_OUT..R_LIP (0.8 mm alignment shelf) is solid
    #    - Inside [t_tab_l, t_tab_r]: extends all the way to TAB_R_OUT (155.5 mm) with 2 zip-tie holes!
    #    - Inner edge at R_OUT joins seamlessly into P_body (so no wall emitted at ir == 0!)
    ext_radii = [R_OUT, R_LIP, HOLE_R0, HOLE_R1, TAB_R_OUT]
    nt = len(thetas_outer) - 1
    nr = len(ext_radii) - 1
    ext_solid = [[False] * nr for _ in range(nt)]

    for it in range(nt):
        tm = 0.5 * (thetas_outer[it] + thetas_outer[it + 1])
        in_tab = include_tab and (t_tab_l <= tm <= t_tab_r)
        for ir in range(nr):
            rm = 0.5 * (ext_radii[ir] + ext_radii[ir + 1])
            if ir == 0:
                # Continuous 0.8 mm bottom alignment shelf all around the arc
                ext_solid[it][ir] = True
            elif in_tab:
                in_h1 = (h1_l <= tm <= h1_r) and (HOLE_R0 <= rm <= HOLE_R1)
                in_h2 = (h2_l <= tm <= h2_r) and (HOLE_R0 <= rm <= HOLE_R1)
                ext_solid[it][ir] = not (in_h1 or in_h2)

    def is_ext(it, ir):
        if it < 0 or it >= nt or ir < 0 or ir >= nr:
            return False
        return ext_solid[it][ir]

    for it in range(nt):
        ta, tb = thetas_outer[it], thetas_outer[it + 1]
        for ir in range(nr):
            if not ext_solid[it][ir]:
                continue
            r0, r1 = ext_radii[ir], ext_radii[ir + 1]
            p00 = polar2(r0, ta)
            p10 = polar2(r0, tb)
            p01 = polar2(r1, ta)
            p11 = polar2(r1, tb)

            # Top (Z = TAB_H, +Z) and Bottom (Z = 0, -Z)
            mesh.add_quad((p00[0], p00[1], TAB_H), (p01[0], p01[1], TAB_H), (p11[0], p11[1], TAB_H), (p10[0], p10[1], TAB_H))
            mesh.add_quad((p00[0], p00[1], 0.0), (p10[0], p10[1], 0.0), (p11[0], p11[1], 0.0), (p01[0], p01[1], 0.0))

            # -theta wall
            if not is_ext(it - 1, ir):
                mesh.add_quad((p00[0], p00[1], 0.0), (p01[0], p01[1], 0.0), (p01[0], p01[1], TAB_H), (p00[0], p00[1], TAB_H))
            # +theta wall
            if not is_ext(it + 1, ir):
                mesh.add_quad((p11[0], p11[1], 0.0), (p10[0], p10[1], 0.0), (p10[0], p10[1], TAB_H), (p11[0], p11[1], TAB_H))
            # -r wall (skip ir == 0 because it joins seamlessly into P_body at R_OUT!)
            if ir > 0 and not is_ext(it, ir - 1):
                mesh.add_quad((p10[0], p10[1], 0.0), (p00[0], p00[1], 0.0), (p00[0], p00[1], TAB_H), (p10[0], p10[1], TAB_H))
            # +r wall
            if not is_ext(it, ir + 1):
                mesh.add_quad((p01[0], p01[1], 0.0), (p11[0], p11[1], 0.0), (p11[0], p11[1], TAB_H), (p01[0], p01[1], TAB_H))

    if not center_for_bed:
        return mesh

    mid_deg = 0.5 * (t0 + t1) - 1.0
    rot_rad = math.radians(90.0 - mid_deg)
    cr, sr = math.cos(rot_rad), math.sin(rot_rad)
    rotated = mesh.transform(lambda p: (p[0] * cr - p[1] * sr, p[0] * sr + p[1] * cr, p[2]))
    stats0 = rotated.verify()
    cx = 0.5 * (stats0["bbox"][0][0] + stats0["bbox"][0][1])
    cy = 0.5 * (stats0["bbox"][1][0] + stats0["bbox"][1][1])
    return rotated.transform(lambda p: (p[0] - cx, p[1] - cy, p[2]))


def write_bambu_3mf(mesh_tab, mesh_plain, path_3mf, bed_center_x=90.0):
    """
    Write a standards-compliant 3MF with 3 tabbed arcs + 3 plain arcs (1 complete
    speaker ring) nested cleanly on ONE Bambu Lab A1 Mini (180x180 mm) plate.
    """
    # Place 3 plain arcs on the bottom half (tighter vertical footprint) and 3 tabbed arcs above
    # Check exact Y centers so every gap is >= 7 mm and all parts stay well inside 15..165 mm!
    placements = [
        # (object_id, y_center)
        (2, 32.0),   # Plain 1
        (2, 53.0),   # Plain 2
        (2, 74.0),   # Plain 3
        (1, 102.0),  # Tabbed 1
        (1, 125.0),  # Tabbed 2
        (1, 148.0),  # Tabbed 3
    ]

    content_types_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="application/octet-stream"/>
</Types>
"""

    rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""

    def mesh_xml_block(obj_id, mesh):
        v_lines = [f'          <vertex x="{v[0]:.5f}" y="{v[1]:.5f}" z="{v[2]:.5f}"/>' for v in mesh.verts]
        t_lines = [f'          <triangle v1="{a}" v2="{b}" v3="{c}"/>' for (a, b, c) in mesh.tris]
        return "\n".join([
            f'    <object id="{obj_id}" type="model">',
            '      <mesh>',
            '        <vertices>',
            *v_lines,
            '        </vertices>',
            '        <triangles>',
            *t_lines,
            '        </triangles>',
            '      </mesh>',
            '    </object>',
        ])

    item_lines = [
        f'    <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {bed_center_x:.2f} {y:.2f} 0.00" printable="1"/>'
        for oid, y in placements
    ]

    model_xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
        '  <metadata name="Application">BambuStudio-02.00.01.50</metadata>',
        '  <metadata name="Title">ITG2 Bass LED Ring 290mm (3x Tabbed + 3x Plain Arcs - A1 Mini)</metadata>',
        '  <metadata name="Description">290mm OD slim 4.5mm wall. Alternate Tabbed and Plain pieces when assembling.</metadata>',
        '  <resources>',
        mesh_xml_block(1, mesh_tab),
        mesh_xml_block(2, mesh_plain),
        '  </resources>',
        '  <build>',
        *item_lines,
        '  </build>',
        '</model>',
        '',
    ])

    inst_counts = {1: 0, 2: 0}
    inst_blocks = []
    for idx, (oid, _y) in enumerate(placements):
        iid = inst_counts[oid]
        inst_counts[oid] += 1
        inst_blocks.append(f"""    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="{iid}"/>
      <metadata key="identify_id" value="{idx + 1}"/>
    </model_instance>""")

    model_settings_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="1">
    <metadata key="name" value="itg2_bass_led_ring_290mm_arc_tab"/>
    <metadata key="extruder" value="1"/>
    <metadata key="wall_loops" value="4"/>
    <metadata key="sparse_infill_density" value="20%"/>
    <metadata key="sparse_infill_pattern" value="gyroid"/>
    <metadata key="enable_support" value="0"/>
    <part id="1" subtype="normal_part">
      <metadata key="name" value="itg2_bass_led_ring_290mm_arc_tab"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="extruder" value="1"/>
    </part>
  </object>
  <object id="2">
    <metadata key="name" value="itg2_bass_led_ring_290mm_arc_plain"/>
    <metadata key="extruder" value="1"/>
    <metadata key="wall_loops" value="4"/>
    <metadata key="sparse_infill_density" value="20%"/>
    <metadata key="sparse_infill_pattern" value="gyroid"/>
    <metadata key="enable_support" value="0"/>
    <part id="1" subtype="normal_part">
      <metadata key="name" value="itg2_bass_led_ring_290mm_arc_plain"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="extruder" value="1"/>
    </part>
  </object>
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="ITG2 Bass LED Ring 290mm (3x Tabbed + 3x Plain)"/>
    <metadata key="locked" value="false"/>
{chr(10).join(inst_blocks)}
  </plate>
</config>
"""

    for payload in (content_types_xml, rels_xml, model_xml, model_settings_xml):
        ET.fromstring(payload)

    os.makedirs(os.path.dirname(path_3mf), exist_ok=True)
    with zipfile.ZipFile(path_3mf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", model_xml)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)


if __name__ == "__main__":
    mesh_tab = build_arc_mesh(center_for_bed=True, include_tab=True)
    mesh_plain = build_arc_mesh(center_for_bed=True, include_tab=False)

    for label, m in [("Tabbed", mesh_tab), ("Plain", mesh_plain)]:
        stats = m.verify()
        print(f"{label} mesh verification:", stats)
        assert stats["open_edges"] == 0, f"{label} has {stats['open_edges']} open edges!"
        assert stats["non_manifold_edges"] == 0, f"{label} has {stats['non_manifold_edges']} non-manifold edges!"
        assert stats["volume_mm3"] > 0, f"{label} inverted normals!"

    out_root = Path(__file__).resolve().parent.parent
    stl_dir = out_root / "stl"
    threemf_dir = out_root / "3mf"
    stl_dir.mkdir(parents=True, exist_ok=True)
    threemf_dir.mkdir(parents=True, exist_ok=True)

    stl_tab = str(stl_dir / "itg2_bass_led_ring_290mm_arc_tab.stl")
    stl_plain = str(stl_dir / "itg2_bass_led_ring_290mm_arc_plain.stl")
    mesh_tab.write_binary_stl(stl_tab, "ITG2 Bass LED Ring 290mm 60deg Arc WITH C-Hook Tab")
    mesh_plain.write_binary_stl(stl_plain, "ITG2 Bass LED Ring 290mm 60deg Arc PLAIN")
    print(f"Wrote tabbed STL: {stl_tab} ({os.path.getsize(stl_tab)} bytes)")
    print(f"Wrote plain  STL: {stl_plain} ({os.path.getsize(stl_plain)} bytes)")

    path_3mf = str(threemf_dir / "itg2_bass_led_ring_290mm_a1_mini.3mf")
    write_bambu_3mf(mesh_tab, mesh_plain, path_3mf)
    print(f"Wrote Bambu Studio 3MF (3x Tab + 3x Plain): {path_3mf} ({os.path.getsize(path_3mf)} bytes)")
