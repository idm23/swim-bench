"""How hard the stack lands, and what the landing pad has to be.

The pad is modelled as a linear spring of stiffness k under a falling weight W dropped
from a height h above first contact. Energy balance at the deepest point, d:

    W (h + d) = k d^2 / 2   =>   F_peak = k d = W (1 + sqrt(1 + 2 h k / W))

With h = 0 (weight set down suddenly) that gives the classic 2W. Solving the same
relation for k gives the stiffest pad that keeps the peak under an allowed force.

A real pad is stiffer as it compresses, and rubber is far stiffer than foam, so these
numbers are a guide for choosing a pad, which should then be checked with a squeeze test.
"""

import math
from dataclasses import dataclass

from swim_bench.section import ChannelSection

GRAVITY = 386.09  # in/s^2


def landing_peak_force(weight: float, drop_height: float, pad_stiffness: float) -> float:
    return weight * (1.0 + math.sqrt(1.0 + 2.0 * drop_height * pad_stiffness / weight))


def peak_compression(weight: float, drop_height: float, pad_stiffness: float) -> float:
    return landing_peak_force(weight, drop_height, pad_stiffness) / pad_stiffness


def equivalent_drop_height(speed: float) -> float:
    """Free-fall height (in) that reaches a given landing speed (in/s)."""
    return speed**2 / (2.0 * GRAVITY)


@dataclass(frozen=True)
class PadRequirement:
    max_stiffness: float  # lb/in
    compression: float  # in, at the peak, for a pad exactly that stiff


@dataclass(frozen=True)
class PadImpossible:
    reason: str


PadResult = PadRequirement | PadImpossible


def pad_requirement(weight: float, drop_height: float, allowable_force: float) -> PadResult:
    """Stiffest linear pad that keeps the landing peak at or under allowable_force."""
    if allowable_force <= 2.0 * weight:
        return PadImpossible(f"any sudden landing peaks at 2W = {2 * weight:.0f} lb, over {allowable_force:.0f} lb")
    if drop_height <= 0.0:
        return PadRequirement(math.inf, 0.0)
    k = ((allowable_force / weight - 1.0) ** 2 - 1.0) * weight / (2.0 * drop_height)
    return PadRequirement(k, allowable_force / k)


def rail_allowable_load(section: ChannelSection, span: float, load_from_support: float) -> float:
    """Largest point load on a simply supported rail, from its allowable bending moment.

    M = P a b / L at the load, with a and b its distances to the two supports.
    """
    a, b = load_from_support, span - load_from_support
    return section.allowable_moment * span / (a * b)
