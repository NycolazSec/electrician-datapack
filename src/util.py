# -*- coding: utf-8 -*-
import math, json

def num(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s

def fl(v):
    return ",".join(num(x) + "f" for x in v)

def argb(a, r, g, b):
    v = (a << 24) | (r << 16) | (g << 8) | b
    return v - (1 << 32) if v >= (1 << 31) else v

def quat_axis(axis, deg):
    h = math.radians(deg) / 2
    s = math.sin(h)
    x, y, z = axis
    return (x * s, y * s, z * s, math.cos(h))

def qrot(q, v):
    # rotation of a vector by a quaternion (x,y,z,w)
    x, y, z, w = q
    vx, vy, vz = v
    # t = 2 * cross(q.xyz, v)
    tx = 2 * (y * vz - z * vy)
    ty = 2 * (z * vx - x * vz)
    tz = 2 * (x * vy - y * vx)
    return (vx + w * tx + (y * tz - z * ty),
            vy + w * ty + (z * tx - x * tz),
            vz + w * tz + (x * ty - y * tx))

def tf(translation, scale, lq=(0, 0, 0, 1)):
    return ("{left_rotation:[%s],right_rotation:[0f,0f,0f,1f],translation:[%s],scale:[%s]}"
            % (fl(lq), fl(translation), fl(scale)))

def block_tf(c, s, lq=(0, 0, 0, 1)):
    """block_display transformation for a box of centre c and size s, rotated by lq around its centre."""
    half = (s[0] / 2, s[1] / 2, s[2] / 2)
    r = qrot(lq, half)
    tr = (c[0] - r[0], c[1] - r[1], c[2] - r[2])
    return tf(tr, s, lq)

def snbt(v):
    """Python -> SNBT (int, bool->byte, str, list, dict). Tuples ('b', n) give a byte."""
    if isinstance(v, bool):
        return "1b" if v else "0b"
    if isinstance(v, tuple) and len(v) == 2 and v[0] == "b":
        return f"{int(v[1])}b"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return num(v) + "d"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ",".join(snbt(x) for x in v) + "]"
    if isinstance(v, dict):
        out = []
        for k, x in v.items():
            key = k if all(ch.isalnum() or ch in "_-.+" for ch in k) else json.dumps(k)
            out.append(f"{key}:{snbt(x)}")
        return "{" + ",".join(out) + "}"
    raise TypeError(v)

def tc(text, color=None, **kw):
    d = {"text": text}
    if color:
        d["color"] = color
    d.update(kw)
    return snbt(d)


def snd(ev, vol=1, pitch=1, who="@a", cat="block"):
    """Sound of the resource pack (events listed in sfx.EVENTS)."""
    from sfx import EVENTS
    assert ev in EVENTS, ev
    return f"playsound elec:{ev} {cat} {who} ~ ~ ~ {num(vol)} {num(pitch)}"
