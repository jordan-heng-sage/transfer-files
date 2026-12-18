"""
Charging cradle for the Logitech G733 - parametric, for FDM printing without supports.

How it works
------------
The headset stands on its own ear cups. Each cup drops into a V-shaped seat that matches the cup's
sloped lower face, so gravity centres it. The LEFT cup lands on a USB-C plug set at the same angle as
the port. Nothing touches the headband or the elastic strap, and the band sits almost fully relaxed.

Printed parts:  base_tray, cradle, plug_carrier, plug_clamp
Headset dimensions come from g733_headset.py - edit them there and everything here re-fits.
"""
import math
import cadquery as cq
from cadquery import Vector
import g733_headset as H

# ============================== PARAMETERS ==============================
# --- How the stand holds the headset ---
DOCK_CANT = 30.0              # cup lean in the stand, degrees (hangs free at 34.7, about 31 with the pads touching)
DOCK_CUP_X = 28.0             # centreline to the cup's lower outer edge; leaves about 8 mm between the pads
SEAT_Z = 50.0                 # height of the cup's lowest edge above the desk (room for plug + cable bend)
WALL_ABOVE_SEAT = 16.0        # how far the cradle rises around the cups
RIDGE_ABOVE_SEAT = 9.0        # lower divider between the cups, clear of the pads

# --- Fit ---
LINER_T = 1.0                 # soft liner on the seats: 1 mm self-adhesive felt or EVA foam. Set 0.3 for none.
SIDE_CLEAR = 0.6              # gap each side of the cup, front and back
PAD_CLEAR = 1.5               # gap around the soft ear pads
CONTROL_CLEAR = 2.0           # extra gap at the power button and volume wheel
MIC_CLEAR = 2.0               # gap round the boom, so you can dock with the mic still attached

# --- Outer shape ---
BODY_W = 156.0
BODY_FRONT = -52.0
BODY_REAR = 74.0
BODY_CORNER_R = 20.0
BODY_TAPER = 5.0              # degrees
TOP_CHAMFER = 2.0

# --- Base tray (cable run + ballast) ---
TRAY_H = 22.0
TRAY_WALL = 3.0
TRAY_FLOOR = 3.0
RIB_T = 2.4
CABLE_BAY_X = (-19.0, 25.0)
CABLE_BAY_FRONT = -16.0
CABLE_EXIT_W = 9.0
CABLE_PINCH_GAP = 4.2         # zig-zag posts that stop a tug on the cable reaching the plug
FOOT_D, FOOT_DEPTH = 20.5, 1.2

# --- USB-C plug carrier ---  (reprint just these two small parts if your cable differs)
PLUG_FACE_GAP = 0.6           # plastic face of the plug sits this far below the port surface
PLUG_SQUEEZE = 0.2            # clamp closes this much tighter than the plug body
PLUG_SIDE_FIT = 0.3           # total side clearance in the carrier
CARRIER_FLOAT = 0.8           # carrier can shift this far each way until its 2 screws are tightened
CARRIER_HALF_W = 12.4
CARRIER_BACK_T = 4.2
CLAMP_T = 5.6
CARRIER_LEDGE = 3.5
EAR_HALF_L = 19.7
EAR_TOP, EAR_T = -4.6, 4.4

# --- Accessories (rear rail) ---
RECEIVER_XY = (0.0, 60.5)
RECEIVER_FIT = 0.8            # total clearance around the receiver body
RECEIVER_GRIP = 16.0          # depth of receiver body held
MIC_XY = (42.0, 58.5)
MIC_FIT = 2.6                 # total clearance around the boom
MIC_BOOM_DEPTH = 12.0         # boom depth held; the jack hangs free in the bore below
MIC_BORE = 9.5                # bore for the collar + jack

