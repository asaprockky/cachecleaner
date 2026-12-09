"""
APEX DOCK - modular gaming desk station (3D-printable).

Layout, left to right: lightning-bolt headphone tower, controller cradle, phone
stand. Nothing stands in front of anything else.
Holds: over-ear headphones, a game controller (DualSense / Xbox / Switch Pro),
a phone (portrait or landscape, with a cable pass-through), Switch game cards /
SD cards, USB sticks, small stuff (AirPods, keys) and 3 cables.
Has a channel under the base for a 10 mm LED strip (underglow).

Run:   pip install manifold3d trimesh numpy matplotlib
       python generate.py
Out:   stl/       print-ready parts, already laid in the best print orientation
       preview/   assembled parts in their real positions (for viewers)

All sizes are in millimetres. Change the PARAMETERS block and re-run.
"""

import os
import numpy as np
import trimesh
from manifold3d import CrossSection, FillRule, JoinType, Manifold, OpType
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

# ============================== PARAMETERS ==============================
NAME_TEXT = "PLAYER 1"   # engraved on the front face ("" to disable)

BASE_W, BASE_D, BASE_H = 290.0, 160.0, 18.0   # fits a 300 x 320 bed (Bambu H2C / H2D)
CORNER = 22.0            # 45-degree corner cut of the octagon footprint
TOP_CH = 4.0             # chamfer on the top edge of the base
BOT_CH = 0.6             # small bottom chamfer (fights elephant foot)
FIT = 0.2                # clearance per side for every peg / socket joint
EDGE_CH = 1.0            # edge chamfer on the plug-in parts

# Headphone tower (lightning bolt, seen from the front)
TOWER_X = -116.0         # centre of the tower on the base
TOWER_T = 26.0           # tower thickness (front to back)
BOLT_W = 22.0            # width of each bolt stroke
BOLT_SLANT = 0.28        # sideways lean of the strokes (mm per mm of height)
TENON_DEPTH = 10.0       # how deep pegs go into the base

# Controller cradle (two identical arms, print 2)
ARM_T = 16.0
CTRL_X = -2.0            # centre of the controller
ARM_XS = (CTRL_X - 45.0, CTRL_X + 45.0)
ARM_TENON_Y = (-30.0, 10.0)

# Phone stand (part of the base), right end
PHONE_X = (96.0, 140.0)
PHONE_Y = -60.0          # moves the stand to the same depth as the controller
PHONE_SLOT_W = 15.5      # fits phones in thick cases and a Switch console
PHONE_TILT = 15.0        # degrees back from vertical

# LED underglow channel (for 10 mm wide LED strips)
LED_IN, LED_OUT, LED_DEPTH = 7.0, 18.0, 3.2

OUT = os.path.dirname(os.path.abspath(__file__))
SEG = 64
# =========================================================================


def cs_poly(pts):
    """CrossSection from a single polygon (any winding)."""
    return CrossSection([np.asarray(pts, dtype=float)], FillRule.NonZero)


def off(cs, d, join=JoinType.Round):
    """Offset + clean-up (Clipper can leave duplicate points behind)."""
    return cs.offset(d, join, 2.0, SEG).simplify(0.005)


def rounded(cs, r_convex=0.0, r_concave=0.0):
    if r_convex:
        cs = off(off(cs, -r_convex), r_convex)
    if r_concave:
        cs = off(off(cs, r_concave), -r_concave)
    return cs


def chamfer_extrude(cs, height, c=EDGE_CH, step=0.25):
    """Extrude with a 45-degree chamfer (made of 0.25 mm steps = print layers)."""
    n = max(1, int(round(c / step)))
    slabs = []
    for k in range(n):
        z0 = k * step
        inset = c - (k + 1) * step
        layer = off(cs, -inset) if inset > 1e-6 else cs
        slabs.append(Manifold.extrude(layer, height - 2 * z0).translate((0, 0, z0)))
    return Manifold.batch_boolean(slabs, OpType.Add)


