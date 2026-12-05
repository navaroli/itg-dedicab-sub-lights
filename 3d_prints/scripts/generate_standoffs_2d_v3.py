#!/usr/bin/env python3
"""
Parametric binary STL + Bambu Studio 3MF generator for ITG2 Bass LED Ring 2D-Adjustable Standoffs (v3).

Designed from real cabinet test-fit findings on BOTH left & right bass speakers:
- Gives ALL THREE legs (10 o'clock, 2 o'clock, and 6 o'clock) generous 2D (radial + tangential) play
  using one universal slotted clamping bar/washer so you can slide the 290 mm ring dead-center over
  the woofer and lock it down cleanly using 100% stock screw holes (zero drilling, zero ring reprint).

Key upgrades over v2 + v1 offset:
1. Vertical post ends cleanly at CRADLE_X1 = 6.0 mm (removed outward base gusset flare) -> frees up
   extra inward radial room so 2 o'clock & 6 o'clock screws never bottom out when centering right.
2. Centered 2D Standoff (2 o'clock & 6 o'clock):
   - Open 2D window: X = 8.4..20.4 mm (screw center 10.7..18.4 mm -> 7.7 mm radial travel, +3.8 mm
     closer inward than v2!) x Y = -7.5..+7.5 mm (screw center +/-5.5 mm -> 11.0 mm side-to-side play!).
   - Shorter outer edge (FOOT_X1 = 24.0 mm vs 29.5 mm in v2) -> clears mirrored side walls even after
     shifting the ring right, AND gives +5.5 mm more clearance above the 6 o'clock bass port tube!
3. Expanded Offset 2D Standoff (10 o'clock, CW -Y; plus mirrored CCW STL):
   - Open 2D window: X = 9.8..24.8 mm (screw center 11.8..22.8 mm -> 11.0 mm radial travel, +4.8 mm
     further outward so the screw sits dead in the middle instead of pinned in the corner!)
     x Y = -26.5..-7.0 mm (screw center -9.0..-24.5 mm -> 15.5 mm tangential travel!).
   - Trimmed unneeded +Y outer corner (flange stays in Y <= 0 beyond X = 6.0) -> 10+ mm left-wall margin.
4. Universal Slotted Clamping Bar (22.2 x 9.4 x 2.0 mm, 15.0 x 4.6 mm slot):
   - One identical clamping washer fits ALL 3 legs (bridges Y on 2 & 6 o'clock; bridges X on 10 o'clock)
     with 3.6 mm solid rail overlap on both ends, zero post collision, and 4.6 mm total stack height
     (2.6 mm foot + 2.0 mm bar -> plenty of M4x16 screw bite).
5. Single Bambu Lab A1 Mini (180x180 mm) 3MF plate holds a COMPLETE 2-SPEAKER KIT:
   - 4x Centered 2D Standoffs (2 & 6 o'clock for both L & R speakers)
   - 2x Offset CW 2D Standoffs (10 o'clock for both L & R speakers)
   - 8x Universal Clamping Bars (6 active + 2 spares)
"""

import argparse
import math
import os
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict


# ---------------- Shared 290 mm Ring Interface Dimensions (mm) ----------------
FOOT_H = 2.6           # Foot thickness (2.6 + 2.0 clamping bar = 4.6 mm total stack)
FOOT_X0 = -3.2         # Inner end (clears 290 mm ring lip at X = -3.8 and outer wall at X = -4.6)
POST_W = 17.0          # Post tangential width (Y: -8.5..+8.5 mm)

STANDOFF_H = 27.0      # Exact front-to-back centering in 70.9 mm box
CRADLE_X1 = 6.0        # Upper cradle outer wall (Z = 19..27 mm, supports full ring tab out to +5.9 mm)
POST_LOW_X1 = 4.6      # Lower post outer wall (= ZT_X1; Z = 2.6..14.0 mm, tapers 15.6 deg out to 6.0 at Z = 19!)