# --- Fasteners: eight M3x12 socket-head screws, two M3 washers ---
M3_CLEAR, M3_PILOT, M3_HEAD_D, M3_HEAD_H, M3_LEN = 3.4, 2.7, 6.3, 3.1, 12.0
BASE_SCREWS = [(62, -36), (-62, -36), (62, 57), (-62, 57)]
FEET = [(46, -34), (-46, -34), (46, 56), (-46, 56)]
# ============================ END PARAMETERS ============================

TOP_Z = SEAT_Z + WALL_ABOVE_SEAT
DOCK = H.CupFrame(DOCK_CANT, DOCK_CUP_X, SEAT_Z)


def in_dock(wp):
    """Cup-local solid -> world, left cup."""
    return cq.Workplane(obj=wp.val().located(DOCK.loc))


def port_plane():
    """USB-C port of the docked headset in the world. z points up into the headset, x runs along the
    connector (toward the rear), y points toward the middle of the stand."""
    p, d = H.port_frame_local()
    return cq.Plane(origin=DOCK.point(*p.toTuple()).toTuple(), xDir=DOCK.vec(d.y, -d.x, 0).toTuple(),
                    normal=DOCK.vec(*d.toTuple()).toTuple())


PORT = port_plane()


def in_port(wp):
    return cq.Workplane(obj=wp.val().located(cq.Location(PORT)))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def footprint(z=0.0, inset=0.0):
    w, d = BODY_W - 2 * inset, BODY_REAR - BODY_FRONT - 2 * inset
    r = max(BODY_CORNER_R - inset, 1)
    sk = cq.Sketch().rect(w, d).vertices().fillet(r)
    return cq.Workplane("XY", origin=(0, (BODY_FRONT + BODY_REAR) / 2, z)).placeSketch(sk)


# ------------------------------ what gets carved out ------------------------------
def cup_pocket():
    """The cup plus its clearances. LINER_T is the gap on the two load-bearing faces of the V."""
    shell = H.shell_solid(grow=SIDE_CLEAR, drop=LINER_T - SIDE_CLEAR, out=.53 * LINER_T)
    # carry the seat floor straight on under the pad: lifting the left cup off its angled plug slides the
    # right cup inward, so there must be no step behind its rim
    under = cq.Workplane("XY", origin=(0, SIDE_CLEAR - LINER_T, -36)).polyline(H.cup_outline(SIDE_CLEAR)).close() \
        .extrude(36 - H.CUP_RIM_THICKNESS + .01)
    shell = shell.union(under)
    pad = H.pad_solid(grow=PAD_CLEAR, opening=False)
    b = H.ARM_WIDTH_TOP / 2 + 3
    arm = box(-b, b, H.ARM_END_V - 3, 110, H.CUP_SHELL_DEPTH - 4, 45)
    return [in_dock(w) for w in (shell, pad, arm)]


def control_reliefs():
    """Room for the power button, volume wheel and an attached mic (left cup only)."""
    u0, u1 = H.POWER_BTN_U
    button = (cq.Workplane("XY", origin=(0, 0, -8.6)).polyline(H.cup_outline(LINER_T + CONTROL_CLEAR)).close().extrude(6.8)
              .intersect(box(u0 - 1.5, u1 + 1.5, -5, 20, -9, 0)))
    w0, w1 = H.WHEEL_W
    wheel = cq.Workplane("XY", origin=(*H.WHEEL_CENTRE, w0 - 1.5)).circle(H.WHEEL_RADIUS + CONTROL_CLEAR).extrude(w1 - w0 + 3)
    p, _ = H.mic_axis_local()
    a = math.radians(H.MIC_ANGLE)
    low = lambda u: p.y - ((H.MIC_BOOM_H + 1) / 2 + MIC_CLEAR) / math.cos(a) - (p.x - u) * math.tan(a)
    wa, wb = p.z + H.MIC_BOOM_W / 2 - H.MIC_TIP_W - MIC_CLEAR, p.z + H.MIC_BOOM_W / 2 + MIC_CLEAR
    mic = (cq.Workplane("XY", origin=(0, 0, wa)).polyline([(p.x + 8, low(p.x + 8)), (-75, low(-75)), (-75, 60), (p.x + 8, 60)])
           .close().extrude(wb - wa))
    return [in_dock(w) for w in (button, wheel, mic)]