def profile_to_world(m, x0):
    """Profile was drawn in (u=Y, v=Z above base top) and extruded along w.
    Map to world: X = w + x0, Y = u, Z = v + BASE_H."""
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, BASE_H]], dtype=float))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def octagon(w, d, k):
    hw, hd = w / 2, d / 2
    return cs_poly([(-hw + k, -hd), (hw - k, -hd), (hw, -hd + k), (hw, hd - k),
                    (hw - k, hd), (-hw + k, hd), (-hw, hd - k), (-hw, -hd + k)])


def tenon(y0, y1, z_top_overlap=1.0, depth=TENON_DEPTH, lead=1.0):
    """Peg drawn in the profile plane, with a lead-in chamfer at the bottom."""
    return cs_poly([(y0 + lead, -depth), (y1 - lead, -depth), (y1, -depth + lead),
                    (y1, z_top_overlap), (y0, z_top_overlap), (y0, -depth + lead)])


def text_cs(text, cap_height):
    fp = FontProperties(family="DejaVu Sans", weight="bold")
    tp = TextPath((0, 0), text, size=10, prop=fp)
    polys = [p for p in tp.to_polygons() if len(p) >= 3]
    cs = CrossSection([np.asarray(p, float) for p in polys], FillRule.EvenOdd)
    cap = TextPath((0, 0), "H", size=10, prop=fp).get_extents().height
    cs = cs.scale((cap_height / cap, cap_height / cap))
    (x0, y0, x1, y1) = cs.bounds()
    return cs.translate((-(x0 + x1) / 2, -cap_height / 2))


# ------------------------------------------------------------------ parts

def headphone_pillar_profile():
    """Lightning bolt: 3 slanted strokes joined by 2 steps.
    Drawn in (u = world X, v = height above the base top). Top and foot are
    both centred on u = 0, so the cap sits right above the base socket."""
    top, w, s, overlap = 182.0, BOLT_W / 2, BOLT_SLANT, 16.0
    seg = top / 3
    step = s * top / 2                       # makes the bolt end where it started
    body = cs_poly([(-22, 0), (22, 0), (15, 9), (-15, 9)])      # impact foot
    for k in range(3):
        v_t = top - k * seg
        v_b = 0.0 if k == 2 else top - (k + 1) * seg - overlap
        c_t = s * (top - v_t) - k * step
        c_b = s * (top - v_b) - k * step
        body = body + cs_poly([(c_b - w, v_b), (c_b + w, v_b), (c_t + w, v_t), (c_t - w, v_t)])
    p = rounded(body, r_convex=1.5, r_concave=3.0)
    top_tenon = cs_poly([(-8, 181), (8, 181), (8, 194), (7, 195), (-7, 195), (-8, 194)])
    return p + tenon(-16, 16) + top_tenon


def pillar_to_world(m):
    """Bolt profile faces the front: X = u + TOWER_X, Y = TOWER_T/2 - w, Z = v + BASE_H."""
    return m.transform(np.array([[1, 0, 0, TOWER_X], [0, 0, -1, TOWER_T / 2], [0, 1, 0, BASE_H]], dtype=float))


def headphone_cap_profile():
    # 45-degree wing undersides so it prints upright without supports
    apex, end_z, half = 218.0, 209.0, 45.0
    sag = apex - end_z
    R = (half ** 2 + sag ** 2) / (2 * sag)
    cz = apex - R
    angs = np.linspace(np.arcsin(half / R), -np.arcsin(half / R), 41)
    arc = [(R * np.sin(a), cz + R * np.cos(a)) for a in angs]   # from +y to -y
    pts = [(-20, 182), (20, 182), (45, 207)] + arc + [(-45, 207)]
    return rounded(cs_poly(pts), r_convex=3.0)


def arm_profile():
    t18 = np.tan(np.radians(18))
    body = cs_poly([
        (-38, 0), (-46, 30), (-46, 37), (-39, 37), (-38, 24), (-36, 21),
        (0, 19), (2, 19), (2 + 86 * t18, 105), (37, 112), (44, 106), (18, 27), (26, 0)])
    body = rounded(body, r_convex=2.0, r_concave=3.0)
    # speed-slot window in the backrest
    def mid(z):
        front = 2 + (z - 19) * t18
        back = 18 + (z - 27) * (26 / 79)
        return (front + back) / 2
    w = 2.3
    slot = cs_poly([(mid(36) - w, 36), (mid(36) + w, 36), (mid(92) + w, 92), (mid(92) - w, 92)])
    slot = rounded(slot, r_convex=1.5)
    web = rounded(cs_poly([(-31, 6), (6, 6), (6, 9), (-31, 15)]), r_convex=1.5)
    return body - slot - web + tenon(*ARM_TENON_Y)


