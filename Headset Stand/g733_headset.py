"""
Logitech G733 LIGHTSPEED - parametric REFERENCE model (not for printing).

Measure your own headset, edit the parameters below, then run:  python build_all.py
The stand (g733_stand.py) reads these values, so it re-fits itself to whatever you enter here.

Where the numbers come from
---------------------------
[SPEC]  Published by Logitech.
[DRAW]  Measured from the vector line art in Logitech's own G733 setup guide PDF.
        The rear view (step 3) is a true projection: scaled so its width is the published
        190 mm, its height comes out at 194.5 mm against a published 194 mm.
[PHOTO] Scaled from iFixit teardown photos.
[REVIEW] Reported by published reviews (links in DIMENSIONS.md).
[STD]   Set by a connector standard (USB-C, USB-A, 3.5 mm jack).
[GUESS] Not found anywhere - plausible value only. Measure it.

Coordinates (mm)
----------------
World: X = left/right (the wearer's LEFT cup is at +X), Y = front/back (headset faces -Y), Z up.
Cup:   u = toward the REAR of the headset, v = up along the cup, w = outward from the head.
       u=0 is the cup's front-back centre, v=0 its lowest edge, w=0 the outer edge of the rim.
"""
import math
import cadquery as cq
from cadquery import Vector

# ============================== PARAMETERS ==============================
# --- Overall, at rest, cups fully retracted ---
OVERALL_HEIGHT = 194.0        # [SPEC]
OVERALL_WIDTH = 190.0         # [SPEC] across the widest part of the arms
OVERALL_DEPTH = 83.0          # [SPEC] front to back = cup front-back width

# --- Ear cup ---
CUP_HEIGHT = 109.7            # [DRAW] along the cup
CUP_WIDTH = 83.0              # [SPEC/DRAW] front to back
CUP_RIM_THICKNESS = 8.1       # [DRAW] glossy rim strip that carries the buttons and USB-C port
CUP_RIM_DRAFT = 1.2           # [DRAW] outer edge of the rim is this much smaller all round
CUP_SHELL_DEPTH = 19.1        # [DRAW] rim outer edge to the flat plateau under the arm
CUP_BEVEL_HEIGHT = 28.4       # [DRAW] height of the sloped face under the plateau (the stand's seat)
CUP_BEVEL_BULGE = 1.7         # [DRAW] how far that sloped face bows outward at its middle
CUP_CANT_REST = 34.7          # [DRAW] degrees the cup leans, top outward, hanging free
CUP_CORNER_X_REST = 13.4      # [DRAW] headset centreline to the cup's lowest corner, hanging free
CUP_SWIVEL = 0.0              # [REVIEW] the G733 cups do NOT swivel...
CUP_PLAY = 10.0               # [REVIEW] ...they only have "about a centimetre of play"
CUP_SLIDE_TRAVEL = 14.0       # [DRAW] up/down size adjustment of the cup on its arm

# --- Ear pad ---
PAD_BASE_W = -9.8             # [DRAW] where the fabric starts
PAD_FACE_TOP_W = -28.5        # [DRAW] face that touches your head, upper part
PAD_FACE_BOTTOM_W = -33.2     # [DRAW] same face near the bottom, where the pad is thicker
PAD_OPENING_H = 60.0          # [DRAW]
PAD_OPENING_W = 40.0          # [DRAW]

# --- USB-C charging port (bottom edge of the LEFT cup) ---  *** CHECK THESE FIRST ***
USB_PORT_U = -1.45            # [DRAW, PHOTO agrees within 0.5] centre, 1.45 mm forward of cup centre
USB_PORT_W = -5.05            # [DRAW] centre, inward from the rim's outer edge
USB_PORT_TILT = 8.0           # [DRAW 9, PHOTO 6] degrees the port points rearward of straight down
USB_PORT_RECESS = 0.8         # [GUESS] metal receptacle mouth sits this far inside the surface
USB_OPENING_L = 9.3           # [DRAW] cut-out in the cup, long side (front-back)
USB_OPENING_W = 3.8           # [DRAW] cut-out in the cup, short side

