# APEX DOCK — gaming desk station

![APEX DOCK](renders/dock_hero.png)

One dock for your desk. From left to right: **headphones, controller, phone**. All three stand side by side, so nothing hides anything.

| Spot | Holds |
|---|---|
| **Lightning tower** (left) | Over-ear headphones. Hanger top is 236 mm above the desk. |
| **Twin cradle** (middle) | A controller: PS5 / PS4 / Xbox / Switch Pro size. |
| **Phone slot** (right) | A phone in portrait or landscape, or a Switch. 15.5 mm wide, so thick cases fit. A **cable hole** goes down through the base, so you can charge while it stands. |
| **2 trays** (front middle) | AirPods, keys, flash drives. |
| **Card rack** (by the tower) | 6 slots for Switch game cards / SD cards + 2 USB stick slots. |
| **Cable clips** (back edge) | 3 clips for 5, 6.5 and 8 mm cables. |
| **Underglow** (bottom) | A channel for a 10 mm LED strip. It makes the desk glow under the dock. |

![front](renders/dock_front.png)

![the bolt](renders/dock_bolt.png)

## Files to print — `stl/`

Every file is already turned to its best print side. **No supports needed.**

| File | Count | Size (mm) | How |
|---|---|---|---|
| `base.stl` | 1 | 290 × 160 × 89 | Flat side down |
| `tower_pillar.stl` | 1 | 60 × 205 × 26 | Lying flat |
| `tower_cap.stl` | 1 | 36 × 88 × 36 | Flat bottom down |
| `controller_arm_x2.stl` | **2** | 90 × 121 × 16 | Lying flat |

The base needs a **300 × 320 mm** bed: Bambu Lab H2C / H2D / H2S. It fits even in 2-nozzle mode.

**Settings:** PLA or PETG, 0.2 mm layers.
- Base: 3 walls, 15–20 % infill.
- Pillar, cap, arms: 4 walls, 25 % infill (they carry the weight).
- Rough total: about 450–500 g of filament.

**Two colors look best:** base + pillar in blue, arms + cap in orange. Add a color change to orange at 18 mm on the base plate: the top of the base and the front face of the bolt turn orange.

## Put it together

![exploded](renders/dock_exploded.png)

1. Push the **bolt** into the socket on the left. The step that sticks out most points to the middle (toward the controller).
2. Push the **cap** onto the top of the bolt.
3. Push the two **arms** into the two sockets in the middle. The short front lip faces you; the tall back part leans back.
4. Stick 6 **rubber feet** (12.7 mm, at least 3 mm tall) into the round pockets under the base.
5. Optional: stick a **10 mm USB LED strip** (about 80 cm) into the channel under the base. The wire leaves at the back. Fold the strip at the corners, or use a strip that bends sideways.

Pegs have 0.2 mm of play. Too tight? Sand the peg a little. Too loose? Add a drop of super glue.

## Change it

Open `generate.py` and edit the `PARAMETERS` block at the top, for example:
- `NAME_TEXT = "PLAYER 1"` → the name on the front face (`""` = no text)
- `BOLT_W`, `BOLT_SLANT` → a fatter or more zig-zag bolt
- `PHONE_SLOT_W`, `FIT`, `CTRL_X`, sizes of the base

Then run:

```bash
pip install manifold3d trimesh numpy matplotlib
python generate.py
```

`preview/apex_dock_assembled.stl` shows the whole dock put together. Open it in any 3D viewer. Do not print that file.

![back](renders/dock_back.png)
