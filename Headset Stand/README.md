# Charging stand for the Logitech G733

A low cradle. The headset stands on its own ear cups and the left cup lands on a USB-C plug. Nothing touches the headband or the elastic strap.

![Docked](images/1_docked_front.png)

## Before you print

1. Measure the first group in [DIMENSIONS.md](DIMENSIONS.md) on your headset.
2. Correct anything that differs at the top of `g733_headset.py`, then run `python build_all.py` (needs `pip install cadquery`).
3. Print `fit_test_left_seat`, `plug_carrier` and `plug_clamp` first. They show whether the cup seats and the plug meets the port, using about 90 g of plastic instead of 350 g.

## Print

All STLs are already turned the right way up. No supports.

| Part | Size (mm) | Settings |
|---|---|---|
| `cradle` | 156 x 126 x 44 | 3 walls, 15 % infill |
| `base_tray` | 156 x 126 x 22 | 3 walls, 15 % infill |
| `plug_carrier`, `plug_clamp` | 39 x 20 x 10, 25 x 20 x 6 | 4 walls, 40 % infill or more |

PLA or PETG, 0.2 mm layers, roughly 350 g in total (estimate).

## Also needed

- The USB-C cable that came with the headset
- 8 x M3x12 socket-head screws, 2 x M3 washers (they cut their own thread in the plastic)
- 1 mm self-adhesive felt or EVA foam for the seats. If you skip it, set `LINER_T = 0.3` in `g733_stand.py` and rebuild
- Ballast: steel shot, or anything dense and dry. The bays hold about 1 kg of shot
- 4 rubber feet, 20 mm or smaller

## Assemble

1. Lay the plug in `plug_carrier` with the metal tip pointing out and its plastic body against the ledge. Screw on `plug_clamp` (2 screws).
2. Feed the cable down through the socket in the cradle and drop the carrier in. Fit its 2 screws with washers, **loosely**.
3. Turn the cradle over. Run the cable past the three posts in the tray and out of the rear slot. Fill the side bays with ballast.
4. Screw the tray to the cradle from below (4 screws). Stick on the feet and the felt.
5. Dock the headset and wiggle it until the plug goes fully home. The loose carrier shifts up to 0.8 mm to find the port. Lift the headset off and tighten the two carrier screws.

## Use

- **Dock:** lower the left cup onto the plug, let the right cup drop in, then press the left cup until it clicks. The headset's weight alone (2.4 N along the plug) is less than a USB-C plug needs (5-20 N).
- **Undock:** hold the base with your other hand. A USB-C plug can grip with 8-20 N and the ballasted stand weighs about 13 N, so a new cable may lift it.
- **Want drop-and-go?** Use a magnetic USB-C tip in the headset and hold its cable end in the carrier. Enter its size as `USBC_OVERMOLD` and `USBC_SHELL` and reprint the two small parts. I have not modelled a specific one.

## Files

| | |
|---|---|
| `g733_headset.py` | Headset reference model, dimensions at the top |
| `g733_stand.py` | Stand, its own dimensions at the top |
| `assembly_check.py` | Fit checks, writes [CHECK_REPORT.md](CHECK_REPORT.md) |
| `render_previews.py`, `build_all.py` | Images, and the script that rebuilds everything |
| `stl/`, `step/`, `images/` | Output |