def carrier_bottom():
    return -(PLUG_FACE_GAP + H.USBC_OVERMOLD[2] + CARRIER_LEDGE)


def carrier_y():
    """(back of body, split line, front of clamp) in port y."""
    half = H.USBC_OVERMOLD[1] / 2
    return -(half + CARRIER_BACK_T - PLUG_SQUEEZE / 2), half - .3, half - PLUG_SQUEEZE / 2 + CLAMP_T


def carrier_socket():
    """Cavity the plug carrier drops into, then a tunnel for the cable. Returns (cavity, pilot holes)."""
    g = CARRIER_FLOAT + .2
    y0, ys, y1 = carrier_y()
    zb, seat = carrier_bottom(), EAR_TOP - EAR_T
    cav = box(-CARRIER_HALF_W - g, CARRIER_HALF_W + g, y0 - g, y1 + g, zb - 1.0, 4)
    cav = cav.union(box(-EAR_HALF_L - g, EAR_HALF_L + g, y0 - g, ys + g, seat, 4))
    cav = cav.union(box(-11, 11, -6, 7.5, zb - 40, zb))
    pilots = (cq.Workplane("XY", origin=(0, 0, seat + .1)).pushPoints(ear_screws()).circle(M3_PILOT / 2).extrude(-10))
    return in_port(cav), cq.Workplane(obj=cq.Compound.makeCompound([s.located(cq.Location(PORT)) for s in pilots.vals()[0].Solids()]))


def ear_screws():
    y0, ys, _ = carrier_y()
    x = CARRIER_HALF_W + 3.6
    return [(x, (y0 + ys) / 2), (-x, (y0 + ys) / 2)]


# ------------------------------ printed parts ------------------------------
def cradle():
    h = TOP_Z - TRAY_H
    body = footprint(TRAY_H).extrude(h, taper=BODY_TAPER)
    body = body.faces(">Z").edges().chamfer(TOP_CHAMFER)
    # lower valley between the cups
    body = body.cut(box(-15, 15, BODY_FRONT - 5, 46, SEAT_Z + RIDGE_ABOVE_SEAT, TOP_Z + 5))
    for c in cup_pocket():
        body = body.cut(c).cut(c.mirror("YZ"))
    for c in control_reliefs():
        body = body.cut(c)
    cav, pilots = carrier_socket()
    body = body.cut(cav).cut(pilots)
    # receiver: body pocket, ledge, then an opening down to the cable bay
    rx, ry = RECEIVER_XY
    pw, pt, pl = H.USB_A_PLUG
    rw, rt = H.RECEIVER_WIDTH + RECEIVER_FIT, H.RECEIVER_THICKNESS + RECEIVER_FIT
    ledge = TOP_Z - RECEIVER_GRIP
    at = lambda x, y, z: cq.Workplane("XY", origin=(x, y, z))
    body = body.cut(at(rx, ry, ledge).rect(rw, rt).extrude(40).edges("|Z").fillet(1))
    body = body.cut(at(rx, ry, ledge - 3).rect(pw + 1.2, pt + 1.2).extrude(4))
    body = body.cut(at(rx, ry, TRAY_H - 1).rect(17.5, 9.2).extrude(ledge - 2 - TRAY_H + 1))
    # mic: boom pocket, then a bore so the jack never carries load
    mx, my = MIC_XY
    body = body.cut(at(mx, my, TOP_Z - MIC_BOOM_DEPTH).rect(H.MIC_BOOM_H + MIC_FIT, H.MIC_BOOM_W + MIC_FIT).extrude(40).edges("|Z").fillet(1.5))
    body = body.cut(at(mx, my, TOP_Z - MIC_BOOM_DEPTH - H.MIC_COLLAR_L - H.MIC_JACK_L - 2).circle(MIC_BORE / 2).extrude(60))
    for x, y in BASE_SCREWS:
        body = body.cut(at(x, y, TRAY_H - .1).circle(M3_PILOT / 2).extrude(10.1))
    for txt, x in (("L", 47), ("R", -47)):
        body = body.cut(cq.Workplane("XZ", origin=(x, BODY_FRONT - 1, 37)).text(txt, 15, -4.2, kind="bold"))
    return body


