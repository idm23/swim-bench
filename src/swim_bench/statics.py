"""Tipping and sliding of the tower under one hand's pull.

The free body is the frame together with every piece of line inside it. The line is
cut in three places, and each cut carries a tension that acts on the frame:

1. where it leaves the exit pulley toward the paddle: the hand's pull, T, toward the hand;
2. the segment going down from the rear-top pulley to its floating pulley: eta^3 T, down;
3. the segment going up from the floating pulley to its dead end: eta^4 T, down.

eta is each sheave's efficiency, so the stack side sees less than the hand puts in.
Using only these two stack-side tensions (and not the stack's weight when it rests on
the rail) is the conservative bound: whatever the stack does, the frame carries at
least the line forces.

Tipping is checked about every edge of the convex hull of the floor contacts. For each
edge, a force's moment about the edge is positive when it would roll the tower over
that edge. The safety factor is the stabilizing total over the overturning total.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from swim_bench.tower import PlanPoint, TowerGeometry, centre_of_mass, total_weight
from swim_bench.vectors import DOWN, Vec3


@dataclass(frozen=True)
class Force:
    label: str
    point: Vec3
    vector: Vec3


@dataclass(frozen=True)
class HandPull:
    """One hand pulling its line. Angles are those of the line from the exit pulley to the paddle."""

    tension: float  # lb at the paddle
    elevation_deg: float = 0.0  # + when the paddle is above the exit pulley
    azimuth_deg: float = 0.0  # + when the paddle swings outward, away from the centreline
    side: float = 1.0  # +1 for the line at +z, -1 for the line at -z


@dataclass(frozen=True)
class LoadCase:
    exit_height: float  # centre of the carriage bar, inches off the floor
    pull: HandPull
    sheave_efficiency: float = 0.95


@dataclass(frozen=True)
class EdgeMargin:
    start: PlanPoint
    end: PlanPoint
    stabilizing: float  # lb-in
    overturning: float  # lb-in

    @property
    def safety_factor(self) -> float:
        """Stabilizing over overturning moment, infinite when nothing overturns."""
        return math.inf if self.overturning <= 0.0 else self.stabilizing / self.overturning


@dataclass(frozen=True)
class CaseResult:
    case: LoadCase
    edges: tuple[EdgeMargin, ...]
    friction_needed: float  # coefficient of friction the feet need so the tower doesn't slide

    @property
    def worst_edge(self) -> EdgeMargin:
        """The edge with the smallest safety factor, the one the tower tips over first."""
        return min(self.edges, key=lambda e: e.safety_factor)


def convex_hull(points: Sequence[PlanPoint]) -> tuple[PlanPoint, ...]:
    """Convex hull of points on the floor, by Andrew's monotone chain.

    Parameters
    ----------
    points : Sequence[PlanPoint]
        Points in any order; duplicates are allowed.

    Returns
    -------
    tuple[PlanPoint, ...]
        The hull's corners, in order around it.
    """
    pts = sorted(set(points), key=lambda p: (p.x, p.z))

    def turn(o: PlanPoint, a: PlanPoint, b: PlanPoint) -> float:
        return (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x)

    lower: list[PlanPoint] = []
    upper: list[PlanPoint] = []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return tuple(lower[:-1] + upper[:-1])


def edge_margins(forces: Sequence[Force], hull: Sequence[PlanPoint]) -> tuple[EdgeMargin, ...]:
    """Stabilizing and overturning moments of a set of forces about every hull edge.

    Parameters
    ----------
    forces : Sequence[Force]
        Forces acting on the frame, at their points of application.
    hull : Sequence[PlanPoint]
        Corners of the support polygon, in order around it.

    Returns
    -------
    tuple[EdgeMargin, ...]
        One margin per edge, starting with the edge from the first corner to the second.
    """
    cx = sum(p.x for p in hull) / len(hull)
    cz = sum(p.z for p in hull) / len(hull)
    inside = Vec3(cx, 0.0, cz)
    margins: list[EdgeMargin] = []
    for i, start in enumerate(hull):
        end = hull[(i + 1) % len(hull)]
        p1 = Vec3(start.x, 0.0, start.z)
        axis = (Vec3(end.x, 0.0, end.z) - p1).unit()
        # Orient the axis so that weight inside the hull has a stabilizing (negative) moment.
        if (inside - p1).cross(DOWN).dot(axis) > 0:
            axis = -axis
        stabilizing = overturning = 0.0
        for f in forces:
            m = (f.point - p1).cross(f.vector).dot(axis)
            if m > 0:
                overturning += m
            else:
                stabilizing -= m
        margins.append(EdgeMargin(start, end, stabilizing, overturning))
    return tuple(margins)


def hand_direction(pull: HandPull) -> Vec3:
    """Direction in which the hand pulls the line.

    Parameters
    ----------
    pull : HandPull
        The pull, whose elevation and azimuth set the direction.

    Returns
    -------
    Vec3
        Unit vector from the exit pulley toward the paddle.
    """
    el, az = math.radians(pull.elevation_deg), math.radians(pull.azimuth_deg)
    return Vec3(math.cos(el) * math.cos(az), math.sin(el), pull.side * math.cos(el) * math.sin(az))


def line_forces(tower: TowerGeometry, case: LoadCase) -> tuple[Force, ...]:
    """The three line tensions that act on the frame, as listed in the module docstring.

    Parameters
    ----------
    tower : TowerGeometry
        Geometry that places the pulleys and the dead end.
    case : LoadCase
        Exit height, pull and sheave efficiency.

    Returns
    -------
    tuple[Force, ...]
        The hand's pull, the line down to the floating pulley and the line up to its dead end.
    """
    pull, eta, z = case.pull, case.sheave_efficiency, case.pull.side * tower.line_z
    exit_axle = Vec3(tower.exit_pulley_forward, case.exit_height + tower.exit_pulley_rise, z)
    # The line leaves the sheave tangentially; for small elevations that is near its bottom.
    leaves_at = exit_axle + Vec3(0.0, -tower.sheave_radius, 0.0)
    down_point = Vec3(tower.stack_x, tower.top_pulley_y, z)
    dead_end = Vec3(tower.stack_x, tower.eye_y, case.pull.side * tower.dead_end_z)
    return (
        Force("hand pull", leaves_at, hand_direction(pull).scale(pull.tension)),
        Force("line down to floating pulley", down_point, DOWN.scale(eta**3 * pull.tension)),
        Force("line up to dead end", dead_end, DOWN.scale(eta**4 * pull.tension)),
    )


def frame_weight_force(tower: TowerGeometry, exit_height: float) -> Force:
    """The frame's own weight as a single force.

    Parameters
    ----------
    tower : TowerGeometry
        Geometry and weights of the frame.
    exit_height : float
        Height of the carriage bar's centre off the floor, in.

    Returns
    -------
    Force
        The total weight, acting down through the centre of mass.
    """
    parts = tower.frame_parts(exit_height)
    return Force("frame weight", centre_of_mass(parts), DOWN.scale(total_weight(parts)))


def analyse(tower: TowerGeometry, case: LoadCase, *, include_frame_weight: bool = True) -> CaseResult:
    """Tipping margins and friction needed for one load case.

    Without the frame's weight every force scales with the hand's tension, so the result
    is the limit for an arbitrarily hard pull: the worst case the frame's own weight can
    only improve.

    Parameters
    ----------
    tower : TowerGeometry
        Geometry and weights of the frame.
    case : LoadCase
        Exit height, pull and sheave efficiency.
    include_frame_weight : bool, default True
        Whether the frame's own weight helps hold it down.

    Returns
    -------
    CaseResult
        The margin about every edge and the friction coefficient needed to keep the feet from sliding.
    """
    forces = list(line_forces(tower, case))
    if include_frame_weight:
        forces.append(frame_weight_force(tower, case.exit_height))
    hull = convex_hull(tower.support_points())
    total = Vec3(0.0, 0.0, 0.0)
    for f in forces:
        total = total + f.vector
    normal = -total.y
    horizontal = math.hypot(total.x, total.z)
    friction = math.inf if normal <= 0.0 else horizontal / normal
    return CaseResult(case, edge_margins(forces, hull), friction)