def phone_profile():
    t = np.tan(np.radians(PHONE_TILT))
    floor_z, lip_top, back_top = 24.0, 34.0, 68.0
    y = PHONE_Y
    f0 = y + 36 - (lip_top - floor_z) * t       # slot front wall bottom
    b0 = f0 + PHONE_SLOT_W                      # slot back wall bottom
    b1 = b0 + (back_top - floor_z) * t
    pts = [(y + 28, -1), (y + 28, 30), (y + 31, lip_top), (y + 36, lip_top), (f0, floor_z), (b0, floor_z),
           (b1, back_top), (b1 + 2.4, back_top + 3), (y + 67, back_top + 3), (y + 70, back_top), (y + 70, -1)]
    return rounded(cs_poly(pts), r_convex=1.5, r_concave=2.0), (f0, b0, floor_z)


def build_base():
    outline = octagon(BASE_W, BASE_D, CORNER)

    def pts(cs, z):
        return [(x, y, z) for poly in cs.to_polygons() for (x, y) in poly]

    inner_top = outline.offset(-TOP_CH, JoinType.Miter)
    inner_bot = outline.offset(-BOT_CH, JoinType.Miter)
    base = Manifold.hull_points(pts(inner_bot, 0) + pts(outline, BOT_CH) +
                                pts(outline, BASE_H - TOP_CH) + pts(inner_top, BASE_H))

    # phone stand block (printed together with the base)
    pprof, (f0, b0, floor_z) = phone_profile()
    block = chamfer_extrude(pprof, PHONE_X[1] - PHONE_X[0])
    base = base + profile_to_world(block, PHONE_X[0])

    cuts = []
    H = BASE_H
    # sockets
    cuts.append(box(TOWER_X - 16 - FIT, TOWER_X + 16 + FIT, -TOWER_T / 2 - FIT, TOWER_T / 2 + FIT,
                    H - TENON_DEPTH - FIT, H + 1))
    aw = ARM_T / 2 + FIT
    for ax in ARM_XS:
        cuts.append(box(ax - aw, ax + aw, ARM_TENON_Y[0] - FIT, ARM_TENON_Y[1] + FIT,
                        H - TENON_DEPTH - FIT, H + 1))

    # two trays in front of the controller (AirPods, keys, flash drives)
    for x0, x1 in ((CTRL_X - 74, CTRL_X - 4), (CTRL_X + 4, CTRL_X + 74)):
        tray = rounded(cs_poly([(x0, -70), (x1, -70), (x1, -44), (x0, -44)]), r_convex=6.0)
        cuts.append(Manifold.extrude(tray, 11).translate((0, 0, H - 10)))

    # card rack next to the tower: 4 slots in front, 2 behind (Switch game cards / SD cards)
    # + 2 USB stick slots behind
    card_x = TOWER_X + 6
    for y in (-66, -58.5, -51, -43.5, 61, 68.5):
        cuts.append(box(card_x - 11.8, card_x + 11.8, y - 2.1, y + 2.1, 5, H + 1))
    for y in (40, 51):
        cuts.append(box(card_x - 6.3, card_x + 6.3, y - 2.5, y + 2.5, 5, H + 1))

    # cable clips on the back edge, behind the controller (5, 6.5, 8 mm cables)
    yb = BASE_D / 2
    for x, d in ((CTRL_X - 38, 5.0), (CTRL_X - 13, 6.5), (CTRL_X + 12, 8.0)):
        cy = yb - 9
        n = (d - 1.5) / 2
        clip = CrossSection.circle(d / 2, SEG).translate((x, cy)) + \
            cs_poly([(x - n, cy), (x + n, cy), (x + n, yb + 2), (x - n, yb + 2)])
        # funnel mouth so the cable snaps in easily
        mouth = cs_poly([(x - n, yb - 2.5), (x + n, yb - 2.5), (x + d / 2 + 2, yb + 2), (x - d / 2 - 2, yb + 2)])
        cuts.append(Manifold.extrude(clip + mouth, H).translate((0, 0, 6)))

    # phone charging cable pass-through + channel under the base to the back
    pc = (PHONE_X[0] + PHONE_X[1]) / 2
    cuts.append(box(pc - 6, pc + 6, f0 + 2.5, b0 - 2.5, -1, H + floor_z + 1))
    cuts.append(box(pc - 5, pc + 5, f0 + 2.5, BASE_D / 2 + 1, -1, 6))

    # LED underglow channel + wire exit at the back
    ring = outline.offset(-LED_IN, JoinType.Miter) - outline.offset(-LED_OUT, JoinType.Miter)
    cuts.append(Manifold.extrude(ring, LED_DEPTH + 1).translate((0, 0, -1)))
    cuts.append(box(-8, -2, BASE_D / 2 - LED_OUT - 1, BASE_D / 2 + 1, -1, LED_DEPTH))

    # pockets for 6 rubber feet (12.7 mm bumpons)
    for fx in (-100, 0, 100):
        for fy in (-52, 52):
            cuts.append(Manifold.cylinder(2.0, 6.6, 6.6, SEG).translate((fx, fy, -1)))

    # engraved name on the front face, under the controller
    if NAME_TEXT:
        t = Manifold.extrude(text_cs(NAME_TEXT, 7.0), 1.8)
        # u -> X, v -> Z, w -> -Y (proper rotation, so the text is not mirrored)
        t = t.transform(np.array([[1, 0, 0, CTRL_X], [0, 0, -1, -BASE_D / 2 + 0.8], [0, 1, 0, 7.3]], float))
        cuts.append(t)

    return base - Manifold.batch_boolean(cuts, OpType.Add)