def base_tray():
    inner = footprint(TRAY_FLOOR, TRAY_WALL).extrude(TRAY_H)
    body = footprint(0).extrude(TRAY_H).faces("<Z").edges().chamfer(1.0).cut(inner)
    x0, x1 = CABLE_BAY_X
    h = TRAY_H - TRAY_FLOOR
    rear = BODY_REAR - TRAY_WALL
    ribs = box(x0 - RIB_T, x1 + RIB_T, CABLE_BAY_FRONT - RIB_T, rear, TRAY_FLOOR, TRAY_H) \
        .cut(box(x0, x1, CABLE_BAY_FRONT, rear + 1, TRAY_FLOOR, TRAY_H + 1))
    ribs = ribs.union(box(-RIB_T / 2, RIB_T / 2, BODY_FRONT + TRAY_WALL - 1, CABLE_BAY_FRONT - RIB_T + 1, TRAY_FLOOR, TRAY_H))
    bosses = cq.Workplane("XY", origin=(0, 0, TRAY_FLOOR)).pushPoints(BASE_SCREWS).circle(5.5).extrude(h)
    # cable pinch posts: the cable snakes past three posts behind the exit slot
    r, gap = 4.0, CABLE_PINCH_GAP
    posts = cq.Workplane("XY", origin=(0, 0, TRAY_FLOOR)).pushPoints(
        [(-r - gap / 2 + 2.2, rear - 6), (r + gap / 2 - 2.2, rear - 6 - 2 * r - gap * .55), (-r - gap / 2 + 2.2, rear - 6 - 4 * r - gap * 1.1)]) \
        .circle(r).extrude(h - 4)
    body = body.union(ribs).union(bosses).union(posts)
    body = body.cut(box(-CABLE_EXIT_W / 2, CABLE_EXIT_W / 2, rear - 1, BODY_REAR + 1, TRAY_FLOOR + 1.5, TRAY_H + 1))
    seat = M3_LEN - 8.0  # plastic left above the screw head; 8 mm of thread bites into the cradle
    body = body.cut(cq.Workplane("XY").pushPoints(BASE_SCREWS).circle(M3_HEAD_D / 2).extrude(TRAY_H - seat))
    body = body.cut(cq.Workplane("XY").pushPoints(BASE_SCREWS).circle(M3_CLEAR / 2).extrude(TRAY_H + 1))
    return body.cut(cq.Workplane("XY").pushPoints(FEET).circle(FOOT_D / 2).extrude(FOOT_DEPTH))


def ballast_volume():
    """Free volume (mm3) of the two side bays and two front bays."""
    full = footprint(TRAY_FLOOR, TRAY_WALL).extrude(TRAY_H - TRAY_FLOOR)
    x0, x1 = CABLE_BAY_X
    bay = box(x0 - RIB_T, x1 + RIB_T, CABLE_BAY_FRONT - RIB_T, BODY_REAR, 0, 50)
    return full.cut(bay).cut(base_tray()).val().Volume()


def _clamp_screws():
    return [(s * (H.USBC_OVERMOLD[0] / 2 + M3_PILOT / 2 + 1.35), -13.2) for s in (1, -1)]


