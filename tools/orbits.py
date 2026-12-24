"""Where the rings are, for the 3D scene and for the drawing on top of it."""

import itertools
import math

WIDTH, HEIGHT, CX, CY = 1320, 1180, 660, 640
UNIT = 100  # pixels for one unit, at the distance of the planet
EYE = 44.0  # distance of the camera

# From the inside out: radius, lean towards the viewer and turn, in degrees.
ORBITS = [(2.15, -40, 14), (3.06, -31, 5), (4.65, -40, -8), (5.68, -34, -8)]

# For each ring: where its first program is, in degrees, and how many it carries.
STATIONS = [(-137, 3), (-332, 8), (-202, 12), (-152, 6)]

LENS = 0.19  # how high the lens of a projector is above its ring

# The last ring is not finished: each quay reaches this far on both sides of its
# program, in radians, and girders cover this much of the way to the next quay, one
# number after the other.
QUAY = 0.13
GIRDERS = (0.45, 0.62, 0.30, 0.55, 0.66, 0.38)


def point(ring, angle, high=0.0):
    """The place on a ring at `angle` radians, or `high` above it, in the scene (y
    up, z towards us)."""
    radius, lean, turn = ORBITS[ring]
    x, y = radius * math.cos(angle), radius * math.sin(angle)
    lean, turn = math.radians(lean), math.radians(turn)
    y, z = y * math.cos(lean) - high * math.sin(lean), y * math.sin(lean) + high * math.cos(lean)
    return x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z


def project(x, y, z):
    """The same place on the picture, in pixels, and how much closer it looks."""
    near = EYE / (EYE - z)
    return CX + UNIT * near * x, CY - UNIT * near * y, near


def spread(ring, start, count):
    """`count` angles, from `start` degrees on, at equal distances on the picture."""
    steps = 1440
    turn = [math.radians(start) - math.tau * i / steps for i in range(steps + 1)]
    seen = [project(*point(ring, a))[:2] for a in turn]
    length = [0.0]
    for a, b in zip(seen, seen[1:]):
        length.append(length[-1] + math.dist(a, b))
    out, i = [], 0
    for k in range(count):
        while length[i] < length[-1] * k / count:
            i += 1
        out.append(turn[i])
    return out


def girders():
    """For each quay of the last ring, the angles where its girders start, where they
    stop, and where the next quay starts."""
    places = spread(-1, *STATIONS[-1])
    for here, there, built in zip(places, places[1:] + [places[0] - math.tau], itertools.cycle(GIRDERS)):
        start, end = here - QUAY, there + QUAY
        yield start, start + (end - start) * built, end
