"""Rebuild everything:  python build_all.py            (about 90 seconds)
                      python build_all.py --no-images
Writes stl/, step/, images/, DIMENSIONS.md and CHECK_REPORT.md."""
import sys
from pathlib import Path
import cadquery as cq
import g733_headset as H
import g733_stand as G
import assembly_check

ROOT = Path(__file__).resolve().parent

SPEC = "Logitech spec"
DRAW = "Logitech setup-guide drawing"
PHOTO = "iFixit photo"
# (parameter(s), what it is and how to measure it, source, confidence, does the stand depend on it?)
TABLE = [
    ("Check these first - they decide whether the plug meets the port", [
        ("USB_PORT_U", "USB-C port centre, front-back, from the middle of the cup. Negative = toward the front. Easier: front edge of the cup to port centre should be about 40 mm", f"{DRAW}; {PHOTO} gives -0.9", "High, +/-0.5", "yes"),
        ("USB_PORT_W", "USB-C port centre, inward from the crease where the glossy rim meets the matte shell (the minus sign means inward)", DRAW, "Medium, +/-0.5", "yes"),
        ("USB_PORT_TILT", "How far the port leans rearward from straight down the cup. Plug the cable in and look from the side", f"{DRAW} 9 deg; {PHOTO} 6 deg", "Medium, +/-2 deg", "yes"),
        ("USB_PORT_RECESS", "How deep the metal mouth of the port sits below the surface", "Guess", "Low", "depth only"),
        ("CUP_BEVEL_HEIGHT", "Height of the sloped face at the bottom outside of the cup (this is what the stand supports)", DRAW, "Medium, +/-1", "yes"),
        ("CUP_SHELL_DEPTH", "Rim crease to the flat face under the arm", DRAW, "Medium, +/-1", "yes"),
        ("CUP_BEVEL_BULGE", "How far that sloped face bows out from a straight edge laid on it", DRAW, "Medium, +/-0.5", "yes"),
        ("USBC_OVERMOLD", "Plastic body of your cable's USB-C plug: width, thickness, length", f"{PHOTO} (width, length); thickness is a guess", "Medium; thickness low", "carrier only"),
    ]),
    ("Overall size", [
        ("OVERALL_HEIGHT", "Top of band to bottom of cups, cups slid fully up", SPEC, "High", "no"),
        ("OVERALL_WIDTH", "Across the widest part of the arms. Logitech's figure is the unstressed CAD shape, where the pads overlap by about 20 mm. Your pads push each other apart, so expect 195-205", SPEC, "High as a spec; yours will read wider", "no"),
        ("OVERALL_DEPTH", "Front to back", SPEC, "High", "no"),
        ("HEADSET_MASS_G", "Weight in grams. Logitech's page for the Kamisato Ayaka edition says 266", SPEC, "High", "stability only"),
    ]),
    ("Ear cups", [
        ("CUP_HEIGHT", "Cup length, along the cup", f"{DRAW}; replacement pads are sold as 110 x 84", "High, +/-1", "yes"),
        ("CUP_WIDTH", "Cup front to back", f"{SPEC} (= overall depth)", "High, +/-1", "yes"),
        ("CUP_RIM_THICKNESS", "Width of the glossy strip that carries the buttons", DRAW, "Medium, +/-0.5", "yes"),
        ("CUP_RIM_DRAFT", "How much smaller the rim is at its outer edge", DRAW, "Medium", "yes"),
        ("CUP_CANT_REST", "Lean of the cups when hanging free, degrees. About 31 in real life, once the pads touch", DRAW, "High for the CAD shape; medium for a worn-in band", "loosely"),
        ("CUP_CORNER_X_REST", "Centreline to the cup's lowest corner, hanging free", DRAW, "Medium", "no"),
        ("CUP_SWIVEL", "Cup swivel, degrees: the cups do not swivel", "Tom's Guide, Tom's Hardware, Tech Advisor", "High", "no"),
        ("CUP_PLAY", "Looseness where cup meets arm", "One reviewer: \"about a centimetre of play\"", "Low", "no"),
        ("CUP_SLIDE_TRAVEL", "Up/down size adjustment", f"{DRAW} (two drawings compared)", "Medium, +/-3", "no"),
        ("LED_V", "Front light strip: start and end height on the cup", "Logitech product photo", "Low", "no"),
    ]),
    ("Ear pads", [
        ("PAD_BASE_W", "Where the fabric starts, inward from the crease", DRAW, "Medium, +/-1", "yes, loosely"),
        ("PAD_FACE_TOP_W", "Pad surface, upper part, inward from the crease", DRAW, "Medium, +/-2 (soft)", "yes, loosely"),
        ("PAD_FACE_BOTTOM_W", "Pad surface near the bottom", DRAW, "Medium, +/-2 (soft)", "yes, loosely"),
        ("PAD_OPENING_H", "Ear opening height", DRAW, "Low", "no"),
        ("PAD_OPENING_W", "Ear opening width", DRAW, "Low", "no"),
    ]),
    ("Port cut-out and neighbouring controls (left cup)", [
        ("USB_OPENING_L", "Port cut-out, long side", DRAW, "High", "no"),
        ("USB_OPENING_W", "Port cut-out, short side", DRAW, "Medium", "no"),
        ("POWER_BTN_U", "Power button, start and end, behind cup centre", DRAW, "High, +/-0.5", "yes (relief)"),
        ("WHEEL_CENTRE", "Volume wheel centre: behind cup centre, up from the bottom", DRAW, "Medium, +/-1", "yes (relief)"),
        ("WHEEL_RADIUS", "Volume wheel radius", f"{DRAW}; {PHOTO} agrees", "Medium, +/-0.5", "yes (relief)"),
        ("WHEEL_W", "Volume wheel edges, inward from the crease", DRAW, "Medium", "yes (relief)"),
        ("MUTE_BTN_V", "Mute button, start and end height", DRAW, "High, +/-1", "no"),
        ("MUTE_BTN_PROUD", "How far the mute button sticks out", DRAW, "Medium", "no"),
    ]),
    ("Boom mic", [
        ("MIC_PORT_V", "Mic port centre above the cup's lowest edge (front bottom corner, left cup)", DRAW, "Medium, +/-1", "yes (notch)"),
        ("MIC_PORT_W", "Mic port centre, inward from the crease", DRAW, "Medium, +/-1", "yes (notch)"),
        ("MIC_ANGLE", "Degrees the boom points below straight-forward", DRAW, "Medium, +/-3", "yes (notch)"),
        ("MIC_BOOM_LENGTH", "Cup surface to tip, boom straightened", DRAW, "Medium, +/-5", "no"),
        ("MIC_BOOM_H", "Boom section, wide side", DRAW, "Medium, +/-1.5", "yes (parking)"),
        ("MIC_BOOM_W", "Boom section, thin side", DRAW, "Medium, +/-1", "yes (parking)"),
        ("MIC_TIP_LENGTH", "Length of the thicker tip", DRAW, "Medium", "no"),
        ("MIC_TIP_W", "Thickness of the tip", DRAW, "Medium", "yes (notch)"),
        ("MIC_COLLAR_D", "Collar between boom and jack", "Guess", "Low", "bore allows up to 9.5"),
        ("MIC_COLLAR_L", "Length of that collar", "Logitech box-contents sketch, not to scale", "Low", "yes (bore depth)"),
        ("MIC_JACK_D", "Jack diameter", "3.5 mm jack standard", "High", "no"),
        ("MIC_JACK_L", "Jack length", "3.5 mm jack standard", "High", "yes (bore depth)"),
    ]),
    ("Arms, headband and strap (the stand never touches these)", [
        ("ARM_THICKNESS", "Arm thickness", DRAW, "High, +/-0.5", "no"),
        ("ARM_END_V", "Bottom of the arm above the cup's lowest edge, cups slid fully up", DRAW, "Medium, +/-1", "yes (relief)"),
        ("ARM_WIDTH_BOTTOM", "Arm width at its lower end", DRAW, "High, +/-1", "no"),
        ("ARM_WIDTH_TOP", "Arm width just below the bend", DRAW, "High, +/-1", "yes (relief)"),
        ("BAND_WIDTH", "Outside of both headband rails", DRAW, "High, +/-1", "no"),
        ("BAND_RAIL_WIDTH", "One rail", DRAW, "High, +/-1", "no"),
        ("BAND_THICKNESS", "Rail thickness", DRAW, "High, +/-0.5", "no"),
        ("BAND_OFFSET_U", "Band sits this far behind the cup centre", DRAW, "Medium", "no"),
        ("STRAP_WIDTH", "Elastic strap width", DRAW, "Medium, +/-2", "no"),
        ("STRAP_THICKNESS", "Elastic strap thickness", DRAW, "Medium", "no"),
        ("STRAP_DROP", "Top of band down to the strap", DRAW, "Medium", "no"),
    ]),
    ("Receiver, cable and connectors", [
        ("RECEIVER_LENGTH", "Receiver length including USB-A plug", SPEC, "High", "no"),
        ("RECEIVER_WIDTH", "Receiver width", SPEC, "High", "yes (slot)"),
        ("RECEIVER_THICKNESS", "Receiver thickness", SPEC, "High", "yes (slot)"),
        ("USB_A_PLUG", "USB-A plug: width, thickness, length", "USB standard", "High", "yes (slot)"),
        ("USBC_SHELL", "USB-C metal tip: width, thickness, length", "USB-C standard (from memory, not looked up)", "High", "yes"),
        ("USBC_RELIEF", "Flexible strain relief: width, thickness, length", PHOTO, "Medium; thickness low", "carrier only"),
        ("CABLE_DIAMETER", "Cable thickness", PHOTO, "Low", "pinch posts"),
    ]),
]
SOURCES = """## Sources

- **Logitech spec** - [Logitech support specification page](https://support.logi.com/hc/en-us/articles/33142445250455-Specification-G733-LIGHTSPEED-Wireless-Gaming-Headset-Kamisato-Ayaka-Special-Edition) (headset 194 x 190 x 83 mm, receiver 58 x 19 x 8.4 mm) and [Logitech G product page](https://logitechg.com/en-sa/products/gaming-audio/g733-rgb-wireless-headset.html) (278 g).
- **Logitech setup-guide drawing** - vector line art in the [G733 setup guide PDF](https://www.logitech.com/assets/65931/4/g733-wireless-rgb-headset.pdf). I read the coordinates out of the PDF. Scaled so the rear view is 190 mm wide, it comes out 194.5 mm tall against a published 194, so it is a true projection and not a sketch. The side view is scaled to the published 83 mm.
- **iFixit photo** - [charging port](https://www.ifixit.com/Guide/Logitech+G733+Charging+Port+Replacement/159930), [ear pads](https://www.ifixit.com/Guide/Logitech+G733+Wireless+Headset+Ear+Pads+Replacement/172870) and [identification](https://www.ifixit.com/Device/Logitech_G733_Wireless_Headset) photos.
- **No swivel** - [Tom's Guide](https://www.tomsguide.com/reviews/logitech-g733), [Tom's Hardware](https://www.tomshardware.com/reviews/logitech-g733-lightspeed-review-athleisure-audio), [Tech Advisor](https://www.techadvisor.com/article/721697/logitech-g733-lightspeed-review.html).
- **Pad size cross-check** - [Brainwavz](https://www.brainwavzaudio.com/products/hybrid-earpads-for-logitech-g733-g335-g535-headsets-cooling-gel-super-soft-fabric-thicker-memory-foam).

One conflict: iFixit's text says the port is on the *right* cup. Logitech's drawings, the "L" inside the pad in iFixit's own photos, and the mic position all show the **left** cup, so the model uses left.
"""