# --- Neighbouring controls (the stand must not press or rub these) ---
POWER_BTN_U = (10.1, 21.0)    # [DRAW]
WHEEL_CENTRE = (25.8, 20.8)   # [DRAW] (u, v)
WHEEL_RADIUS = 9.5            # [DRAW, PHOTO agrees] volume wheel
WHEEL_W = (-7.0, -3.9)        # [DRAW]
MUTE_BTN_V = (33.3, 45.3)     # [DRAW]
MUTE_BTN_PROUD = 1.2          # [DRAW]
LED_V = (15.0, 75.0)          # [PHOTO] front light strip

# --- Boom mic (front bottom corner of the LEFT cup) ---
MIC_PORT_V = 8.7              # [DRAW] centre height above the cup's lowest edge
MIC_PORT_W = -3.9             # [DRAW]
MIC_ANGLE = 13.7              # [DRAW] degrees the boom points below "straight forward"
MIC_BOOM_LENGTH = 104.0       # [DRAW] tip to cup surface, boom straight
MIC_BOOM_H = 10.0             # [DRAW] boom section, tall side
MIC_BOOM_W = 5.7              # [DRAW] boom section, thin side
MIC_TIP_LENGTH = 36.0         # [DRAW]
MIC_TIP_W = 8.4               # [DRAW]
MIC_COLLAR_D = 6.0            # [GUESS] round collar between boom and jack
MIC_COLLAR_L = 11.5           # [DRAW, schematic view]
MIC_JACK_D = 3.5              # [STD]
MIC_JACK_L = 14.0             # [STD]

# --- Arm and headband ---
ARM_THICKNESS = 7.1           # [DRAW]
ARM_END_V = 32.3              # [DRAW] lowest point of the arm on the cup, cups retracted
ARM_WIDTH_BOTTOM = 24.5       # [DRAW]
ARM_WIDTH_TOP = 31.0          # [DRAW]
BAND_WIDTH = 44.5             # [DRAW] outside of both rails
BAND_RAIL_WIDTH = 12.4        # [DRAW] each rail
BAND_THICKNESS = 7.0          # [DRAW]
BAND_OFFSET_U = 2.3           # [DRAW] band sits this far behind the cup centre
STRAP_WIDTH = 38.0            # [DRAW]
STRAP_THICKNESS = 2.0         # [DRAW]
STRAP_DROP = 19.0             # [DRAW] band top to strap top

# --- LIGHTSPEED receiver ---
RECEIVER_LENGTH = 58.0        # [SPEC] including the USB-A plug
RECEIVER_WIDTH = 19.0         # [SPEC]
RECEIVER_THICKNESS = 8.4      # [SPEC]
USB_A_PLUG = (12.0, 4.5, 12.0)  # [STD] width, thickness, length

# --- Charging cable plug ---
USBC_SHELL = (8.25, 2.40, 6.65)     # [STD] metal tip: width, thickness, length
USBC_OVERMOLD = (12.2, 6.3, 17.6)   # [PHOTO width/length, GUESS thickness; STD maximum 12.35 x 6.5]
USBC_RELIEF = (7.0, 5.0, 18.4)      # [PHOTO] flexible strain relief
CABLE_DIAMETER = 3.8                # [PHOTO]

HEADSET_MASS_G = 278.0        # [SPEC]
# ============================ END PARAMETERS ============================