def carrier_local():
    """Plug carrier in port coordinates: open-fronted channel the plug is laid into, with two screw ears."""
    ow, ot, ol = H.USBC_OVERMOLD
    y0, ys, _ = carrier_y()
    top, zb = -PLUG_FACE_GAP - 1.0, carrier_bottom()
    b = box(-CARRIER_HALF_W, CARRIER_HALF_W, y0, ys, zb, top)
    b = b.union(box(-EAR_HALF_L, EAR_HALF_L, y0, ys, EAR_TOP - EAR_T, EAR_TOP)).edges("|Y").chamfer(.6)
    half = (ow + PLUG_SIDE_FIT) / 2
    b = b.cut(box(-half, half, -ot / 2 + PLUG_SQUEEZE / 2, ys + 1, -PLUG_FACE_GAP - ol, 1))
    rw, rt, _ = H.USBC_RELIEF
    b = b.cut(box(-rw / 2 - .4, rw / 2 + .4, -rt / 2 - .4, ys + 1, zb - 1, 0))
    b = b.cut(cq.Workplane("XY", origin=(0, 0, EAR_TOP + .1)).pushPoints(ear_screws())
              .circle(M3_CLEAR / 2 + CARRIER_FLOAT - .2).extrude(-EAR_T - .2))
    for x, z in _clamp_screws():
        b = b.cut(cq.Workplane("XZ", origin=(x, ys + .1, z)).circle(M3_PILOT / 2).extrude(ys + .1 - y0 - .6))
    return b


def clamp_local():
    _, _, y1 = carrier_y()
    yc = y1 - CLAMP_T
    top, zb = -PLUG_FACE_GAP - 1.0, carrier_bottom()
    c = box(-CARRIER_HALF_W, CARRIER_HALF_W, yc, y1, zb, top).edges("|Y").chamfer(.6)
    for x, z in _clamp_screws():
        c = c.cut(cq.Workplane("XZ", origin=(x, y1 + .1, z)).circle(M3_CLEAR / 2).extrude(CLAMP_T + 1))
        c = c.cut(cq.Workplane("XZ", origin=(x, y1 + .1, z)).circle(M3_HEAD_D / 2).extrude(M3_HEAD_H + .1))
    return c


# ------------------------------ assembled views of the bought-in bits ------------------------------
def plug_in_place():
    return {n: in_port(p.translate((0, 0, -PLUG_FACE_GAP))) for n, p in H.usb_c_plug().items()}


def receiver_parked():
    x, y = RECEIVER_XY
    z = TOP_Z - RECEIVER_GRIP - H.USB_A_PLUG[2]
    return {n: p.translate((x, y, z)) for n, p in H.receiver().items()}


def mic_parked():
    z = TOP_Z - MIC_BOOM_DEPTH  # the boom's end rests on the pocket floor, the jack hangs free below
    return {"mic_boom": H.mic_boom().translate((*MIC_XY, z))}


def stand_parts():
    return {"base_tray": base_tray(), "cradle": cradle(), "plug_carrier": in_port(carrier_local()), "plug_clamp": in_port(clamp_local())}


def fit_test(cradle_part):
    """Just the left seat and plug socket, to check the fit before printing the whole cradle."""
    return cradle_part.intersect(box(-6, 70, BODY_FRONT, 47, 31, TOP_Z + 1))


def print_layout(parts):
    """Each part turned to its printing position, sitting on Z = 0."""
    out = {"base_tray": parts["base_tray"], "cradle": parts["cradle"],
           "plug_carrier": carrier_local().rotate((0, 0, 0), (1, 0, 0), 90),
           "plug_clamp": clamp_local().rotate((0, 0, 0), (1, 0, 0), 90), "fit_test_left_seat": fit_test(parts["cradle"])}
    for n, p in out.items():
        bb = p.val().BoundingBox()
        out[n] = p.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    return out


COLORS = {"base_tray": (.30, .33, .38), "cradle": (.88, .88, .86), "plug_carrier": (.95, .55, .15), "plug_clamp": (.98, .70, .30)}

if __name__ == "__main__":
    for n, p in stand_parts().items():
        bb = p.val().BoundingBox()
        print(f"{n:14s} valid={p.val().isValid()} solids={len(p.solids().vals())} "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  {p.val().Volume()/1000:.1f} cm3")
    print(f"ballast space {ballast_volume()/1000:.0f} cm3")