def write_dimensions(path):
    fmt = lambda v: " x ".join(f"{q:g}" for q in v) if isinstance(v, tuple) else f"{v:g}"
    out = ["# G733 dimensions used in the headset model", "",
           "All in mm unless stated. Generated from `g733_headset.py`, so the values always match the model.",
           "To correct one: edit it at the top of `g733_headset.py`, then run `python build_all.py`.", "",
           "Heights are measured along the cup from its lowest edge. \"Crease\" is the edge where the glossy button strip meets the matte outer shell.", ""]
    seen = set()
    for title, rows in TABLE:
        out += [f"## {title}", "", "| Parameter | Value | What it is | Source | Confidence | Stand uses it? | Yours |", "|---|---|---|---|---|---|---|"]
        for name, what, src, conf, used in rows:
            seen.add(name)
            out.append(f"| `{name}` | {fmt(getattr(H, name))} | {what} | {src} | {conf} | {used} | |")
        out.append("")
    missing = [n for n, v in vars(H).items() if n.isupper() and not n.startswith("_") and n != "COLORS" and n not in seen]
    if missing:
        raise SystemExit(f"Parameters missing from the dimensions table: {missing}")
    path.write_text("\n".join(out) + "\n" + SOURCES, encoding="utf-8")


def export(ctx):
    for d in ("stl", "step"):
        (ROOT / d).mkdir(exist_ok=True)
    for n, p in G.print_layout(ctx["stand"]).items():
        cq.exporters.export(p, str(ROOT / "stl" / f"{n}.stl"), tolerance=.05, angularTolerance=.15)
    H.as_assembly(H.build_headset(mic=True), "G733_headset_reference").export(str(ROOT / "step" / "g733_headset_reference.step"))
    H.as_assembly(ctx["stand"], "G733_stand", G.COLORS).export(str(ROOT / "step" / "g733_stand.step"))
    full = cq.Assembly(name="G733_docked")
    full.add(H.as_assembly(ctx["stand"], "stand", G.COLORS))
    full.add(H.as_assembly({n: p for n, p in ctx["headset"].items() if n != "mic_boom"}, "headset"))
    full.add(H.as_assembly({**ctx["plug"], **ctx["receiver"], **ctx["mic"]}, "accessories", lambda n: accessory_color(n)))
    full.export(str(ROOT / "step" / "g733_docked_assembly.step"))