# Cup silhouette (u, v) traced from the setup guide's side view, for an 83.0 x 109.7 mm cup.
_OUTLINE = [(-14.3, 0.0), (-5, 0.75), (1.7, 1.7), (8.3, 3.0), (14.7, 4.6), (20.1, 6.6), (25.0, 9.5),
            (29.3, 13.4), (32.2, 18.6), (34.2, 25.6), (36.0, 33.2), (37.4, 42), (38.6, 49.5), (39.9, 58.4),
            (41.0, 69), (41.5, 77), (40.9, 83.4), (38.6, 89.2), (34.6, 93.7), (28.0, 98.4), (19.5, 103.4),
            (10.5, 107.9), (0.5, 109.7), (-9.5, 108.0), (-18.5, 103.3), (-26.0, 98.7), (-32.8, 93.8),
            (-38.0, 88.3), (-40.8, 81.5), (-41.5, 74.9), (-41.2, 64), (-40.5, 52.5), (-39.3, 39.1),
            (-37.8, 26.8), (-36.3, 17.3), (-34.5, 11.0), (-31.2, 5.4), (-26.2, 2.0), (-20.8, 0.5)]


# ------------------------------ geometry helpers ------------------------------
def offset_outline(pts, grow):
    """Move each point of a counter-clockwise outline outward by `grow`."""
    out, n = [], len(pts)
    for i, (u, v) in enumerate(pts):
        (u0, v0), (u1, v1) = pts[i - 1], pts[(i + 1) % n]
        du, dv = u1 - u0, v1 - v0
        length = math.hypot(du, dv)
        out.append((u + grow * dv / length, v - grow * du / length))
    return out


def cup_outline(grow=0.0):
    """Cup silhouette points, scaled to the parameters and offset outward by `grow`."""
    return offset_outline([(u * CUP_WIDTH / 83.0, v * CUP_HEIGHT / 109.7) for u, v in _OUTLINE], grow)


def outline_v_bottom(u):
    """Height of the cup's bottom edge at front-back position u."""
    pts = sorted(p for p in cup_outline() if p[1] < CUP_HEIGHT * 0.35)
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u0 <= u <= u1:
            return v0 + (v1 - v0) * (u - u0) / (u1 - u0)
    raise ValueError(u)


def spline_wire(pts3):
    return cq.Wire.assembleEdges([cq.Edge.makeSpline([Vector(*p) for p in pts3], periodic=True)])


def rim_surface_v(u, w):
    """Height of the outside surface of the rim strip at (u, w) along the bottom edge."""
    return outline_v_bottom(u) + CUP_RIM_DRAFT * (1 + w / CUP_RIM_THICKNESS)


class CupFrame:
    """Places cup-local (u, v, w) in the world, for the left (+X) cup."""

    def __init__(self, cant, x0, z0):
        self.cant, self.x0, self.z0 = cant, x0, z0
        s, c = math.sin(math.radians(cant)), math.cos(math.radians(cant))
        self.s, self.c = s, c
        self.plane = cq.Plane(origin=(x0, 0, z0), xDir=(0, 1, 0), normal=(c, 0, -s))
        self.loc = cq.Location(self.plane)

    def point(self, u, v, w):
        return Vector(self.x0 + v * self.s + w * self.c, u, self.z0 + v * self.c - w * self.s)

    def vec(self, u, v, w):
        return Vector(v * self.s + w * self.c, u, v * self.c - w * self.s)

    def local(self, x, z):
        """World (x, z) -> (v, w)."""
        dx, dz = x - self.x0, z - self.z0
        return dx * self.s + dz * self.c, dx * self.c - dz * self.s


def rest_frame():
    """Cup pose with the headset hanging free. The rim's outer corner is at Z = 0."""
    t = math.radians(CUP_CANT_REST)
    return CupFrame(CUP_CANT_REST, CUP_CORNER_X_REST - CUP_RIM_DRAFT * math.sin(t), -CUP_RIM_DRAFT * math.cos(t))


def port_frame_local():
    """USB-C port in cup coordinates: (surface point, unit vector pointing INTO the headset)."""
    t = math.radians(USB_PORT_TILT)
    return Vector(USB_PORT_U, rim_surface_v(USB_PORT_U, USB_PORT_W), USB_PORT_W), Vector(-math.sin(t), math.cos(t), 0)


def port_plane_local():
    """Plane on the port: x = long side of the connector, z = into the headset."""
    p, d = port_frame_local()
    return cq.Plane(origin=p.toTuple(), xDir=(d.y, -d.x, 0), normal=d.toTuple())


