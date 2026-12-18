# G733 dimensions used in the headset model

All in mm unless stated. Generated from `g733_headset.py`, so the values always match the model.
To correct one: edit it at the top of `g733_headset.py`, then run `python build_all.py`.

Heights are measured along the cup from its lowest edge. "Crease" is the edge where the glossy button strip meets the matte outer shell.

## Check these first - they decide whether the plug meets the port

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `USB_PORT_U` | -1.45 | USB-C port centre, front-back, from the middle of the cup. Negative = toward the front. Easier: front edge of the cup to port centre should be about 40 mm | Logitech setup-guide drawing; iFixit photo gives -0.9 | High, +/-0.5 | yes | |
| `USB_PORT_W` | -5.05 | USB-C port centre, inward from the crease where the glossy rim meets the matte shell (the minus sign means inward) | Logitech setup-guide drawing | Medium, +/-0.5 | yes | |
| `USB_PORT_TILT` | 8 | How far the port leans rearward from straight down the cup. Plug the cable in and look from the side | Logitech setup-guide drawing 9 deg; iFixit photo 6 deg | Medium, +/-2 deg | yes | |
| `USB_PORT_RECESS` | 0.8 | How deep the metal mouth of the port sits below the surface | Guess | Low | depth only | |
| `CUP_BEVEL_HEIGHT` | 28.4 | Height of the sloped face at the bottom outside of the cup (this is what the stand supports) | Logitech setup-guide drawing | Medium, +/-1 | yes | |
| `CUP_SHELL_DEPTH` | 19.1 | Rim crease to the flat face under the arm | Logitech setup-guide drawing | Medium, +/-1 | yes | |
| `CUP_BEVEL_BULGE` | 1.7 | How far that sloped face bows out from a straight edge laid on it | Logitech setup-guide drawing | Medium, +/-0.5 | yes | |
| `USBC_OVERMOLD` | 12.2 x 6.3 x 17.6 | Plastic body of your cable's USB-C plug: width, thickness, length | iFixit photo (width, length); thickness is a guess | Medium; thickness low | carrier only | |

## Overall size

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `OVERALL_HEIGHT` | 194 | Top of band to bottom of cups, cups slid fully up | Logitech spec | High | no | |
| `OVERALL_WIDTH` | 190 | Across the widest part of the arms. Logitech's figure is the unstressed CAD shape, where the pads overlap by about 20 mm. Your pads push each other apart, so expect 195-205 | Logitech spec | High as a spec; yours will read wider | no | |
| `OVERALL_DEPTH` | 83 | Front to back | Logitech spec | High | no | |
| `HEADSET_MASS_G` | 278 | Weight in grams. Logitech's page for the Kamisato Ayaka edition says 266 | Logitech spec | High | stability only | |

## Ear cups

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `CUP_HEIGHT` | 109.7 | Cup length, along the cup | Logitech setup-guide drawing; replacement pads are sold as 110 x 84 | High, +/-1 | yes | |
| `CUP_WIDTH` | 83 | Cup front to back | Logitech spec (= overall depth) | High, +/-1 | yes | |
| `CUP_RIM_THICKNESS` | 8.1 | Width of the glossy strip that carries the buttons | Logitech setup-guide drawing | Medium, +/-0.5 | yes | |
| `CUP_RIM_DRAFT` | 1.2 | How much smaller the rim is at its outer edge | Logitech setup-guide drawing | Medium | yes | |
| `CUP_CANT_REST` | 34.7 | Lean of the cups when hanging free, degrees. About 31 in real life, once the pads touch | Logitech setup-guide drawing | High for the CAD shape; medium for a worn-in band | loosely | |
| `CUP_CORNER_X_REST` | 13.4 | Centreline to the cup's lowest corner, hanging free | Logitech setup-guide drawing | Medium | no | |
| `CUP_SWIVEL` | 0 | Cup swivel, degrees: the cups do not swivel | Tom's Guide, Tom's Hardware, Tech Advisor | High | no | |
| `CUP_PLAY` | 10 | Looseness where cup meets arm | One reviewer: "about a centimetre of play" | Low | no | |
| `CUP_SLIDE_TRAVEL` | 14 | Up/down size adjustment | Logitech setup-guide drawing (two drawings compared) | Medium, +/-3 | no | |
| `LED_V` | 15 x 75 | Front light strip: start and end height on the cup | Logitech product photo | Low | no | |