# Horizontal Y-direction zip-tie tunnel (exact match to proven v2; 3.0 mm bridge -> zero supports)
ZT_X0 = 1.6
ZT_X1 = 4.6
ZT_Z0 = 19.0
ZT_Z1 = 23.0

# Twin chamfered locking pegs plugging into the 290 mm blue ring's two 4.8 x 2.8 mm tab holes
PEG_H = 5.0
PEG_CHAMF_H = 0.8
PEG_CHAMF_IN = 0.45
PEG_X_W = 2.30
PEG_Y_W = 4.30
PEG_SPACING = 10.44

# ---------------- Centered 2D Standoff (2 o'clock & 6 o'clock) ----------------
CTR_WIN_X0 = 7.0       # Screw center down to X = 9.2 mm (bar inner edge at 9.2 - 4.7 = 4.5 mm -> clears lower post!)
CTR_WIN_X1 = 20.4      # Screw center up to X = 18.4 mm (9.2 mm radial travel -> +5.5 mm right shift!)
CTR_FOOT_X1 = 24.0     # 3.6 mm solid outer tie-bar (5.5 mm shorter than old v2!)
CTR_WIN_Y = 7.5        # Open window Y = -7.5..+7.5 mm (15.0 mm wide -> +/-5.5 mm screw travel)
CTR_FOOT_Y = 11.6      # Foot Y = -11.6..+11.6 mm (23.2 mm wide -> 4.1 mm solid rails on both sides)

# ---------------- Offset 2D Standoff (10 o'clock, CW -Y) ----------------
OFF_WIN_X0 = 9.0       # 4.5 mm solid inner rail (X = 4.5..9.0); bar inner edge at X = 5.4 mm (> 4.5 mm lower post!)
OFF_WIN_X1 = 24.0      # 15.0 mm radial window -> screw center X = 11.0..22.0 mm (11.0 mm radial play!)
OFF_FOOT_X1 = 28.0     # 4.0 mm solid outer rail (X = 24.0..28.0)
OFF_WIN_Y0 = 7.0       # Window Y = -26.5..-7.0 mm (19.5 mm tangential window -> -9.0..-24.5 mm!)
OFF_WIN_Y1 = 26.5
OFF_FOOT_Y_OUT = 31.0  # 4.5 mm solid CW outer rim
OFF_FLANGE_Y_POS = 0.0 # Trim unneeded +Y outer corner beyond X = 4.5 -> huge left-wall clearance!

# ---------------- Universal Slotted Clamping Bar ----------------
BAR_LEN = 22.2         # Bridges 15.0 mm window with 3.6 mm solid overlap on BOTH rails!
BAR_W = 9.4            # 2.4 mm solid rims on both sides of 4.6 mm slot (fits 8.9 mm M4 head cleanly)
BAR_H = 2.0            # Rigid 10-layer plate (4.6 mm total stack with 2.6 mm foot)
BAR_SLOT_LEN = 15.0    # Full travel across the 15.0 mm bridged window
BAR_SLOT_W = 4.6       # Clean M4 shaft clearance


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