def mic_axis_local():
    """Mic boom root in cup coordinates and the direction the boom points."""
    a = math.radians(MIC_ANGLE)
    d = Vector(-math.cos(a), -math.sin(a), 0)
    us = [u for u, v in cup_outline() if u < -20 and v < 40]
    vs = [v for u, v in cup_outline() if u < -20 and v < 40]
    pairs = sorted(zip(vs, us))
    u_root = next(u0 + (u1 - u0) * (MIC_PORT_V - v0) / (v1 - v0)
                  for (v0, u0), (v1, u1) in zip(pairs, pairs[1:]) if v0 <= MIC_PORT_V <= v1)
    return Vector(u_root, MIC_PORT_V, MIC_PORT_W), d


# ------------------------------ cup parts (cup-local) ------------------------------
def shell_solid(grow=0.0, drop=0.0, out=0.0):
    """Hard plastic shell. `grow` offsets the silhouette, `drop` lowers it, `out` moves the outer faces
    outward - the stand uses those three to carve a pocket with clearance."""
    k = CUP_RIM_DRAFT
    inner = [(u, v - drop, -CUP_RIM_THICKNESS) for u, v in cup_outline(grow)]
    crease = [(u, v - drop, 0 + out) for u, v in cup_outline(grow - k)]

    def section(w, v_bottom, v_top, u_scale):
        pts = [(u * u_scale, v_bottom + v / CUP_HEIGHT * (v_top - v_bottom)) for u, v in cup_outline()]
        return [(u, v - drop, w + out) for u, v in offset_outline(pts, grow)]

    d, b = CUP_SHELL_DEPTH, CUP_BEVEL_HEIGHT
    top = CUP_HEIGHT - 18.5
    mid = section(d * .5, k + b * .5 - CUP_BEVEL_BULGE, CUP_HEIGHT - 8.0, .77)
    plateau = section(d, k + b, top, .5)
    rim = cq.Solid.makeLoft([spline_wire(inner), spline_wire(crease)], True)
    body = cq.Solid.makeLoft([spline_wire(crease), spline_wire(mid), spline_wire(plateau)], True)
    return cq.Workplane(obj=rim).union(cq.Workplane(obj=body))


def pad_solid(grow=0.0, opening=True):
    """Ear pad, thicker at the bottom, as three lofted sections with a progressively tilted face."""
    # planar sections only: use a straight tilt so each wire stays flat
    def tilted(inset, w_top, w_bottom):
        pts = cup_outline(grow - inset)
        return [(u, v, w_bottom + (w_top - w_bottom) * v / CUP_HEIGHT) for u, v in pts]

    g = grow
    wires = [tilted(2.0, PAD_BASE_W, PAD_BASE_W), tilted(1.0, -16 - g * .3, -16 - g * .3),
             tilted(3.0, PAD_FACE_TOP_W + 5 - g * .6, PAD_FACE_BOTTOM_W + 5 - g * .6),
             tilted(10.0, PAD_FACE_TOP_W - g, PAD_FACE_BOTTOM_W - g)]
    pad = cq.Workplane(obj=cq.Solid.makeLoft([spline_wire(w) for w in wires], True))
    base = cq.Workplane("XY", origin=(0, 0, PAD_BASE_W - .01)).polyline(cup_outline(grow - 2.0)).close() \
        .extrude(-PAD_BASE_W - CUP_RIM_THICKNESS + .02)
    pad = pad.union(base)
    if opening:
        c = CUP_HEIGHT * .52
        hole = cq.Workplane("XY", origin=(0, c, -60)).ellipse(PAD_OPENING_W / 2, PAD_OPENING_H / 2).extrude(60 + PAD_BASE_W - 2)
        pad = pad.cut(hole)
    return pad


def slot(plane, length, width, z0, z1):
    """Rounded USB-C style slot between z0 and z1 along the plane normal."""
    return cq.Workplane(plane).workplane(offset=z0).slot2D(length, width).extrude(z1 - z0)