## Ear pads

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `PAD_BASE_W` | -9.8 | Where the fabric starts, inward from the crease | Logitech setup-guide drawing | Medium, +/-1 | yes, loosely | |
| `PAD_FACE_TOP_W` | -28.5 | Pad surface, upper part, inward from the crease | Logitech setup-guide drawing | Medium, +/-2 (soft) | yes, loosely | |
| `PAD_FACE_BOTTOM_W` | -33.2 | Pad surface near the bottom | Logitech setup-guide drawing | Medium, +/-2 (soft) | yes, loosely | |
| `PAD_OPENING_H` | 60 | Ear opening height | Logitech setup-guide drawing | Low | no | |
| `PAD_OPENING_W` | 40 | Ear opening width | Logitech setup-guide drawing | Low | no | |

## Port cut-out and neighbouring controls (left cup)

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `USB_OPENING_L` | 9.3 | Port cut-out, long side | Logitech setup-guide drawing | High | no | |
| `USB_OPENING_W` | 3.8 | Port cut-out, short side | Logitech setup-guide drawing | Medium | no | |
| `POWER_BTN_U` | 10.1 x 21 | Power button, start and end, behind cup centre | Logitech setup-guide drawing | High, +/-0.5 | yes (relief) | |
| `WHEEL_CENTRE` | 25.8 x 20.8 | Volume wheel centre: behind cup centre, up from the bottom | Logitech setup-guide drawing | Medium, +/-1 | yes (relief) | |
| `WHEEL_RADIUS` | 9.5 | Volume wheel radius | Logitech setup-guide drawing; iFixit photo agrees | Medium, +/-0.5 | yes (relief) | |
| `WHEEL_W` | -7 x -3.9 | Volume wheel edges, inward from the crease | Logitech setup-guide drawing | Medium | yes (relief) | |
| `MUTE_BTN_V` | 33.3 x 45.3 | Mute button, start and end height | Logitech setup-guide drawing | High, +/-1 | no | |
| `MUTE_BTN_PROUD` | 1.2 | How far the mute button sticks out | Logitech setup-guide drawing | Medium | no | |

## Boom mic

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `MIC_PORT_V` | 8.7 | Mic port centre above the cup's lowest edge (front bottom corner, left cup) | Logitech setup-guide drawing | Medium, +/-1 | yes (notch) | |
| `MIC_PORT_W` | -3.9 | Mic port centre, inward from the crease | Logitech setup-guide drawing | Medium, +/-1 | yes (notch) | |
| `MIC_ANGLE` | 13.7 | Degrees the boom points below straight-forward | Logitech setup-guide drawing | Medium, +/-3 | yes (notch) | |
| `MIC_BOOM_LENGTH` | 104 | Cup surface to tip, boom straightened | Logitech setup-guide drawing | Medium, +/-5 | no | |
| `MIC_BOOM_H` | 10 | Boom section, wide side | Logitech setup-guide drawing | Medium, +/-1.5 | yes (parking) | |
| `MIC_BOOM_W` | 5.7 | Boom section, thin side | Logitech setup-guide drawing | Medium, +/-1 | yes (parking) | |
| `MIC_TIP_LENGTH` | 36 | Length of the thicker tip | Logitech setup-guide drawing | Medium | no | |
| `MIC_TIP_W` | 8.4 | Thickness of the tip | Logitech setup-guide drawing | Medium | yes (notch) | |
| `MIC_COLLAR_D` | 6 | Collar between boom and jack | Guess | Low | bore allows up to 9.5 | |
| `MIC_COLLAR_L` | 11.5 | Length of that collar | Logitech box-contents sketch, not to scale | Low | yes (bore depth) | |
| `MIC_JACK_D` | 3.5 | Jack diameter | 3.5 mm jack standard | High | no | |
| `MIC_JACK_L` | 14 | Jack length | 3.5 mm jack standard | High | yes (bore depth) | |

