# Dove arm

![The Dove arm: white printed parts, a dove on the tower, a camera and a parallel gripper](images/dove-arm.webp)

A redesign of the follower arm from Robonine's [SO-ARM 102](https://github.com/roboninecom/SO-ARM102). The servos, joint layout and reach stay the same. The printed parts are drawn again for a different way of printing and assembling them.

**[Live assembly instructions](https://claude.ai/artifact/ScXRMfkhV5rRRDY7zNgbyC)**: step by step, with 3D pictures. They change as parts are built and tested.

**Status: version 1 is done.** One arm was built. It moved under power on all six joints, and picked up screws and sorted them by length into two bins.

**Version 2 is what you find here now, and it is being printed.** It has a gripper with bigger teeth and grooved pads, M2 socket head screws at the last two servos, more room for the servo plugs, a wrist whose wire runs through the middle of the joint, and no zip ties. The changed parts are checked in the 3D model but not test-built yet. Strength and wear over time are still to be proven.

## What is different

- **Heat-set inserts** (Voron size, M3 x 5 x 4) instead of nuts in slots.
- **Button head screws** in place of the countersunk ones.
- **No supports and no brims.** Parts are split or shaped so they print flat.
- **Drop-in servo pockets.** The screws hold the servos, not a press fit.
- **New gripper** with screwed rod caps and TPU pads that can be swapped.
- **New camera mount** for the InnoMaker U20CAM-1080P board. The gripper has a plate of its own that screws to the camera arm from the sides.
- **Wire routes** drawn in the model. No zip ties: the wires press into three notches and a hook at the wrist joint.
- **A dove** on each side of the tower.

## Folders

| Folder | What is in it |
|---|---|
| `base`, `lower-arm`, `upper-arm`, `wrist`, `gripper`, `camera-mount` | One part group each: the SolidCraft design (`.sc`), a STEP file and print-ready STLs |
| `pi-housing` | The housing behind the tower: servo board, a Raspberry Pi 5 with its Active Cooler and a 12 V to 5 V converter, all fed by one 12 V plug. The Pi and the converter can be left out. Not printed yet: measure your converter, socket and switch first |
| `board-holder` | The small box it replaced. No longer in the manual or the slicer project |
| `calibration` | Tool for the hand camera: a clip that holds a focus card 200 mm in front of the lens, and a checker board for measuring the lens. Optional, and not in the slicer project: load the STLs yourself |
| `dove-assembly.sc` | The whole arm put together |
| `stock-assembly.sc` | The original arm, for comparison |
| `robo-arm-dove.3mf` | OrcaSlicer project on seven plates: four of ASA-GF that stay 50 mm clear of the edge of a 300 mm bed, one of TPU, the dove inlays (ABS, another colour) and the housing |
| `manual` | Source of the [live assembly instructions](https://claude.ai/artifact/ScXRMfkhV5rRRDY7zNgbyC). To view it offline, run `python3 -m http.server` in `manual/site` and open it in a browser. |
| `wires` | Wire routes and a script that measures their clearance |
| `tools` | Scripts that generate the parts and the slicer plates |

In `camera-mount`, print `camera-arm-v4.stl` and `gripper-plate.stl`. The older `camera-arm.stl` does not fit the new gripper joint.

## Hardware for one arm

| Count | Part |
|---:|---|
| 49 | M3 heat-set insert, 5 mm wide, 4 mm long |
| 57 | M3x10 button head screw |
| 22 | M3x16 button head screw |
| 2 | M3x8 button head screw |
| 6 | M3x6 button head screw, centre of the horns |
| 28 | M2x5 socket head screw, servos 1 to 4 |
| 13 | M2x6 socket head screw, servos 5 and 6, servo board |
| 8 | M2x8 socket head screw, housing |
| 4 | M3x4 set screw |
| 1 | Bearing 6812 |
| 2 | Flanged bearing MF106ZZ |
| 2 | Steel rod, 6 x 125 mm |

The housing also holds a Waveshare Bus Servo Adapter (A), a Raspberry Pi 5 with its Active Cooler, a converter (12 V to 5 V, 5 A, USB-C plug), a 12 V panel socket (5.5 x 2.1 mm), a rocker switch for the motors (13 x 19 mm) and two 3-wire lever connectors. Once the software runs on the Pi, add a 30 cm USB-A to USB-C cable.

The servos are the stock follower set: STS3235 for joints 1 and 4, STS3250 for 2 and 3, STS3215 (12 V) for 5 and 6. None of the screws from the servo kits are used, only the horns and the 15 cm wires.

## Printing

Drawn for ASA-GF on a 0.4 mm nozzle with 0.2 mm layers.

| Parts | Walls | Infill |
|---|---:|---|
| Everything not listed below | 6 | 15 % gyroid |
| Gear and gear racks | 4 | 100 % |
| TPU pads, calibration tool | 4 | 40 % grid |

The focus card and checker board of the calibration tool need two colours. Start with a light filament, add a pause at 2.65 mm in the slicer, and change to a dark one there for the pattern.

Insert holes are drawn at 4.8 mm, because holes this size print about 0.4 mm small in this material. The first parts had 4.4 mm holes, and the inserts did not sit in them.

**Before you print the arms,** measure your servos across the screw pads. The arms are drawn for 32.0 mm and the lower arm has no room to spare.

## Licence

Same licences as the original project: hardware under CERN-OHL-P-2.0, scripts under Apache-2.0, the manual and pictures under CC-BY-4.0. `REUSE.toml` has the exact map.

**Notice of modification (CERN-OHL-P-2.0, section 3.3):** in December 2026 the follower arm's printed parts were redrawn as described above, based on SO-ARM 102 by Robonine at commit `90b38ed`. The original design is Copyright (c) 2026 Robonine. This fork is not made or endorsed by Robonine.

The insert model comes from [Voron-Construct](https://github.com/PrintersForAnts/Voron-Construct) (MIT).
