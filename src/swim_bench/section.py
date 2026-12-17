"""Section properties of 1-5/8" 12-gauge lipped strut channel, from its own dimensions.

The profile is modelled as five rectangles: the back, two flanges and two inturned lips.
Real channel has rounded corners and curled lips, so the results are checked against the
catalogue values for Unistrut P1000 in the tests (area 0.555 in^2, I = 0.185 in^4).
"""

from dataclasses import dataclass

STEEL_DENSITY = 0.2836  # lb/in^3
YIELD_STRESS = 33_000.0  # psi, ASTM A1011 SS Grade 33, the usual strut steel
ASD_SAFETY_FACTOR = 1.67  # allowable stress design factor for bending


@dataclass(frozen=True)
class Rect:
    """An axis-aligned rectangle in the profile, located by its centroid height."""

    width: float
    height: float
    centroid_v: float

    @property
    def area(self) -> float:
        """Area of the rectangle, in^2."""
        return self.width * self.height

    def second_moment_about(self, v: float) -> float:
        """Second moment of area about a horizontal axis, by the parallel axis theorem.

        Parameters
        ----------
        v : float
            Height of the axis, in, in the profile's coordinates.

        Returns
        -------
        float
            Second moment of area, in^4.
        """
        return self.width * self.height**3 / 12.0 + self.area * (self.centroid_v - v) ** 2


@dataclass(frozen=True)
class ChannelSection:
    """Lipped channel with its back at the bottom (v = -half_width), opening at the top."""

    half_width: float = 0.8125
    thickness: float = 0.105
    lip: float = 0.42

    def rectangles(self) -> tuple[Rect, ...]:
        """Split the profile into rectangles.

        Returns
        -------
        tuple[Rect, ...]
            The back, the two flanges and the two lips.
        """
        a, t, lip = self.half_width, self.thickness, self.lip
        back = Rect(2 * a, t, -a + t / 2)
        flange = Rect(t, 2 * a - t, t / 2)
        lip_rect = Rect(lip - t, t, a - t / 2)
        return (back, flange, flange, lip_rect, lip_rect)

    @property
    def area(self) -> float:
        """Cross-sectional area, in^2."""
        return sum(r.area for r in self.rectangles())

    @property
    def centroid_v(self) -> float:
        """Height of the centroid, in, measured from the middle of the profile."""
        return sum(r.area * r.centroid_v for r in self.rectangles()) / self.area

    @property
    def second_moment(self) -> float:
        """I about the horizontal centroidal axis: bending under a vertical load."""
        c = self.centroid_v
        return sum(r.second_moment_about(c) for r in self.rectangles())

    @property
    def section_modulus(self) -> float:
        """Smaller of the two elastic section moduli: the extreme fibre furthest away governs."""
        c = self.centroid_v
        return self.second_moment / max(self.half_width - c, self.half_width + c)

    @property
    def weight_per_inch(self) -> float:
        """Weight of the strut per inch of length, lb/in."""
        return self.area * STEEL_DENSITY

    @property
    def allowable_moment(self) -> float:
        """Allowable bending moment in lb-in (first yield divided by the ASD factor)."""
        return YIELD_STRESS / ASD_SAFETY_FACTOR * self.section_modulus
