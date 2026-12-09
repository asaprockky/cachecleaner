# APEX DOCK — gaming desk station

![APEX DOCK](renders/dock_hero.png)

One dock for your desk. It holds:

| Spot | Holds |
|---|---|
| **Tower** (left) | Over-ear headphones. Hanger top is 236 mm above the desk. (Wired headset? Set `CABLE_HOOK = True` to add a cable hook.) |
| **Twin cradle** (center) | A controller: PS5 / PS4 / Xbox / Switch Pro size. |
| **Phone slot** (back) | A phone in portrait or landscape, or a Switch. 15.5 mm wide, so thick cases fit. A **cable hole** goes down through the base, so you can charge while it stands. |
| **Tray** (front left) | AirPods, keys, flash drives. |
| **Card rack** (back left) | 5 slots for Switch game cards / SD cards + 2 USB stick slots. |
| **Cable clips** (right edge) | 3 clips for 5, 6.5 and 8 mm cables. |
| **Underglow** (bottom) | A channel for a 10 mm LED strip. It makes the desk glow under the dock. |

## Files to print — `stl/`

Every file is already turned to its best print side. **No supports needed.**

| File | Count | Size (mm) | How |
|---|---|---|---|
| `base.stl` | 1 | 210 × 150 × 89 | Flat side down |
| `tower_pillar.stl` | 1 | 60 × 205 × 26 | Lying flat |
| `tower_cap.stl` | 1 | 36 × 82 × 36 | Flat bottom down |
| `controller_arm_x2.stl` | **2** | 90 × 121 × 16 | Lying flat |

Fits a **220 × 220 mm** bed (Ender 3, Bambu A1 / P1S / X1, Prusa MK4).

**Settings:** PLA or PETG, 0.2 mm layers.
- Base: 3 walls, 15–20 % infill.
- Pillar, cap, arms: 4 walls, 25 % infill (they carry the weight).
- Rough total: about 350–400 g of filament.

**Two colors look best:** base + pillar in black, arms + cap in a neon color.

## Put it together

![exploded](renders/dock_exploded.png)

1. Push the **pillar** into the big socket on the left.
2. Push the **cap** onto the top of the pillar.
3. Push the two **arms** into the two sockets in the middle. The short front lip faces you; the tall back part leans back.
4. Stick 4 **rubber feet** (12.7 mm, at least 3 mm tall) into the round pockets under the base.
5. Optional: stick a **10 mm USB LED strip** (about 60 cm) into the channel under the base. The wire leaves at the back. Fold the strip at the corners, or use a strip that bends sideways.

Pegs have 0.2 mm of play. Too tight? Sand the peg a little. Too loose? Add a drop of super glue.

## Change it

Open `generate.py` and edit the `PARAMETERS` block at the top, for example:
- `NAME_TEXT = "PLAYER 1"` → the name on the front face (`""` = no text)
- `CABLE_HOOK = True` → adds a hook on the tower for a wired headset cable
- `PHONE_SLOT_W`, `FIT`, `ARM_XS`, sizes of the base

Then run:

```bash
pip install manifold3d trimesh numpy matplotlib
python generate.py
```

`preview/apex_dock_assembled.stl` shows the whole dock put together. Open it in any 3D viewer. Do not print that file.

![back](renders/dock_back.png)