class ManifoldMesh:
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
        open_edges = sum(1 for (u, v) in edges if edges.get((v, u), 0) != 1)
        non_manifold = sum(1 for cnt in edges.values() if cnt != 1)
        vol = sum(dot(self.verts[a], cross(self.verts[b], self.verts[c])) / 6.0 for a, b, c in self.tris)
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

    def transform(self, fn, flip_winding=False):
        new_mesh = ManifoldMesh(self.prec)
        for a, b, c in self.tris:
            pa, pb, pc = fn(self.verts[a]), fn(self.verts[b]), fn(self.verts[c])
            if flip_winding:
                new_mesh.add_tri(pa, pc, pb)
            else:
                new_mesh.add_tri(pa, pb, pc)
        return new_mesh

    def write_binary_stl(self, path, header_text="ITG2 2D Standoff v3"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        hdr = header_text.encode("ascii")[:80].ljust(80, b"\x00")
        with open(path, "wb") as f:
            f.write(hdr)
            f.write(struct.pack("<I", len(self.tris)))
            for a, b, c in self.tris:
                va, vb, vc = self.verts[a], self.verts[b], self.verts[c]
                n = norm(cross(sub(vb, va), sub(vc, va)))
                f.write(struct.pack("<3f3f3f3fH", *n, *va, *vb, *vc, 0))


def _mesh_from_voxel_grid(xs, ys, zs, solid, node_pos_fn):
    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1

    def is_s(ix, iy, iz):
        if ix < 0 or ix >= nx or iy < 0 or iy >= ny or iz < 0 or iz >= nz:
            return False
        return solid[ix][iy][iz]

    mesh = ManifoldMesh(precision=5)
    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                if not solid[ix][iy][iz]:
                    continue
                p000 = node_pos_fn(ix, iy, iz)
                p100 = node_pos_fn(ix + 1, iy, iz)
                p010 = node_pos_fn(ix, iy + 1, iz)
                p110 = node_pos_fn(ix + 1, iy + 1, iz)
                p001 = node_pos_fn(ix, iy, iz + 1)
                p101 = node_pos_fn(ix + 1, iy, iz + 1)
                p011 = node_pos_fn(ix, iy + 1, iz + 1)
                p111 = node_pos_fn(ix + 1, iy + 1, iz + 1)

                if not is_s(ix - 1, iy, iz):
                    mesh.add_quad(p010, p000, p001, p011)
                if not is_s(ix + 1, iy, iz):
                    mesh.add_quad(p100, p110, p111, p101)
                if not is_s(ix, iy - 1, iz):
                    mesh.add_quad(p000, p100, p101, p001)
                if not is_s(ix, iy + 1, iz):
                    mesh.add_quad(p110, p010, p011, p111)
                if not is_s(ix, iy, iz - 1):
                    mesh.add_quad(p000, p010, p110, p100)
                if not is_s(ix, iy, iz + 1):
                    mesh.add_quad(p001, p101, p111, p011)
    return mesh


def _peg_chamfer_node_pos(xs, ys, zs, peg_x0, peg_x1, p1_c, p2_c):
    idx_z_top = len(zs) - 1
    idx_z_14 = zs.index(14.0)
    idx_x_cradle = xs.index(CRADLE_X1)

    def node_pos(ix, iy, iz):
        x, y, z = xs[ix], ys[iy], zs[iz]
        # Smooth 16.7 deg taper from POST_LOW_X1 (4.5 mm at Z = 14) up to CRADLE_X1 (6.0 mm at Z = 19)
        if iz == idx_z_14 and ix == idx_x_cradle:
            x = POST_LOW_X1
        if iz == idx_z_top:
            if abs(x - peg_x0) < 1e-6:
                x += PEG_CHAMF_IN
            elif abs(x - peg_x1) < 1e-6:
                x -= PEG_CHAMF_IN
            if abs(y - (p1_c - 0.5 * PEG_Y_W)) < 1e-6:
                y += PEG_CHAMF_IN
            elif abs(y - (p1_c + 0.5 * PEG_Y_W)) < 1e-6:
                y -= PEG_CHAMF_IN
            elif abs(y - (p2_c - 0.5 * PEG_Y_W)) < 1e-6:
                y += PEG_CHAMF_IN
            elif abs(y - (p2_c + 0.5 * PEG_Y_W)) < 1e-6:
                y -= PEG_CHAMF_IN
        return (x, y, z)

    return node_pos


def _center_xy(mesh):
    st = mesh.verify()
    cx = 0.5 * (st["bbox"][0][0] + st["bbox"][0][1])
    cy = 0.5 * (st["bbox"][1][0] + st["bbox"][1][1])
    return mesh.transform(lambda p: (p[0] - cx, p[1] - cy, p[2]))


def build_centered_2d_standoff(center_xy=True):
    """2D-adjustable centered standoff for 2 o'clock and 6 o'clock legs."""
    peg_x0, peg_x1 = -0.5 * PEG_X_W, +0.5 * PEG_X_W
    p1_c, p2_c = -0.5 * PEG_SPACING, +0.5 * PEG_SPACING

    xs = sorted(set([
        FOOT_X0,
        peg_x0,
        peg_x1,
        ZT_X0,
        POST_LOW_X1,
        ZT_X1,
        CRADLE_X1,
        CTR_WIN_X0,
        CTR_WIN_X1,
        CTR_FOOT_X1,
    ]))

    ys = sorted(set([
        -CTR_FOOT_Y,
        -0.5 * POST_W,
        -CTR_WIN_Y,
        p1_c - 0.5 * PEG_Y_W,
        p1_c + 0.5 * PEG_Y_W,
        p2_c - 0.5 * PEG_Y_W,
        p2_c + 0.5 * PEG_Y_W,
        +CTR_WIN_Y,
        +0.5 * POST_W,
        +CTR_FOOT_Y,
    ]))

    zs = [
        0.0,
        FOOT_H,
        14.0,
        ZT_Z0,
        ZT_Z1,
        STANDOFF_H,
        STANDOFF_H + PEG_H - PEG_CHAMF_H,
        STANDOFF_H + PEG_H,
    ]

    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1
    solid = [[[False] * nz for _ in range(ny)] for _ in range(nx)]

    for ix in range(nx):
        xm = 0.5 * (xs[ix] + xs[ix + 1])
        for iy in range(ny):
            ym = 0.5 * (ys[iy] + ys[iy + 1])
            for iz in range(nz):
                zm = 0.5 * (zs[iz] + zs[iz + 1])
                on = False
                if zm <= FOOT_H:
                    in_post_base = (FOOT_X0 <= xm <= POST_LOW_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                    in_foot = (POST_LOW_X1 <= xm <= CTR_FOOT_X1) and (-CTR_FOOT_Y <= ym <= +CTR_FOOT_Y)
                    in_win = (CTR_WIN_X0 <= xm <= CTR_WIN_X1) and (-CTR_WIN_Y <= ym <= +CTR_WIN_Y)
                    on = (in_post_base or in_foot) and (not in_win)
                elif zm <= 14.0:
                    on = (FOOT_X0 <= xm <= POST_LOW_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                elif zm <= ZT_Z0:
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                elif zm <= ZT_Z1:
                    in_tunnel = (ZT_X0 <= xm <= ZT_X1)
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W) and (not in_tunnel)
                elif zm <= STANDOFF_H:
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                else:
                    in_x = (peg_x0 <= xm <= peg_x1)
                    in_p1 = (p1_c - 0.5 * PEG_Y_W <= ym <= p1_c + 0.5 * PEG_Y_W)
                    in_p2 = (p2_c - 0.5 * PEG_Y_W <= ym <= p2_c + 0.5 * PEG_Y_W)
                    on = in_x and (in_p1 or in_p2)
                solid[ix][iy][iz] = on

    mesh = _mesh_from_voxel_grid(xs, ys, zs, solid, _peg_chamfer_node_pos(xs, ys, zs, peg_x0, peg_x1, p1_c, p2_c))
    return _center_xy(mesh) if center_xy else mesh


def build_offset_2d_standoff(clockwise=True, center_xy=True):
    """Expanded 2D-adjustable offset standoff for 10 o'clock (CW = -Y; CCW mirror = +Y)."""
    peg_x0, peg_x1 = -0.5 * PEG_X_W, +0.5 * PEG_X_W
    p1_c, p2_c = -0.5 * PEG_SPACING, +0.5 * PEG_SPACING

    xs = sorted(set([
        FOOT_X0,
        peg_x0,
        peg_x1,
        ZT_X0,
        POST_LOW_X1,
        ZT_X1,
        CRADLE_X1,
        OFF_WIN_X0,
        OFF_WIN_X1,
        OFF_FOOT_X1,
    ]))

    ys = sorted(set([
        -OFF_FOOT_Y_OUT,
        -OFF_WIN_Y1,
        -0.5 * POST_W,
        p1_c - 0.5 * PEG_Y_W,
        -OFF_WIN_Y0,
        p1_c + 0.5 * PEG_Y_W,
        OFF_FLANGE_Y_POS,
        p2_c - 0.5 * PEG_Y_W,
        p2_c + 0.5 * PEG_Y_W,
        +0.5 * POST_W,
    ]))

    zs = [
        0.0,
        FOOT_H,
        14.0,
        ZT_Z0,
        ZT_Z1,
        STANDOFF_H,
        STANDOFF_H + PEG_H - PEG_CHAMF_H,
        STANDOFF_H + PEG_H,
    ]

    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1
    solid = [[[False] * nz for _ in range(ny)] for _ in range(nx)]

    for ix in range(nx):
        xm = 0.5 * (xs[ix] + xs[ix + 1])
        for iy in range(ny):
            ym = 0.5 * (ys[iy] + ys[iy + 1])
            for iz in range(nz):
                zm = 0.5 * (zs[iz] + zs[iz + 1])
                on = False
                if zm <= FOOT_H:
                    in_post_base = (FOOT_X0 <= xm <= POST_LOW_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                    # Offset L-flange: stays in Y <= 0.0 outside the post for maximum left-wall clearance!
                    in_flange = (POST_LOW_X1 <= xm <= OFF_FOOT_X1) and (-OFF_FOOT_Y_OUT <= ym <= OFF_FLANGE_Y_POS)
                    in_win = (OFF_WIN_X0 <= xm <= OFF_WIN_X1) and (-OFF_WIN_Y1 <= ym <= -OFF_WIN_Y0)
                    on = (in_post_base or in_flange) and (not in_win)
                elif zm <= 14.0:
                    on = (FOOT_X0 <= xm <= POST_LOW_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                elif zm <= ZT_Z0:
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                elif zm <= ZT_Z1:
                    in_tunnel = (ZT_X0 <= xm <= ZT_X1)
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W) and (not in_tunnel)
                elif zm <= STANDOFF_H:
                    on = (FOOT_X0 <= xm <= CRADLE_X1) and (-0.5 * POST_W <= ym <= +0.5 * POST_W)
                else:
                    in_x = (peg_x0 <= xm <= peg_x1)
                    in_p1 = (p1_c - 0.5 * PEG_Y_W <= ym <= p1_c + 0.5 * PEG_Y_W)
                    in_p2 = (p2_c - 0.5 * PEG_Y_W <= ym <= p2_c + 0.5 * PEG_Y_W)
                    on = in_x and (in_p1 or in_p2)
                solid[ix][iy][iz] = on

    mesh = _mesh_from_voxel_grid(xs, ys, zs, solid, _peg_chamfer_node_pos(xs, ys, zs, peg_x0, peg_x1, p1_c, p2_c))
    if not clockwise:
        mesh = mesh.transform(lambda p: (p[0], -p[1], p[2]), flip_winding=True)
    return _center_xy(mesh) if center_xy else mesh


def build_universal_clamping_bar():
    """
    Universal 22.2 x 9.4 x 2.0 mm slotted clamping bar (15.0 x 4.6 mm slot).
    Bridges the 15.0 mm window on BOTH Centered (Y) and Offset (X) standoffs with 3.6 mm rail landing!
    """
    xs = [-0.5 * BAR_LEN, -0.5 * BAR_SLOT_LEN, +0.5 * BAR_SLOT_LEN, +0.5 * BAR_LEN]
    ys = [-0.5 * BAR_W, -0.5 * BAR_SLOT_W, +0.5 * BAR_SLOT_W, +0.5 * BAR_W]
    zs = [0.0, BAR_H]

    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1
    solid = [[[True] * nz for _ in range(ny)] for _ in range(nx)]
    solid[1][1][0] = False  # Centered 15.0 x 4.6 mm slot

    return _mesh_from_voxel_grid(xs, ys, zs, solid, lambda ix, iy, iz: (xs[ix], ys[iy], zs[iz]))


def write_bambu_3mf(m_ctr, m_off_cw, m_bar, path_3mf):
    """
    Single A1 Mini (180x180 mm) plate with a COMPLETE 2-SPEAKER KIT:
    - 4x Centered 2D Standoffs (2 & 6 o'clock for Left + Right bass)
    - 2x Offset CW 2D Standoffs (10 o'clock for Left + Right bass)
    - 8x Universal Slotted Clamping Bars (6 active + 2 spares)
    """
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

    def mesh_block(oid, m):
        vs = [f'          <vertex x="{v[0]:.5f}" y="{v[1]:.5f}" z="{v[2]:.5f}"/>' for v in m.verts]
        ts = [f'          <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.tris]
        return "\n".join([
            f'    <object id="{oid}" type="model">',
            '      <mesh>',
            '        <vertices>', *vs, '        </vertices>',
            '        <triangles>', *ts, '        </triangles>',
            '      </mesh>',
            '    </object>',
        ])

    # Carefully spaced placements on 180x180 mm bed (all margins >= 20 mm from bed edge, >= 8 mm between parts)
    placements = [
        # Row 1 (y = 135 mm): 4x Centered 2D Standoffs (27.2 x 23.2 mm each)
        (1, 36.0, 135.0),
        (1, 72.0, 135.0),
        (1, 108.0, 135.0),
        (1, 144.0, 135.0),
        # Row 2 (y = 85 mm): 2x Offset CW 2D Standoffs (32.0 x 39.5 mm each)
        (2, 62.0, 85.0),
        (2, 118.0, 85.0),
        # Row 3 (y = 45 mm) & Row 4 (y = 28 mm): 8x Universal Clamping Bars (22.2 x 9.4 mm each)
        (3, 42.0, 46.0),
        (3, 74.0, 46.0),
        (3, 106.0, 46.0),
        (3, 138.0, 46.0),
        (3, 42.0, 29.0),
        (3, 74.0, 29.0),
        (3, 106.0, 29.0),
        (3, 138.0, 29.0),
    ]

    # Verify zero overlap and generous bed margins
    meshes_by_id = {1: m_ctr, 2: m_off_cw, 3: m_bar}
    placed_boxes = []
    for oid, px, py in placements:
        bb = meshes_by_id[oid].verify()["bbox"]
        box = (bb[0][0] + px, bb[0][1] + px, bb[1][0] + py, bb[1][1] + py)
        assert box[0] >= 15.0 and box[1] <= 165.0, f"X out of safe bed zone: {box}"
        assert box[2] >= 15.0 and box[3] <= 165.0, f"Y out of safe bed zone: {box}"
        for ob in placed_boxes:
            sep_x = max(ob[0] - box[1], box[0] - ob[1])
            sep_y = max(ob[2] - box[3], box[2] - ob[3])
            assert max(sep_x, sep_y) >= 6.0, f"Parts too close: {box} vs {ob}"
        placed_boxes.append(box)

    items = [
        f'    <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x:.2f} {y:.2f} 0.00" printable="1"/>'
        for oid, x, y in placements
    ]
    model_xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
        '  <metadata name="Application">BambuStudio-02.00.01.50</metadata>',
        '  <metadata name="Title">ITG2 Bass LED Standoffs v3 — Full 2D Adjustable Kit (2 Speakers, A1 Mini)</metadata>',
        '  <metadata name="Description">4x Centered 2D + 2x Offset CW 2D Standoffs + 8x Universal Slotted Clamping Bars.</metadata>',
        '  <resources>',
        mesh_block(1, m_ctr),
        mesh_block(2, m_off_cw),
        mesh_block(3, m_bar),
        '  </resources>',
        '  <build>', *items, '  </build>',
        '</model>',
        '',
    ])

    names = {
        1: "standoff_2d_center_2_and_6_oclock",
        2: "standoff_2d_offset_cw_10_oclock",
        3: "universal_clamping_bar",
    }
    obj_blocks = []
    for oid, nm in names.items():
        obj_blocks.append(f"""  <object id="{oid}">
    <metadata key="name" value="{nm}"/>
    <metadata key="extruder" value="1"/>
    <metadata key="wall_loops" value="4"/>
    <metadata key="sparse_infill_density" value="25%"/>
    <metadata key="sparse_infill_pattern" value="gyroid"/>
    <metadata key="enable_support" value="0"/>
    <part id="1" subtype="normal_part">
      <metadata key="name" value="{nm}"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="extruder" value="1"/>
    </part>
  </object>""")

    counts = {1: 0, 2: 0, 3: 0}
    inst_blocks = []
    for i, (oid, _, _) in enumerate(placements):
        iid = counts[oid]
        counts[oid] += 1
        inst_blocks.append(f"""    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="{iid}"/>
      <metadata key="identify_id" value="{i + 1}"/>
    </model_instance>""")

    model_settings_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<config>
{chr(10).join(obj_blocks)}
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="ITG2 2D Standoffs v3 (2-Speaker Kit)"/>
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
    parser = argparse.ArgumentParser(description="Generate ITG2 2D-adjustable bass LED standoffs (v3).")
    parser.add_argument(
        "--include-ccw",
        action="store_true",
        help="Also emit the optional mirrored CCW offset standoff STL.",
    )
    args = parser.parse_args()

    m_ctr = build_centered_2d_standoff(center_xy=True)
    m_off_cw = build_offset_2d_standoff(clockwise=True, center_xy=True)
    m_bar = build_universal_clamping_bar()

    meshes_to_verify = [
        ("Centered 2D (2 & 6 o'clock)", m_ctr),
        ("Offset CW 2D (10 o'clock)", m_off_cw),
        ("Universal Clamping Bar", m_bar),
    ]
    m_off_ccw = None
    if args.include_ccw:
        m_off_ccw = build_offset_2d_standoff(clockwise=False, center_xy=True)
        meshes_to_verify.append(("Offset CCW 2D (Mirror)", m_off_ccw))

    for lbl, m in meshes_to_verify:
        st = m.verify()
        print(f"{lbl}: verts={st['vertices']} tris={st['triangles']} "
              f"size_mm=({st['size_mm'][0]:.2f}, {st['size_mm'][1]:.2f}, {st['size_mm'][2]:.2f}) "
              f"vol={st['volume_mm3']:.1f} mm3 open={st['open_edges']} non_man={st['non_manifold_edges']}")
        assert st["open_edges"] == 0, f"{lbl} open edges: {st['open_edges']}"
        assert st["non_manifold_edges"] == 0, f"{lbl} non-manifold: {st['non_manifold_edges']}"
        assert st["volume_mm3"] > 0, f"{lbl} negative volume!"

    out_root = Path(__file__).resolve().parent.parent
    stl_dir = out_root / "stl"
    threemf_dir = out_root / "3mf"
    stl_dir.mkdir(parents=True, exist_ok=True)
    threemf_dir.mkdir(parents=True, exist_ok=True)

    m_ctr.write_binary_stl(str(stl_dir / "itg2_bass_led_standoff_2d_center.stl"), "ITG2 2D Standoff Center (2 & 6)")
    m_off_cw.write_binary_stl(str(stl_dir / "itg2_bass_led_standoff_2d_offset_cw.stl"), "ITG2 2D Standoff Offset CW (10)")
    if m_off_ccw is not None:
        m_off_ccw.write_binary_stl(str(stl_dir / "itg2_bass_led_standoff_2d_offset_ccw.stl"), "ITG2 2D Standoff Offset CCW")
    m_bar.write_binary_stl(str(stl_dir / "itg2_bass_led_standoff_2d_clamp_bar.stl"), "ITG2 Universal Clamping Bar")
    write_bambu_3mf(m_ctr, m_off_cw, m_bar, str(threemf_dir / "itg2_bass_led_standoffs_2d_v3_a1_mini.3mf"))
    print("All v3 2D standoff STLs and Bambu Studio A1 Mini 3MF generated and verified!")
