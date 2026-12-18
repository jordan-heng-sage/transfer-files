"""Sits the headset on the stand and checks the fit. Writes CHECK_REPORT.md. Run via build_all.py or alone."""
import math
import cadquery as cq
from cadquery import Vector
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import g733_headset as H
import g733_stand as G

PLASTIC_DENSITY = 1.24        # g/cm3, PLA
PRINT_FILL = 0.35             # effective solid fraction (walls + 15 % infill), estimate
SHOT_DENSITY = 4.5            # g/cm3, loose steel shot
USB_C_UNPLUG_N = (8.0, 20.0)  # USB-C spec range for a new connector
USB_C_PLUG_IN_N = (5.0, 20.0)


def _boxes_apart(A, B):
    """Lower bound on the distance between two shapes, from their bounding boxes."""
    a, b = A.BoundingBox(), B.BoundingBox()
    d = [max(a.xmin - b.xmax, b.xmin - a.xmax, 0), max(a.ymin - b.ymax, b.ymin - a.ymax, 0), max(a.zmin - b.zmax, b.zmin - a.zmax, 0)]
    return math.sqrt(sum(q * q for q in d))


def gap(a, b):
    """Closest distance in mm (0 if touching or overlapping)."""
    ext = BRepExtrema_DistShapeShape()
    ext.SetMultiThread(True)
    ext.LoadS1(a.val().wrapped)
    ext.LoadS2(b.val().wrapped)
    ext.Perform()
    return ext.Value()


def overlap(a, b):
    """Shared volume in mm3. Measures distance first, because that is much quicker than a boolean."""
    A, B = a.val(), b.val()
    if _boxes_apart(A, B) > 0 or gap(a, b) > 1e-4:
        return 0.0
    return sum(s.Volume() for s in A.intersect(B).Solids())


def _walls(shapes, centre, direction, reach=25.0):
    """Shoot a line both ways from `centre`; return the midpoint and width of the empty gap around it."""
    d = direction.normalized()
    hits = []
    for sign in (1, -1):
        best = None
        line = cq.Edge.makeLine(centre, centre + d * (sign * reach))
        for s in shapes:
            for e in line.intersect(s.val()).Edges():
                for v in e.Vertices():
                    t = (Vector(v.toTuple()) - centre).dot(d) * sign
                    best = t if best is None else min(best, t)
        if best is None:
            raise RuntimeError("probe line hit nothing")
        hits.append(best * sign)
    return centre + d * (sum(hits) / 2), hits[0] - hits[1]


def measure_alignment(headset, stand):
    """Find the port axis and the plug-cavity axis from the finished solids, then compare them."""
    P = G.PORT
    o, x, y, z = P.origin, P.xDir, P.yDir, P.zDir

    def axis(shapes, depths, dx, dy):
        mids = []
        for dep in depths:
            c = o + z * dep
            mx, wx = _walls(shapes, c + y * dy, x)
            my, wy = _walls(shapes, c + x * dx, y)
            mids.append(o + z * dep + x * (mx - c).dot(x) + y * (my - c).dot(y))
        return mids[0], (mids[1] - mids[0]).normalized() * (1 if depths[1] > depths[0] else -1), wx, wy

    rp, rd, rw, rh = axis([headset["left_usb_c_receptacle"]], (1.8, 6.0), 3.7, .8)
    cp, cd, cw, ch = axis([stand["plug_carrier"], stand["plug_clamp"]], (-5.0, -17.0), 0.0, 0.0)
    mouth = rp + rd * ((o + z * H.USB_PORT_RECESS - rp).dot(rd))
    t = (mouth - cp).dot(cd)
    miss = mouth - (cp + cd * t)
    angle = math.degrees(math.acos(min(1, abs(rd.dot(cd)))))
    engaged = H.USBC_SHELL[2] - G.PLUG_FACE_GAP - H.USB_PORT_RECESS
    return dict(dx=miss.dot(x), dy=miss.dot(y), angle=angle, port_w=rw, port_h=rh, cavity_w=cw, cavity_h=ch, engaged=engaged,
                tilt_side=math.degrees(math.atan2(cd.x, cd.z)), tilt_back=math.degrees(math.asin(-cd.y)))


