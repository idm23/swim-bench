"""Geometry and weights of the tower in docs/build/tower.md (draft 2) and docs/model/tower3d.html.

Every position here is the same number the 3D model uses, so the two can be compared
directly. Weights of the strut come from its section; the small hardware weights are
estimates, marked as such, and only matter for the frame's own self-weight.
"""

from dataclasses import dataclass, field

from swim_bench.section import ChannelSection
from swim_bench.vectors import Vec3


@dataclass(frozen=True)
class Part:
    name: str
    weight: float  # lb
    position: Vec3  # centre of mass, inches


@dataclass(frozen=True)
class PlanPoint:
    """A point on the floor: x toward the bench, z sideways."""

    x: float
    z: float


@dataclass(frozen=True)
class TowerGeometry:
    strut: ChannelSection = field(default_factory=ChannelSection)
    post_length: float = 80.25
    head_arm_length: float = 24.0
    head_arm_forward: float = 6.0  # how far the arm reaches in front of the post's centreline
    front_crossbar_length: float = 12.0
    front_crossbar_x: float = 0.8125  # over the post's front face
    rear_crossbar_length: float = 18.0
    fore_aft_rail_length: float = 59.0
    fore_aft_rail_x: float = -0.5  # centre of the fore-aft rail
    cross_rail_length: float = 48.0
    foot_length: float = 6.0
    foot_xs: tuple[float, float] = (-28.0, 28.0)
    stack_foot_x: float = -18.0  # third foot, under the landing pad
    carriage_length: float = 12.0
    line_z: float = 4.25  # each line runs at z = +/- line_z
    dead_end_z: float = 7.75
    exit_pulley_forward: float = 4.3125  # exit pulley axle: its line drops straight from the front-top pulley
    exit_pulley_rise: float = 2.5  # exit pulley axle, above the carriage bar's centre
    sheave_radius: float = 1.75
    top_pulley_y: float = 79.0
    # Estimates (lb): only the frame's self-weight depends on these.
    bracket_weight: float = 0.45
    pulley_weight: float = 1.1
    eye_bolt_weight: float = 0.3

    @property
    def half(self) -> float:
        """Half the strut's width, in: the distance from a strut's centreline to its face."""
        return self.strut.half_width

    @property
    def post_base_y(self) -> float:
        """Height of the post's bottom end, in: it stands on the cross rail and the fore-aft rail."""
        return 4 * self.half  # cross rail, then the fore-aft rail on top of it

    @property
    def post_top_y(self) -> float:
        """Height of the post's top end, in."""
        return self.post_base_y + self.post_length

    @property
    def crossbar_y(self) -> float:
        """The crossbars sit on top of the head arm."""
        return self.post_top_y + 3 * self.half

    @property
    def eye_y(self) -> float:
        """Eye bolts hang just under the crossbars."""
        return self.post_top_y + 2 * self.half - 0.5

    @property
    def rear_crossbar_x(self) -> float:
        """Fore-aft position of the rear crossbar, in, over the back end of the head arm."""
        return -(self.head_arm_length - self.head_arm_forward) + self.half

    @property
    def stack_x(self) -> float:
        """The stack hangs under the rear crossbar."""
        return self.rear_crossbar_x

    @property
    def front_foot_x(self) -> float:
        """Fore-aft position of the front foot's leading face, in."""
        return self.foot_xs[1] + self.half

    def strut_part(self, name: str, length: float, position: Vec3) -> Part:
        """A length of strut as a part, weighed from its cross-section.

        Parameters
        ----------
        name : str
            What the part is called.
        length : float
            Length of the strut, in.
        position : Vec3
            Centre of mass, in.

        Returns
        -------
        Part
            The part.
        """
        return Part(name, self.strut.weight_per_inch * length, position)

    def frame_parts(self, exit_height: float) -> tuple[Part, ...]:
        """Everything bolted to the frame: not the yoke, floating pulleys, pin or plates.

        Parameters
        ----------
        exit_height : float
            Height of the carriage bar's centre off the floor, in.

        Returns
        -------
        tuple[Part, ...]
            The parts with their weights and positions.
        """
        h, s = self.half, self.strut_part
        z = self.line_z
        arm_y = self.post_top_y + h
        parts = [
            s("cross rail", self.cross_rail_length, Vec3(0.0, h, 0.0)),
            s("fore-aft rail", self.fore_aft_rail_length, Vec3(self.fore_aft_rail_x, 3 * h, 0.0)),
            *(s("foot", self.foot_length, Vec3(x, h, 0.0)) for x in (*self.foot_xs, self.stack_foot_x)),
            s("post", self.post_length, Vec3(0.0, self.post_base_y + self.post_length / 2, 0.0)),
            s("head arm", self.head_arm_length, Vec3(self.head_arm_forward - self.head_arm_length / 2, arm_y, 0.0)),
            s("front crossbar", self.front_crossbar_length, Vec3(self.front_crossbar_x, self.crossbar_y, 0.0)),
            s("rear crossbar", self.rear_crossbar_length, Vec3(self.rear_crossbar_x, self.crossbar_y, 0.0)),
            s("carriage bar", self.carriage_length, Vec3(2 * h, exit_height, 0.0)),
            Part("base brackets", 4 * self.bracket_weight, Vec3(0.0, self.post_base_y, 0.0)),
            Part("head brackets", 2 * self.bracket_weight, Vec3(0.0, self.post_top_y, 0.0)),
        ]
        for side in (1.0, -1.0):
            parts += [
                Part("front-top pulley", self.pulley_weight, Vec3(self.front_crossbar_x, self.top_pulley_y, side * z)),
                Part(
                    "rear-top pulley",
                    self.pulley_weight,
                    Vec3(self.rear_crossbar_x + self.sheave_radius, self.top_pulley_y, side * z),
                ),
                Part(
                    "exit pulley",
                    self.pulley_weight,
                    Vec3(self.exit_pulley_forward, exit_height + self.exit_pulley_rise, side * z),
                ),
                Part("eye bolts", 3 * self.eye_bolt_weight, Vec3(self.rear_crossbar_x, self.eye_y, side * z)),
            ]
        return tuple(parts)

    def support_points(self) -> tuple[PlanPoint, ...]:
        """Corners of everything touching the floor: the cross rail and the three feet.

        Returns
        -------
        tuple[PlanPoint, ...]
            The corners, in no particular order.
        """
        h = self.half
        half_cross, half_foot = self.cross_rail_length / 2, self.foot_length / 2
        points = [PlanPoint(x, z) for x in (-h, h) for z in (-half_cross, half_cross)]
        points += [
            PlanPoint(fx + dx, z)
            for fx in (*self.foot_xs, self.stack_foot_x)
            for dx in (-h, h)
            for z in (-half_foot, half_foot)
        ]
        return tuple(points)


def total_weight(parts: tuple[Part, ...]) -> float:
    """Sum of the parts' weights.

    Parameters
    ----------
    parts : tuple[Part, ...]
        Parts to weigh.

    Returns
    -------
    float
        Total weight, lb.
    """
    return sum(p.weight for p in parts)


def centre_of_mass(parts: tuple[Part, ...]) -> Vec3:
    """Weighted mean of the parts' positions.

    Parameters
    ----------
    parts : tuple[Part, ...]
        Parts to combine; their total weight must not be zero.

    Returns
    -------
    Vec3
        Centre of mass, in.
    """
    w = total_weight(parts)
    acc = Vec3(0.0, 0.0, 0.0)
    for p in parts:
        acc = acc + p.position.scale(p.weight)
    return acc.scale(1.0 / w)