## Arms, headband and strap (the stand never touches these)

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `ARM_THICKNESS` | 7.1 | Arm thickness | Logitech setup-guide drawing | High, +/-0.5 | no | |
| `ARM_END_V` | 32.3 | Bottom of the arm above the cup's lowest edge, cups slid fully up | Logitech setup-guide drawing | Medium, +/-1 | yes (relief) | |
| `ARM_WIDTH_BOTTOM` | 24.5 | Arm width at its lower end | Logitech setup-guide drawing | High, +/-1 | no | |
| `ARM_WIDTH_TOP` | 31 | Arm width just below the bend | Logitech setup-guide drawing | High, +/-1 | yes (relief) | |
| `BAND_WIDTH` | 44.5 | Outside of both headband rails | Logitech setup-guide drawing | High, +/-1 | no | |
| `BAND_RAIL_WIDTH` | 12.4 | One rail | Logitech setup-guide drawing | High, +/-1 | no | |
| `BAND_THICKNESS` | 7 | Rail thickness | Logitech setup-guide drawing | High, +/-0.5 | no | |
| `BAND_OFFSET_U` | 2.3 | Band sits this far behind the cup centre | Logitech setup-guide drawing | Medium | no | |
| `STRAP_WIDTH` | 38 | Elastic strap width | Logitech setup-guide drawing | Medium, +/-2 | no | |
| `STRAP_THICKNESS` | 2 | Elastic strap thickness | Logitech setup-guide drawing | Medium | no | |
| `STRAP_DROP` | 19 | Top of band down to the strap | Logitech setup-guide drawing | Medium | no | |

## Receiver, cable and connectors

| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |
|---|---|---|---|---|---|---|
| `RECEIVER_LENGTH` | 58 | Receiver length including USB-A plug | Logitech spec | High | no | |
| `RECEIVER_WIDTH` | 19 | Receiver width | Logitech spec | High | yes (slot) | |
| `RECEIVER_THICKNESS` | 8.4 | Receiver thickness | Logitech spec | High | yes (slot) | |
| `USB_A_PLUG` | 12 x 4.5 x 12 | USB-A plug: width, thickness, length | USB standard | High | yes (slot) | |
| `USBC_SHELL` | 8.25 x 2.4 x 6.65 | USB-C metal tip: width, thickness, length | USB-C standard (from memory, not looked up) | High | yes | |
| `USBC_RELIEF` | 7 x 5 x 18.4 | Flexible strain relief: width, thickness, length | iFixit photo | Medium; thickness low | carrier only | |
| `CABLE_DIAMETER` | 3.8 | Cable thickness | iFixit photo | Low | pinch posts | |

## Sources

- **Logitech spec** - [Logitech support specification page](https://support.logi.com/hc/en-us/articles/33142445250455-Specification-G733-LIGHTSPEED-Wireless-Gaming-Headset-Kamisato-Ayaka-Special-Edition) (headset 194 x 190 x 83 mm, receiver 58 x 19 x 8.4 mm) and [Logitech G product page](https://logitechg.com/en-sa/products/gaming-audio/g733-rgb-wireless-headset.html) (278 g).
- **Logitech setup-guide drawing** - vector line art in the [G733 setup guide PDF](https://www.logitech.com/assets/65931/4/g733-wireless-rgb-headset.pdf). I read the coordinates out of the PDF. Scaled so the rear view is 190 mm wide, it comes out 194.5 mm tall against a published 194, so it is a true projection and not a sketch. The side view is scaled to the published 83 mm.
- **iFixit photo** - [charging port](https://www.ifixit.com/Guide/Logitech+G733+Charging+Port+Replacement/159930), [ear pads](https://www.ifixit.com/Guide/Logitech+G733+Wireless+Headset+Ear+Pads+Replacement/172870) and [identification](https://www.ifixit.com/Device/Logitech_G733_Wireless_Headset) photos.
- **No swivel** - [Tom's Guide](https://www.tomsguide.com/reviews/logitech-g733), [Tom's Hardware](https://www.tomshardware.com/reviews/logitech-g733-lightspeed-review-athleisure-audio), [Tech Advisor](https://www.techadvisor.com/article/721697/logitech-g733-lightspeed-review.html).
- **Pad size cross-check** - [Brainwavz](https://www.brainwavzaudio.com/products/hybrid-earpads-for-logitech-g733-g335-g535-headsets-cooling-gel-super-soft-fabric-thicker-memory-foam).

One conflict: iFixit's text says the port is on the *right* cup. Logitech's drawings, the "L" inside the pad in iFixit's own photos, and the mic position all show the **left** cup, so the model uses left.