def run(path="CHECK_REPORT.md"):
    stand = G.stand_parts()
    headset = H.build_headset(G.DOCK, slide=0.0, mic=True)
    extended = H.headband_parts(G.DOCK, slide=H.CUP_SLIDE_TRAVEL)
    plug, rec, mic = G.plug_in_place(), G.receiver_parked(), G.mic_parked()
    lines, ok = [], True

    def row(name, value, passed=None):
        nonlocal ok
        mark = "" if passed is None else ("PASS" if passed else "**FAIL**")
        ok = ok and passed is not False
        lines.append(f"| {name} | {value} | {mark} |")
        print(f"  {mark:8s} {name}: {value}")

    def head(title):
        lines.extend(["", f"## {title}", "", "| Check | Result | |", "|---|---|---|"])
        print(title)

    head("Interference: headset sitting on the stand")
    for sname, s in stand.items():
        total = {n: overlap(p, s) for n, p in headset.items()}
        bad = {n: round(v, 2) for n, v in total.items() if v > .01}
        row(f"All {len(total)} headset parts (mic attached) vs `{sname}`", "0 mm3" if not bad else str(bad), not bad)
    v = sum(overlap(p, s) for p in extended.values() for s in stand.values())
    row(f"Headband with cups extended {H.CUP_SLIDE_TRAVEL:.0f} mm vs stand", f"{v:.2f} mm3", v < .01)
    parked = {**rec, **mic}
    v = sum(overlap(p, s) for p in parked.values() for s in stand.values())
    row("Parked receiver and mic vs stand", f"{v:.2f} mm3", v < .01)
    v = sum(overlap(p, h) for p in parked.values() for n, h in headset.items() if n != "mic_boom")
    row("Parked receiver and mic vs headset", f"{v:.2f} mm3", v < .01)
    names = list(stand)
    v = sum(overlap(stand[a], stand[b]) for i, a in enumerate(names) for b in names[i + 1:])
    row("Stand parts vs each other", f"{v:.2f} mm3", v < .01)

    head("Clearances")
    cr = stand["cradle"]
    for n in ("left_shell", "right_shell"):
        d = gap(headset[n], cr)
        row(f"`{n}` to cradle, closest point (side gap {G.SIDE_CLEAR}, liner {G.LINER_T})", f"{d:.2f} mm", .3 <= d <= G.LINER_T + .3)
    for n in ("left_pad", "right_pad"):
        row(f"`{n}` to cradle (soft part, should not be squashed)", f"{gap(headset[n], cr):.2f} mm", gap(headset[n], cr) > .8)
    for n in ("left_power_button", "left_wheel", "left_mute_button"):
        d = gap(headset[n], cr)
        row(f"`{n}` to cradle (must not be pressed)", f"{d:.2f} mm", d > 1.0)
    d = min(gap(headset[n], s) for n in ("headband_strap", "strap_buckle_L", "strap_buckle_R") for s in stand.values())
    row("Elastic strap and buckles to anything on the stand", f"{d:.0f} mm", d > 20)
    d = min(gap(headset["headband_frame"], s) for s in stand.values())
    row("Headband/arms to the stand", f"{d:.2f} mm", d > 1)

    head("Charging connector")
    a = measure_alignment(headset, stand)
    off = math.hypot(a["dx"], a["dy"])
    row("Plug axis vs port axis, sideways offset (measured from the solids)", f"{off:.3f} mm", off < .1)
    row("Plug axis vs port axis, angle", f"{a['angle']:.2f} deg", a["angle"] < .3)
    row("Plug angle: leaning outward / forward", f"{a['tilt_side']:.1f} / {a['tilt_back']:.1f} deg")
    row("Metal tip inside the port", f"{a['engaged']:.2f} mm of {H.USBC_SHELL[2]}", a["engaged"] > 5)
    v = sum(overlap(p, h) for n, p in plug.items() for h in headset.values())
    row("Plug vs headset, overlap", f"{v:.3f} mm3", v < .01)
    row("Play all round between metal tip and port", f"{gap(plug['plug_tip'], headset['left_usb_c_receptacle']):.3f} mm")
    row("Adjustment available at the plug carrier", f"+/-{G.CARRIER_FLOAT} mm in both directions")

    head("Docking motion (headset lifted off along the plug axis)")
    z = G.PORT.zDir
    worst = 0.0
    against_stand = ("left_shell", "right_shell", "left_pad", "right_pad", "left_wheel", "mic_boom", "headband_frame")
    for L in (1.5, 3, 5, 7, 10, 15, 25):
        step = {n: p.translate((z * L).toTuple()) for n, p in headset.items()}
        hard = sum(overlap(step[n], s) for n in against_stand for s in (stand["cradle"], stand["plug_carrier"], stand["plug_clamp"]))
        pl = sum(overlap(step[n], q) for n in ("left_shell", "left_usb_c_receptacle") for q in (plug["plug_tip"], plug["plug_overmold"]))
        worst = max(worst, hard, pl)
    row("Overlap at 1.5 to 25 mm of travel, worst case", f"{worst:.2f} mm3", worst < .01)

    head("Stability and handling (estimates)")
    vol = sum(p.val().Volume() for p in stand.values()) / 1000
    m_print = vol * PLASTIC_DENSITY * PRINT_FILL
    bal = G.ballast_volume() / 1000
    m_bal = bal * SHOT_DENSITY * .9
    hs = [p.val() for n, p in headset.items() if n != "mic_boom"]
    V = sum(s.Volume() for s in hs)
    cg = sum((cq.Shape.centerOfMass(s) * s.Volume() for s in hs), Vector()) * (1 / V)
    mh = H.HEADSET_MASS_G
    sc = cq.Compound.makeCompound([p.val() for p in stand.values()])
    cs = cq.Shape.centerOfMass(sc)
    feet = G.FEET
    fx, fy0, fy1 = max(p[0] for p in feet), min(p[1] for p in feet), max(p[1] for p in feet)
    for label, mb in (("no ballast", 0.0), (f"{m_bal/1000:.1f} kg steel shot", m_bal)):
        M = mh + m_print + mb
        c = (cg * mh + cs * m_print + Vector(0, 10, 12) * mb) * (1 / M)
        ang = [math.degrees(math.atan(e / c.z)) for e in (fx - abs(c.x), c.y - fy0, fy1 - c.y)]
        w = (m_print + mb) * 9.81e-3
        row(f"Tilt before it topples, {label}: side / front / back", " / ".join(f"{q:.0f}" for q in ang) + " deg", min(ang) > 10)
        row(f"Stand weight, {label} (unplugging takes {USB_C_UNPLUG_N[0]:.0f}-{USB_C_UNPLUG_N[1]:.0f} N)", f"{w:.1f} N")
    row("Headset weight along the plug vs force to plug in", f"{mh*9.81e-3*math.cos(math.radians(G.DOCK_CANT)):.1f} N vs {USB_C_PLUG_IN_N[0]:.0f}-{USB_C_PLUG_IN_N[1]:.0f} N")
    rest = H.build_headset()["headband_frame"].val().BoundingBox()
    dk = headset["headband_frame"].val().BoundingBox()
    row("Headset width: hanging free / on the stand", f"{rest.xlen:.0f} / {dk.xlen:.0f} mm")

    text = ["# Fit check", "", f"Overall: **{'all checks pass' if ok else 'PROBLEMS FOUND'}**. Regenerated by `build_all.py` every run.", "",
            "These results compare the stand with the *modelled* headset. They are only as good as the dimensions in `DIMENSIONS.md`.", *lines, ""]
    if path:
        open(path, "w", encoding="utf-8").write("\n".join(text))
    return ok, dict(stand=stand, headset=headset, plug=plug, receiver=rec, mic=mic, print_mass=m_print, align=a)


if __name__ == "__main__":
    run()