def left_cup_parts():
    """Shell with controls, port and mic hole; all in cup coordinates."""
    shell = shell_solid()
    # recess that the arm slides in
    recess = cq.Workplane("XY", origin=(0, 62, CUP_SHELL_DEPTH - 1.5)).rect(34, 62).extrude(6).edges("|Z").fillet(6)
    shell = shell.cut(recess)
    parts = {}
    pl = port_plane_local()
    shell = shell.cut(slot(pl, USB_OPENING_L, USB_OPENING_W, -3, USB_PORT_RECESS + 8.2))
    r0 = USB_PORT_RECESS
    receptacle = (slot(pl, 8.94, 3.20, r0, r0 + 7.6).cut(slot(pl, 8.34, 2.56, r0 - 1, r0 + 6.9))
                  .union(cq.Workplane(pl).workplane(offset=r0 + 1.6).rect(6.69, 0.70).extrude(5.4)))
    parts["usb_c_receptacle"] = receptacle
    # mic hole
    p, d = mic_axis_local()
    mic_pl = cq.Plane(origin=p.toTuple(), xDir=(0, 0, 1), normal=(-d).toTuple())
    shell = shell.cut(cq.Workplane(mic_pl).workplane(offset=-4).circle(MIC_COLLAR_D / 2 + .3).extrude(4 + MIC_COLLAR_L)) \
        .cut(cq.Workplane(mic_pl).circle(MIC_JACK_D / 2 + .15).extrude(MIC_COLLAR_L + MIC_JACK_L))
    # controls
    wheel = cq.Workplane("XY", origin=(*WHEEL_CENTRE, WHEEL_W[0])).circle(WHEEL_RADIUS).extrude(WHEEL_W[1] - WHEEL_W[0])
    shell = shell.cut(cq.Workplane("XY", origin=(*WHEEL_CENTRE, WHEEL_W[0] - .3)).circle(WHEEL_RADIUS + .4)
                      .extrude(WHEEL_W[1] - WHEEL_W[0] + .6))
    v0, v1 = MUTE_BTN_V
    mute_skin = cq.Workplane("XY", origin=(0, 0, -6.7)).polyline(cup_outline(MUTE_BTN_PROUD)).close().extrude(3.7)
    mute = mute_skin.intersect(cq.Workplane("XY", origin=(38, (v0 + v1) / 2, -6.7)).rect(8, v1 - v0).extrude(3.7)).cut(shell)
    ub = POWER_BTN_U
    power = (cq.Workplane("XY", origin=(0, 0, -7.1)).polyline(cup_outline(-.2)).close().extrude(3.8)
             .intersect(cq.Workplane("XY", origin=(sum(ub) / 2, 6, -7.1)).rect(ub[1] - ub[0], 14).extrude(3.8)))
    power = power.translate((0, -.5, 0)).cut(shell)
    parts.update(shell=shell, wheel=wheel, mute_button=mute, power_button=power)
    return parts


def led_strip():
    skin = shell_solid(grow=.5, out=.35).cut(shell_solid())
    box = cq.Workplane("XY", origin=(-36, sum(LED_V) / 2, -2.2)).rect(16, LED_V[1] - LED_V[0]).extrude(3.2)
    return skin.intersect(box)


# ------------------------------ mic, receiver, cable ------------------------------
def mic_boom():
    """Boom along +Z: jack tip at the bottom, boom root face at Z = 0, boom rising to its length."""
    L, t = MIC_BOOM_LENGTH, MIC_TIP_LENGTH
    boom = cq.Workplane("XY").rect(MIC_BOOM_H, MIC_BOOM_W).extrude(L - t).edges("|Z").fillet(1.5)
    off = (MIC_TIP_W - MIC_BOOM_W) / 2
    tip = (cq.Workplane("XY", origin=(0, -off, L - t)).rect(MIC_BOOM_H + 1, MIC_TIP_W).extrude(t).edges("|Z").fillet(1.8)
           .faces(">Z").chamfer(2))
    collar = cq.Workplane("XY").circle(MIC_COLLAR_D / 2).extrude(-MIC_COLLAR_L)
    jack = cq.Workplane("XY", origin=(0, 0, -MIC_COLLAR_L)).circle(MIC_JACK_D / 2).extrude(-MIC_JACK_L) \
        .faces("<Z").chamfer(.9)
    return boom.union(tip).union(collar).union(jack)