def accessory_color(n):
    return (.78, .78, .80) if ("tip" in n or n == "receiver_plug") else (.20, .45, .80) if n.startswith("plug") else (.15, .15, .17)


def render(ctx):
    import render_previews as R
    img = ROOT / "images"
    img.mkdir(exist_ok=True)
    st, hs = ctx["stand"], {n: p for n, p in ctx["headset"].items() if n != "mic_boom"}
    acc = {**ctx["plug"], **ctx["receiver"], **ctx["mic"]}

    def scene(stand=True, headset=True, extras=True, clip=None, size=(1600, 1200), shift=None):
        s = R.Scene(size)
        mv = lambda n, p: p.translate(shift[n]) if shift and n in shift else p
        if stand:
            [s.add(mv(n, p).val(), G.COLORS[n], clip=clip) for n, p in st.items()]
        if headset:
            [s.add(p.val(), H.color_of(n), clip=clip) for n, p in hs.items()]
        if extras:
            [s.add(mv(n, p).val(), accessory_color(n), clip=clip) for n, p in acc.items()]
        return s

    scene().shot(img / "1_docked_front.png", (0, 5, 122), (.8, -1.5, .5), 330, parallel=False)
    s = scene()
    s.label("Boom mic", (95, 100, 190), (42, 65, 140))
    s.label("LIGHTSPEED receiver", (-45, 110, 128), (-6, 66, 88))
    s.label("Cable exit", (-45, 130, 30), (0, 75, 12))
    s.shot(img / "2_docked_rear.png", (0, 5, 122), (.9, 1.4, .6), 330, parallel=False)
    s = scene(headset=False)
    s.label("USB-C plug, angled", (118, 5, 95), (28, -2, 60))
    s.label("Notch: dock with the mic attached", (35, -115, 50), (27, -50, 54))
    s.shot(img / "3_stand_empty.png", (0, 8, 55), (.35, -1, 1.1), 250, parallel=False)
    cut = [((0, G.PORT.origin.y, 0), (0, 1, 0))]
    s = scene(clip=cut)
    s.label("Port in left cup", (102, -10, 92), (27, -8, 57))
    s.label("V-shaped seat", (-90, -10, 34), (-44, -8, 54))
    s.label("Plug carrier (adjustable)", (88, -10, 34), (22, -8, 44))
    s.label("Ballast bay", (-98, -10, 10), (-60, -8, 11))
    s.shot(img / "4_section_through_port.png", (0, 0, 78), (0, -1, 0), 185)
    s = scene(headset=False, clip=None, shift={"base_tray": (0, 0, -45), **{n: (28, -8, 48) for n in ("plug_carrier", "plug_clamp")},
                                               **{n: (28, -8, 48) for n in ctx["plug"]}, **{n: (0, 0, 45) for n in ("receiver_body", "receiver_plug", "mic_boom")}})
    s.shot(img / "5_exploded.png", (0, 8, 60), (.5, -1, .75), 330, parallel=False)
    ref = H.build_headset(mic=True)
    s = R.Scene((1600, 1200))
    [s.add(p.val(), H.color_of(n)) for n, p in ref.items()]
    s.shot(img / "6_headset_reference.png", (0, -28, 86), (1.0, -1.3, .5), 305, parallel=False)
    fr = H.rest_frame()
    s = R.Scene((1600, 1000))
    [s.add(p.val(), H.color_of(n)) for n, p in ref.items() if n.startswith("left_") or n == "mic_boom"]
    at = lambda u, v, w: fr.point(u, v, w).toTuple()
    for txt, pos, anc in (("USB-C port", (-8, -26, 8), (H.USB_PORT_U, 1.5, H.USB_PORT_W)), ("Power", (16, -20, 14), (15.5, 4, -5)),
                          ("Volume wheel", (44, -12, 10), (33, 15, -5)), ("Mute", (62, 22, 6), (38.5, 38, -5)), ("Mic", (-52, -22, 6), (-44, 6, -4))):
        s.label(txt, at(*pos), at(*anc))
    s.shot(img / "7_headset_underside.png", at(4, 8, 2), fr.vec(.35, -1, .25).toTuple(), 105, up=fr.vec(0, .2, 1).toTuple())


if __name__ == "__main__":
    write_dimensions(ROOT / "DIMENSIONS.md")
    ok, ctx = assembly_check.run(ROOT / "CHECK_REPORT.md")
    export(ctx)
    if "--no-images" not in sys.argv:
        render(ctx)
    print("\nALL CHECKS PASS" if ok else "\nCHECKS FAILED - see CHECK_REPORT.md before printing")
    sys.exit(0 if ok else 1)
