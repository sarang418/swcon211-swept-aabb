"""Floating-point AABB collision primitives. No external physics engine."""
from dataclasses import dataclass
from math import inf, isfinite


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float

    def __post_init__(self):
        if not all(isfinite(v) for v in (self.x, self.y, self.w, self.h)):
            raise ValueError("Box values must be finite")
        if self.w <= 0 or self.h <= 0:
            raise ValueError("Box dimensions must be positive")

    def moved(self, dx, dy):
        return Box(self.x + dx, self.y + dy, self.w, self.h)


@dataclass(frozen=True)
class Hit:
    time: float  # Fraction of one update, in [0, 1].
    normal: tuple
    initial_overlap: bool = False


def overlap(a, b):
    """Positive-area intersection; touching alone is not overlap."""
    return (a.x < b.x + b.w and a.x + a.w > b.x
            and a.y < b.y + b.h and a.y + a.h > b.y)


def discrete_hit(a, delta, wall):
    """Baseline: sample start and end, with no path test."""
    x, y = a.x + delta[0], a.y + delta[1]
    return overlap(a, wall) or (x < wall.x + wall.w and x + a.w > wall.x
                               and y < wall.y + wall.h and y + a.h > wall.y)


def _axis_interval(a_min, a_max, b_min, b_max, displacement):
    if displacement == 0:
        # Parallel edge sliding / grazing is not an inward collision.
        if a_max <= b_min or a_min >= b_max:
            return None
        return -inf, inf
    t1 = (b_min - a_max) / displacement
    t2 = (b_max - a_min) / displacement
    return min(t1, t2), max(t1, t2)


def swept_aabb(a, delta, wall):
    """Find first inward contact of a translating box with a static box.

    Rotation and acceleration inside one update are outside this model.
    Contact at t=1 counts; isolated tangency does not. Initial penetration
    returns t=0 with no normal, rather than attempting depenetration.
    """
    dx, dy = delta
    if not isfinite(dx) or not isfinite(dy):
        raise ValueError("Displacement must be finite")
    if overlap(a, wall):
        return Hit(0.0, (0, 0), True)
    ix = _axis_interval(a.x, a.x + a.w, wall.x, wall.x + wall.w, dx)
    iy = _axis_interval(a.y, a.y + a.h, wall.y, wall.y + wall.h, dy)
    if ix is None or iy is None:
        return None
    enter = max(ix[0], iy[0])
    leave = min(ix[1], iy[1])
    # Requiring an interval after contact rejects corner-only grazing and
    # starting contact while separating. Do not divide by a zero velocity.
    if enter > 1.0 or leave <= max(enter, 0.0) or enter < 0.0:
        return None
    if ix[0] >= iy[0]:  # Deterministic x-normal for an exact corner tie.
        normal = (-1 if dx > 0 else 1, 0)
    else:
        normal = (0, -1 if dy > 0 else 1)
    return Hit(max(0.0, enter), normal)


def first_hit(a, delta, walls):
    """Optional scene utility; linear scan, not a broad-phase optimiser."""
    best = None
    for index, wall in enumerate(walls):
        hit = swept_aabb(a, delta, wall)
        if hit is not None and (best is None or hit.time < best[1].time):
            best = index, hit
    return best


def stop_at_contact(a, delta, wall):
    hit = swept_aabb(a, delta, wall)
    if hit is None:
        return a.moved(*delta), None
    return a.moved(delta[0] * hit.time, delta[1] * hit.time), hit