def mic_plane_local():
    p, d = mic_axis_local()
    return cq.Plane(origin=p.toTuple(), xDir=(-d.y, d.x, 0), normal=d.toTuple())


def receiver():
    """Receiver standing on its plug: USB-A tip at Z = 0, body above."""
    pw, pt, pl = USB_A_PLUG
    body = cq.Workplane("XY", origin=(0, 0, pl)).rect(RECEIVER_WIDTH, RECEIVER_THICKNESS) \
        .extrude(RECEIVER_LENGTH - pl).edges("|Z or >Z").fillet(1.2)
    plug = cq.Workplane("XY").rect(pw, pt).extrude(pl + .1)
    return {"receiver_body": body, "receiver_plug": plug}


def usb_c_plug():
    """Cable end: overmold face at Z = 0, metal tip pointing +Z, cable going -Z."""
    sw, st, sl = USBC_SHELL
    ow, ot, ol = USBC_OVERMOLD
    rw, rt, rl = USBC_RELIEF
    pl = cq.Plane.XY()
    tip = slot(pl, sw, st, 0, sl).cut(slot(pl, sw - .6, st - .6, .9, sl + 1))
    mold = cq.Workplane("XY").rect(ow, ot).extrude(-ol).edges("|Z").fillet(1.6)
    relief = cq.Workplane("XY", origin=(0, 0, -ol)).rect(rw, rt).workplane(offset=-rl).circle(CABLE_DIAMETER / 2 + .3).loft(combine=True)
    return {"plug_tip": tip, "plug_overmold": mold, "plug_relief": relief}


# ------------------------------ arm + headband ------------------------------
# Arm profile in rest-pose world (x, z), traced from the setup guide's rear view.
_ARM_OUTER = [(92.1, 68.2), (94.3, 72.2), (95.0, 75.8), (94.1, 80.0), (87.5, 96.2), (86.2, 100.5), (85.6, 105.8)]
_ARM_INNER = [(78.6, 104.8), (79.0, 100.0), (80.6, 94.4), (86.9, 79.0), (87.6, 76.0), (87.0, 72.8)]
_BUCKLE = [(78.3, 98.5), (78.55, 108.4), (77.8, 121.3), (76.9, 127.4), (73.7, 137.7), (70.7, 135.6), (73.3, 126.9),
           (74.8, 116.5), (74.9, 106.2), (74.6, 100.5)]
_JOINT = (82.1, 105.3)
_STRAP_START = (72.2, 136.7)


def _bezier(p0, t0, p3, k0, k3, n=24):
    """Cubic from p0 (unit tangent t0) to the crown p3, arriving horizontally."""
    p1 = (p0[0] + t0[0] * k0, p0[1] + t0[1] * k0)
    p2 = (p3[0] + k3, p3[1])
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def _length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def _band_curve(start, tangent_deg, crown_z):
    """tangent_deg: lean of the band toward the centreline where it leaves the arm."""
    a = math.radians(tangent_deg)
    h = crown_z - start[1]
    return _bezier(start, (-math.sin(a), math.cos(a)), (0, crown_z), .70 * h, .62 * start[0])


def _solve_crown(start, tangent_deg, length):
    lo, hi = start[1] + 5, start[1] + 160
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _length(_band_curve(start, tangent_deg, mid)) < length else (lo, mid)
    return (lo + hi) / 2