def build_parts():
    parts = {}
    # tower pillar: local = print orientation (lying flat)
    pillar_local = chamfer_extrude(headphone_pillar_profile(), TOWER_T)
    parts["tower_pillar"] = (pillar_local, pillar_to_world(pillar_local))

    # tower cap: printed upright, so its print pose = world pose
    cap_t = TOWER_T + 10
    cap_local = chamfer_extrude(headphone_cap_profile(), cap_t, c=1.5)
    cap_world = profile_to_world(cap_local, TOWER_X - cap_t / 2)
    m = TOWER_T / 2 + FIT
    socket = box(TOWER_X - 8 - FIT, TOWER_X + 8 + FIT, -m, m, BASE_H + 181, BASE_H + 195 + FIT * 2)
    cap_world = cap_world - socket
    parts["tower_cap"] = (cap_world, cap_world)

    arm_local = chamfer_extrude(arm_profile(), ARM_T)
    parts["controller_arm_left"] = (arm_local, profile_to_world(arm_local, ARM_XS[0] - ARM_T / 2))
    parts["controller_arm_right"] = (arm_local, profile_to_world(arm_local, ARM_XS[1] - ARM_T / 2))

    base = build_base()
    parts["base"] = (base, base)
    return parts


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


def on_bed(tm):
    b = tm.bounds
    tm = tm.copy()
    tm.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])
    return tm


def main():
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)
    parts = build_parts()
    trimesh.util.concatenate([to_trimesh(w) for (_, w) in parts.values()]).export(
        os.path.join(OUT, "preview", "apex_dock_assembled.stl"))
    print(f"{'part':24s} {'size X x Y x Z (mm)':>26s} {'volume cm3':>11s}  watertight")
    for name, (print_pose, world_pose) in parts.items():
        wm = to_trimesh(world_pose)
        wm.export(os.path.join(OUT, "preview", f"{name}.stl"))
        if name == "controller_arm_right":
            continue                                  # same file as the left arm
        pm = on_bed(to_trimesh(print_pose))
        fname = "controller_arm_x2" if name == "controller_arm_left" else name
        pm.export(os.path.join(OUT, "stl", f"{fname}.stl"))
        ext = pm.extents
        print(f"{fname:24s} {ext[0]:8.1f} x {ext[1]:6.1f} x {ext[2]:6.1f} {pm.volume / 1000:11.1f}  {pm.is_watertight}")


if __name__ == "__main__":
    main()