def _ribbon(curve, thickness, width, y0):
    """Constant-thickness band following a half curve, mirrored to both sides."""
    up, dn = [], []
    for i, (x, z) in enumerate(curve):
        (x0, z0), (x1, z1) = curve[max(i - 1, 0)], curve[min(i + 1, len(curve) - 1)]
        dx, dz = x1 - x0, z1 - z0
        if i == len(curve) - 1:
            dx, dz = -1, 0
        l = math.hypot(dx, dz)
        nx, nz = dz / l, -dx / l  # outward
        up.append((x + nx * thickness / 2, z + nz * thickness / 2))
        dn.append((x - nx * thickness / 2, z - nz * thickness / 2))
    up += [(-x, z) for x, z in reversed(up[:-1])]
    dn += [(-x, z) for x, z in reversed(dn[:-1])]
    wp = cq.Workplane("XZ", origin=(0, y0, 0)).moveTo(*up[0]).spline(up[1:], includeCurrent=True) \
        .lineTo(*dn[-1]).spline(list(reversed(dn))[1:], includeCurrent=True).close()
    return wp.extrude(-width)  # XZ normal is -Y, so this grows toward +Y


def arm_local(frame_rest):
    """Arm in cup coordinates (cups retracted), as one plate with the kink."""
    k = OVERALL_WIDTH / 190.0
    to_vw = lambda p: frame_rest.local(p[0] * k, p[1])
    w_in, w_out = CUP_SHELL_DEPTH + .1, CUP_SHELL_DEPTH + .1 + ARM_THICKNESS
    prof = [(w_out, ARM_END_V + 3), *[(to_vw(p)[1], to_vw(p)[0]) for p in _ARM_OUTER],
            *[(to_vw(p)[1], to_vw(p)[0]) for p in _ARM_INNER], (w_in, ARM_END_V)]
    # profile lives in the (w, v) plane and is extruded along u
    pl = cq.Plane(origin=(-40, 0, 0), xDir=(0, 0, 1), normal=(1, 0, 0))  # x=w, y = normal x xDir
    sign = 1 if pl.yDir.y > 0 else -1
    plate = cq.Workplane(pl).polyline([(w, sign * v) for w, v in prof]).close().extrude(80)
    b, t = ARM_WIDTH_BOTTOM / 2, ARM_WIDTH_TOP / 2
    y0, y1 = BAND_OFFSET_U - BAND_WIDTH / 2, BAND_OFFSET_U + BAND_WIDTH / 2
    sil = [(-b - .7, ARM_END_V + 3), (-b + 3, ARM_END_V - .5), (b - 4, ARM_END_V + 1.2), (b - .7, ARM_END_V + 6),
           (t, 104), (y1, 122), (y1, 150), (y0, 150), (y0, 116), (-t, 104)]
    mask = cq.Workplane("XY", origin=(0, 0, -60)).polyline(sil).close().extrude(120)
    return plate.intersect(mask)


def headband_parts(frame, slide=0.0):
    """Arms, rails, strap and buckles for a given cup pose. `slide` extends the cups down the arms.
    The band keeps its length and bends to suit wherever the stand (or your desk) holds the cups."""
    fr = rest_frame()
    k = OVERALL_WIDTH / 190.0
    crown = OVERALL_HEIGHT - BAND_THICKNESS / 2
    rest_start = (_JOINT[0] * k, _JOINT[1])
    band_len = _length(_band_curve(rest_start, 1.5, crown))
    strap_rest = (_STRAP_START[0] * k, _STRAP_START[1])
    strap_len = _length(_band_curve(strap_rest, 24, OVERALL_HEIGHT - STRAP_DROP))

    def move(p):  # rest-pose world (x,z) rigidly carried by the cup, plus slide along the arm
        v, w = fr.local(*p)
        q = frame.point(0, v + slide, w)
        return (q.x, q.z)

    turn = fr.cant - frame.cant
    start, s_start = move(rest_start), move(strap_rest)
    cz = _solve_crown(start, 1.5 - turn, band_len)
    sz = _solve_crown(s_start, 24 - turn, strap_len)
    sz = min(sz, cz - 12)
    y0 = BAND_OFFSET_U - BAND_WIDTH / 2
    band = _ribbon(_band_curve(start, 1.5 - turn, cz), BAND_THICKNESS, BAND_WIDTH, y0)
    gap = BAND_WIDTH - 2 * BAND_RAIL_WIDTH
    window = cq.Workplane("XY", origin=(0, BAND_OFFSET_U, start[1] + 13)).rect(400, gap).extrude(300)
    band = band.cut(window)
    arm = arm_local(fr).translate((0, slide, 0)).val().located(frame.loc)
    arm_l = cq.Workplane(obj=arm)
    frame_part = band.union(arm_l).union(arm_l.mirror("YZ"))
    strap = _ribbon(_band_curve(s_start, 24 - turn, sz), STRAP_THICKNESS, STRAP_WIDTH, BAND_OFFSET_U - STRAP_WIDTH / 2)
    buckle_pts = [move((x * k, z)) for x, z in _BUCKLE]
    buckle = cq.Workplane("XZ", origin=(0, BAND_OFFSET_U - STRAP_WIDTH / 2, 0)).polyline(buckle_pts).close().extrude(-STRAP_WIDTH)
    return {"headband_frame": frame_part, "headband_strap": strap,
            "strap_buckle_L": buckle, "strap_buckle_R": buckle.mirror("YZ")}


# ------------------------------ whole headset ------------------------------
COLORS = {"shell": (.16, .17, .19), "pad": (.28, .29, .32), "led": (.25, .65, 1.0), "metal": (.8, .8, .82),
          "control": (.42, .44, .48), "frame": (.11, .12, .13), "strap": (.36, .40, .52), "mic": (.10, .10, .11)}
_PART_COLOR = {"usb_c_receptacle": "metal", "wheel": "control", "mute_button": "control", "power_button": "control",
               "headband_frame": "frame", "headband_strap": "strap"}


def color_of(name):
    for key, col in _PART_COLOR.items():
        if key in name:
            return COLORS[col]
    for key in ("pad", "led", "mic", "strap"):
        if key in name:
            return COLORS[key]
    return COLORS["shell"]


def build_headset(frame=None, slide=0.0, mic=False):
    """Return {name: Workplane} in world coordinates. frame=None gives the free-hanging pose."""
    frame = frame or rest_frame()
    place = lambda wp: cq.Workplane(obj=wp.val().located(frame.loc))
    parts = {}
    for n, wp in left_cup_parts().items():
        parts[f"left_{n}"] = place(wp)
    parts["left_led"] = place(led_strip())
    parts["left_pad"] = place(pad_solid())
    right_shell = shell_solid().cut(cq.Workplane("XY", origin=(0, 62, CUP_SHELL_DEPTH - 1.5)).rect(34, 62).extrude(6).edges("|Z").fillet(6))
    for n, wp in {"shell": right_shell, "led": led_strip(), "pad": pad_solid()}.items():
        parts[f"right_{n}"] = place(wp).mirror("YZ")
    parts.update(headband_parts(frame, slide))
    if mic:
        boom = mic_boom().val().located(cq.Location(mic_plane_local()))
        parts["mic_boom"] = place(cq.Workplane(obj=boom).cut(shell_solid(grow=.05)))
    return parts


def as_assembly(parts, name, colors=color_of):
    asm = cq.Assembly(name=name)
    for n, wp in parts.items():
        c = colors(n) if callable(colors) else colors[n]
        asm.add(wp, name=n, color=cq.Color(*c))
    return asm


if __name__ == "__main__":
    parts = build_headset()
    bb = cq.Compound.makeCompound([p.val() for p in parts.values()]).BoundingBox()
    print(f"Model at rest: {bb.xlen:.1f} W x {bb.zlen:.1f} H x {bb.ylen:.1f} D mm "
          f"(Logitech: {OVERALL_WIDTH} x {OVERALL_HEIGHT} x {OVERALL_DEPTH})")
    for n, p in parts.items():
        print(f"  {n:20s} valid={p.val().isValid()}  {p.val().Volume()/1000:7.1f} cm3")
